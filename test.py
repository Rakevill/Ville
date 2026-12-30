"""Ручная проверка основных команд на изолированном конфиге.

Не трогает реальный %APPDATA%\\LauncherLauncher и не требует
существующих папок вроде C:\\Temp: всё создаётся во временной папке.
"""
import os
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as tmp:
        old_appdata = os.environ.get('APPDATA')
        os.environ['APPDATA'] = tmp
        try:
            from config import Config
            from commands import CommandRegistry

            cfg = Config.load()
            registry = CommandRegistry(cfg)

            print(registry.execute('/calc 2+2'))

            target = Path(tmp) / 'target'
            target.mkdir()
            print(registry.execute(f'/openset "{target}" temp'))
            print(registry.execute('/openlist'))
            print(registry.execute('/opendel temp'))
            assert cfg.shortcuts == {}, 'алиас не удалился'
        finally:
            if old_appdata is None:
                os.environ.pop('APPDATA', None)
            else:
                os.environ['APPDATA'] = old_appdata


if __name__ == '__main__':
    main()
