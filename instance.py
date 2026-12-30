"""Единственный экземпляр приложения + IPC для показа окна.

Mutex гарантирует, что только один процесс держит приложение.
Второй запуск читает порт и токен из
%APPDATA%\\LauncherLauncher\\ipc.json, шлёт первому сигнал через
localhost-сокет и завершается.

Если стандартный порт занят другим процессом — сервер пробует
следующие порты диапазона; актуальный порт всегда лежит в ipc.json.
На Windows сокет биндится эксклюзивно (SO_EXCLUSIVEADDRUSE), чтобы
другой процесс не мог перехватить порт.
"""
import ctypes
import json
import os
import secrets
import socket
import threading
import time
from ctypes import wintypes
from pathlib import Path

_MUTEX_HANDLE = None
_SERVER_SOCKET = None
_IPC_TOKEN = None
_IPC_FILE = None
IPC_PORT = 50513
IPC_PORT_TRIES = 10
ERROR_ALREADY_EXISTS = 183

_kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
_kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.CreateMutexW.restype = wintypes.HANDLE
_kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
_kernel32.CloseHandle.restype = wintypes.BOOL


def _ipc_file() -> Path:
    base = Path(os.environ.get('APPDATA') or Path.home())
    d = base / 'LauncherLauncher'
    d.mkdir(parents=True, exist_ok=True)
    return d / 'ipc.json'


def _read_ipc_info():
    try:
        info = json.loads(_ipc_file().read_text(encoding='utf-8'))
        port = int(info.get('port'))
        token = info.get('token')
        if not (0 < port < 65536) or not isinstance(token, str) or not token:
            return None
        return port, token
    except (OSError, ValueError, TypeError):
        return None


def acquire_single_instance(name='VilleLauncherMutex') -> bool:
    """True — мы первый, False — кто-то уже работает."""
    global _MUTEX_HANDLE
    handle = _kernel32.CreateMutexW(None, False, name)
    if not handle:
        return False
    err = ctypes.get_last_error()
    if err == ERROR_ALREADY_EXISTS:
        _kernel32.CloseHandle(handle)
        return False
    _MUTEX_HANDLE = handle
    return True


def try_activate_existing(payload='show', timeout=3.0) -> bool:
    """Послать строку уже запущенному экземпляру. True — успешно."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        info = _read_ipc_info()
        if info is not None:
            port, token = info
            try:
                with socket.create_connection(('127.0.0.1', port), timeout=0.3) as s:
                    msg = f'{token}|{payload}'
                    s.sendall(msg.encode('utf-8') + b'\n')
                    return True
            except OSError:
                pass
        time.sleep(0.1)
    return False


def _bind_ipc_socket():
    """Занять первый свободный порт из диапазона IPC_PORT.."""
    token = secrets.token_hex(16)
    for offset in range(IPC_PORT_TRIES):
        port = IPC_PORT + offset
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
                server.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            elif hasattr(socket, 'SO_REUSEADDR'):
                server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(('127.0.0.1', port))
            server.listen(5)
            return server, port, token
        except OSError:
            try:
                server.close()
            except OSError:
                pass
    return None, None, None


def start_ipc_server(on_message):
    """on_message(payload: str) — вызывается с содержимым сообщения."""
    global _SERVER_SOCKET, _IPC_TOKEN, _IPC_FILE
    server, port, token = _bind_ipc_socket()
    if server is None:
        print(f'[ipc] Не удалось занять порт {IPC_PORT}..{IPC_PORT + IPC_PORT_TRIES - 1}.')
        return None

    _SERVER_SOCKET = server
    _IPC_TOKEN = token

    path = _ipc_file()
    try:
        tmp = path.with_suffix('.tmp')
        tmp.write_text(
            json.dumps({'port': port, 'token': token}), encoding='utf-8',
        )
        os.replace(tmp, path)
        _IPC_FILE = path
    except OSError:
        pass

    def serve():
        while True:
            try:
                conn, _ = server.accept()
            except OSError:
                return
            try:
                with conn:
                    data = conn.recv(8192).decode('utf-8', errors='ignore').strip()
                if not data:
                    continue
                raw_token, sep, payload = data.partition('|')
                if not sep or not secrets.compare_digest(raw_token, token):
                    continue
                if payload:
                    on_message(payload)
            except Exception:
                pass

    t = threading.Thread(target=serve, daemon=True, name='ipc')
    t.start()
    return t


def release_single_instance():
    """Освободить мьютекс и IPC-ресурсы. Нужно перед перезапуском
    приложения, иначе новый процесс увидит, что экземпляр уже работает."""
    global _MUTEX_HANDLE, _SERVER_SOCKET, _IPC_FILE
    if _MUTEX_HANDLE:
        _kernel32.CloseHandle(_MUTEX_HANDLE)
        _MUTEX_HANDLE = None
    if _IPC_FILE is not None:
        try:
            _IPC_FILE.unlink()
        except OSError:
            pass
        _IPC_FILE = None
    if _SERVER_SOCKET is not None:
        try:
            _SERVER_SOCKET.close()
        except OSError:
            pass
        _SERVER_SOCKET = None
