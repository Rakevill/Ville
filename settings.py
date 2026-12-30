"""Окно настроек: цвета темы, команды, общие."""
import json
import queue
import threading
import tkinter.colorchooser as colorchooser
import autostart
import explorer_menu
import customtkinter as ctk
import keyboard

from i18n import tr
from icon import apply_window_icon
from theme import themes_dir
from tkinter import messagebox



COLOR_KEYS = [
    ('window_bg',     'Фон окна'),
    ('window_border', 'Рамка окна'),
    ('input_bg',      'Фон поля ввода'),
    ('input_fg',      'Текст ввода'),
    ('list_bg',       'Фон списка'),
    ('list_fg',       'Текст списка'),
    ('list_error',    'Текст ошибок'),
    ('list_hover',    'Подсветка при наведении'),
    ('accent',        'Акцент'),
    ('footer_fg',     'Футер'),
]

VERB_DESCRIPTIONS = {
    'openset':  'зарегистрировать путь',
    'open':     'открыть алиас',
    'openlist': 'список алиасов',
    'opendel':  'удалить алиас',
    'calc':     'калькулятор',
    'lang':     'сменить язык',
    'help':     'справка',
    'exit':     'выход',
    'settings': 'настройки',
    'clear':    'очистить вывод',
    'restart':  'перезапустить',
}

BG      = '#111214'
PANEL   = '#15171a'
INPUT   = '#1b1e23'
FG      = '#e7e9ee'
MUTED   = '#5f6570'
ACCENT  = '#7aa2f7'
ACCENT_HOVER = '#93b4fa'
SUCCESS = '#3fb950'
DANGER  = '#e06c75'

_MODIFIER_KEYS = {
    'ctrl', 'left ctrl', 'right ctrl',
    'alt', 'left alt', 'right alt', 'alt gr',
    'shift', 'left shift', 'right shift',
    'windows', 'left windows', 'right windows',
    'caps lock', 'num lock', 'scroll lock',
}


def _colorref(color, fallback=0):
    """#RRGGBB → COLORREF Windows (0x00BBGGRR)."""
    try:
        h = str(color).lstrip('#')
        if len(h) != 6:
            return fallback
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return r | (g << 8) | (b << 16)
    except Exception:
        return fallback


def _apply_win_rounding(window):
    try:
        import ctypes
        hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        if not hwnd:
            return
        dwm = ctypes.windll.dwmapi
        pref = ctypes.c_int(2)
        dwm.DwmSetWindowAttribute(
            hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref))
        dark = ctypes.c_int(1)
        dwm.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(dark), ctypes.sizeof(dark))
        # Убираем системную (акцентную) рамку/заголовок: цвета из темы.
        theme = getattr(window, 'theme', None)
        get = theme.get if hasattr(theme, 'get') else (lambda k, d=None: d)
        border = ctypes.c_int(_colorref(get('window_border', '#26282e'), 0x002e2826))
        dwm.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(border), ctypes.sizeof(border))
        caption = ctypes.c_int(_colorref(get('window_bg', '#111214'), 0x00141211))
        dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption), ctypes.sizeof(caption))
        text = ctypes.c_int(_colorref(get('input_fg', '#e7e9ee'), 0x00eee9e7))
        dwm.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(text), ctypes.sizeof(text))
    except Exception:
        pass


def _read_event_cancellable(cancel_event, timeout=0.05):
    """Как keyboard.read_key(), но прерывается по cancel_event."""
    q = queue.Queue()
    hooked = keyboard.hook(q.put, suppress=False)
    try:
        while not cancel_event.is_set():
            try:
                return q.get(timeout=timeout)
            except queue.Empty:
                continue
        return None
    finally:
        try:
            keyboard.unhook(hooked)
        except Exception:
            pass


def _read_hotkey_cancellable(cancel_event, timeout=0.05):
    """Как keyboard.read_hotkey(), но прерывается по cancel_event."""
    q = queue.Queue()

    def handler(event):
        q.put(event)
        return event.event_type == keyboard.KEY_DOWN

    hooked = keyboard.hook(handler, suppress=False)
    try:
        while not cancel_event.is_set():
            try:
                event = q.get(timeout=timeout)
            except queue.Empty:
                continue
            if event.event_type == keyboard.KEY_UP:
                try:
                    with keyboard._pressed_events_lock:
                        names = [e.name for e in keyboard._pressed_events.values()]
                        names.append(event.name)
                    return keyboard.get_hotkey_name(names)
                except Exception:
                    return keyboard.get_hotkey_name([event.name])
        return None
    finally:
        try:
            keyboard.unhook(hooked)
        except Exception:
            pass


class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, parent, config, theme, on_apply, on_reset=None,
                 on_close=None):
        super().__init__(parent)
        self.config_data = config
        self.theme = theme
        self.on_apply = on_apply
        self.on_reset = on_reset
        self.on_close = on_close

        self.title(tr('Ville — Настройки'))
        self.geometry('580x620')
        self.minsize(520, 540)
        self.configure(fg_color=BG)
        self.attributes('-topmost', True)
        apply_window_icon(self)

        self._theme_draft = dict(theme.data)
        self._color_widgets = {}
        self._verb_entries = {}
        self._hotkey_listening = False
        self._original_hotkey = config.hotkey
        # Фоновый поток захвата хоткея не трогает Tk напрямую:
        # результаты кладёт в очередь, которую разбирает главный поток.
        self._alive = True
        self._ui_queue = queue.Queue()
        self._capture_cancel = threading.Event()

        tabs = ctk.CTkTabview(
            self, fg_color=BG,
            segmented_button_fg_color=BG,
            segmented_button_selected_color='#22262d',
            segmented_button_selected_hover_color='#22262d',
            text_color=FG,
        )
        tabs.pack(fill='both', expand=True, padx=10, pady=(10, 6))
        tabs.add(tr('Внешний вид'))
        tabs.add(tr('Команды'))
        tabs.add(tr('Общие'))
        self._build_appearance(tabs.tab(tr('Внешний вид')))
        self._build_commands(tabs.tab(tr('Команды')))
        self._build_general(tabs.tab(tr('Общие')))

        bottom = ctk.CTkFrame(self, fg_color='transparent')
        bottom.pack(fill='x', padx=10, pady=(0, 10))

        self.save_btn = ctk.CTkButton(
            bottom, text=tr('Сохранить'), width=120,
            fg_color=ACCENT, text_color=BG, hover_color=ACCENT_HOVER,
            command=self._save,
        )
        self.save_btn.pack(side='right', padx=(6, 0))

        ctk.CTkButton(
            bottom, text=tr('Готово'), width=90,
            fg_color=INPUT, text_color=FG, hover_color=PANEL,
            command=self._close,
        ).pack(side='right')

        ctk.CTkButton(
            bottom, text=tr('Сброс…'), width=84,
            fg_color=INPUT, text_color=DANGER, hover_color=PANEL,
            command=self._reset,
        ).pack(side='left')

        self.after(50, lambda: _apply_win_rounding(self))
        # Esc закрывает только окно настроек, не трогая лаунчер
        self.bind('<Escape>', lambda e: self._close())
        self.bind('<Destroy>', self._on_destroy_event, add='+')
        self.after(50, self._poll_ui)

    def _close(self):
        if self.on_close is not None:
            self.on_close()
        else:
            self.destroy()

    # ---------- потокобезопасный UI ----------
    def _post(self, fn):
        self._ui_queue.put(fn)

    def _shutdown_worker(self):
        self._alive = False
        self._capture_cancel.set()

    def _on_destroy_event(self, event):
        if event.widget is self:
            self._shutdown_worker()

    def destroy(self):
        self._shutdown_worker()
        super().destroy()

    def _poll_ui(self):
        try:
            if not self.winfo_exists():
                self._shutdown_worker()
                return
        except Exception:
            self._shutdown_worker()
            return
        while True:
            try:
                fn = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            try:
                fn()
            except Exception:
                pass
        try:
            self.after(50, self._poll_ui)
        except Exception:
            pass

    # ---------- внешний вид ----------
    def _build_appearance(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color=PANEL, corner_radius=6)
        scroll.pack(fill='both', expand=True, padx=4, pady=4)

        ctk.CTkLabel(scroll, text=tr('Цвета темы'),
                     font=('Segoe UI', 12, 'bold'),
                     text_color=FG, anchor='w').pack(fill='x', padx=8, pady=(6, 4))
        for key, label in COLOR_KEYS:
            self._add_color_row(scroll, key, label)

        ctk.CTkLabel(scroll, text=tr('Размеры'),
                     font=('Segoe UI', 12, 'bold'),
                     text_color=FG, anchor='w').pack(fill='x', padx=8, pady=(12, 4))
        self._add_number_row(scroll, 'font_size', tr('Размер шрифта'), min_value=8)
        self._add_number_row(scroll, 'corner_radius', tr('Радиус закругления'), min_value=0)

    def _add_color_row(self, parent, key, label):
        row = ctk.CTkFrame(parent, fg_color='transparent')
        row.pack(fill='x', padx=8, pady=2)
        ctk.CTkLabel(row, text=tr(label), anchor='w', width=190,
                     text_color=FG).pack(side='left')
        value = self._theme_draft.get(key, '#000000')
        swatch = ctk.CTkLabel(row, text='', width=36, height=20,
                              fg_color=value, corner_radius=3)
        swatch.pack(side='left', padx=(0, 8))
        hex_label = ctk.CTkLabel(row, text=value, width=86, anchor='w',
                                 text_color=MUTED, font=('Consolas', 10))
        hex_label.pack(side='left', padx=(0, 8))
        ctk.CTkButton(row, text=tr('Изменить'), width=78, height=26,
                      fg_color=INPUT, text_color=FG, hover_color=PANEL,
                      command=lambda k=key: self._pick_color(k)).pack(side='left')
        self._color_widgets[key] = (swatch, hex_label, None)

    def _add_number_row(self, parent, key, label, min_value=0):
        row = ctk.CTkFrame(parent, fg_color='transparent')
        row.pack(fill='x', padx=8, pady=2)
        ctk.CTkLabel(row, text=label, anchor='w', width=200,
                     text_color=FG).pack(side='left')
        entry = ctk.CTkEntry(row, width=80, fg_color=INPUT,
                             text_color=FG, border_width=0)
        entry.insert(0, str(self._theme_draft.get(key, min_value)))
        entry.pack(side='left')
        self._color_widgets[key] = (None, entry, min_value)

    def _pick_color(self, key):
        current = self._theme_draft.get(key, '#000000')
        # снимаем topmost на время диалога — иначе Windows ведёт себя странно
        self.attributes('-topmost', False)
        try:
            _, hex_color = colorchooser.askcolor(
                color=current,
                title=tr('Цвет: {key}', key=key),
                parent=self,          # ← модальный диалог для окна настроек
            )
        finally:
            # возвращаем topmost и поднимаем окно наверх
            self.attributes('-topmost', True)
            self.lift()
            self.focus_force()

        if not hex_color:
            return
        self._theme_draft[key] = hex_color
        swatch, hex_label, _ = self._color_widgets[key]
        swatch.configure(fg_color=hex_color)
        hex_label.configure(text=hex_color)

    # ---------- команды ----------
    def _build_commands(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color=PANEL, corner_radius=6)
        scroll.pack(fill='both', expand=True, padx=4, pady=4)
        ctk.CTkLabel(
            scroll,
            text=tr('Имя команды, которое вы вводите в поле.'),
            wraplength=440, justify='left', text_color=MUTED, anchor='w',
            font=('Segoe UI', 11),
        ).pack(fill='x', padx=8, pady=(6, 8))
        for key, user_name in dict(self.config_data.verbs).items():
            row = ctk.CTkFrame(scroll, fg_color='transparent')
            row.pack(fill='x', padx=8, pady=2)
            ctk.CTkLabel(row, text=tr(VERB_DESCRIPTIONS.get(key, key)),
                         anchor='w', width=190, text_color=FG).pack(side='left')
            ctk.CTkLabel(row, text='/', width=12,
                         text_color=MUTED).pack(side='left')
            entry = ctk.CTkEntry(row, width=160, height=28, fg_color=INPUT,
                                 text_color=FG, border_width=0)
            entry.insert(0, user_name)
            entry.pack(side='left')
            self._verb_entries[key] = entry

    # ---------- общие ----------
    def _build_general(self, parent):
        scroll = ctk.CTkScrollableFrame(parent, fg_color=PANEL, corner_radius=6)
        scroll.pack(fill='both', expand=True, padx=4, pady=4)

        ctk.CTkLabel(scroll, text=tr('Запуск'),
                     font=('Segoe UI', 12, 'bold'),
                     text_color=FG, anchor='w').pack(fill='x', padx=8, pady=(6, 4))

        self._autostart_var = ctk.BooleanVar(value=autostart.is_enabled())
        ctk.CTkCheckBox(
            scroll, text=tr('Запускать вместе с Windows'),
            variable=self._autostart_var,
            font=('Segoe UI', 11),
            text_color=FG, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            checkmark_color=BG,
        ).pack(fill='x', padx=12, pady=4)

        ctk.CTkLabel(
            scroll, text=tr('Поведение окна'),
            font=('Segoe UI', 12, 'bold'), text_color=FG, anchor='w',
        ).pack(fill='x', padx=8, pady=(10, 4))

        self._autohide_var = ctk.BooleanVar(
            value=self.config_data.window.get('autohide_on_blur', True)
        )
        ctk.CTkCheckBox(
            scroll, text=tr('Скрывать при клике вне окна'),
            variable=self._autohide_var,
            font=('Segoe UI', 11),
            text_color=FG, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            checkmark_color=BG,
        ).pack(fill='x', padx=12, pady=4)

        ctk.CTkLabel(scroll, text=tr('Проводник'),
                    font=('Segoe UI', 12, 'bold'),
                    text_color=FG, anchor='w').pack(fill='x', padx=8, pady=(10, 4))

        self._explorer_var = ctk.BooleanVar(value=explorer_menu.is_enabled())
        ctk.CTkCheckBox(
            scroll, text=tr('Пункт «Задать алиас в Ville» в меню'),
            variable=self._explorer_var,
            font=('Segoe UI', 11),
            text_color=FG, fg_color=ACCENT, hover_color=ACCENT_HOVER,
            checkmark_color=BG,
        ).pack(fill='x', padx=12, pady=4)

        ctk.CTkLabel(scroll, text=tr('Горячая клавиша'),
                     font=('Segoe UI', 12, 'bold'),
                     text_color=FG, anchor='w').pack(fill='x', padx=8, pady=(10, 4))

        row = ctk.CTkFrame(scroll, fg_color='transparent')
        row.pack(fill='x', padx=12, pady=2)

        self._hotkey_var = ctk.StringVar(value=self.config_data.hotkey)
        self._hotkey_entry = ctk.CTkEntry(
            row, textvariable=self._hotkey_var, width=250, height=30,
            fg_color=INPUT, text_color=FG, border_width=0,
            font=('Consolas', 11),
        )
        self._hotkey_entry.pack(side='left')
        self._hotkey_entry.bind('<Button-1>', lambda e: self._capture_hotkey_start())

        ctk.CTkLabel(
            scroll,
            text=tr('Клик по полю, затем комбинация. Enter — ОК, Esc — отмена.'),
            wraplength=440, justify='left', text_color=MUTED, anchor='w',
            font=('Segoe UI', 10),
        ).pack(fill='x', padx=12, pady=(4, 10))

    # ---------- захват хоткея ----------
    def _capture_hotkey_start(self):
        if self._hotkey_listening:
            return
        self._hotkey_listening = True
        self._original_hotkey = self.config_data.hotkey
        self._capture_cancel.clear()
        self._hotkey_var.set(tr('Нажмите комбинацию…'))
        try:
            self._hotkey_entry.configure(state='disabled')
        except Exception:
            pass
        threading.Thread(target=self._capture_hotkey_worker, daemon=True).start()

    def _capture_hotkey_worker(self):
        try:
            combo = _read_hotkey_cancellable(self._capture_cancel)
        except Exception:
            combo = None

        if not self._alive or self._capture_cancel.is_set():
            return

        if combo is None or combo.lower() == 'esc':
            self._post(lambda: self._finish_hotkey(self._original_hotkey))
            return

        self._post(lambda c=combo: self._hotkey_var.set(
            tr('{combo}   [Enter — ОК, Esc — отмена]', combo=c)
        ))

        try:
            while self._alive and not self._capture_cancel.is_set():
                event = _read_event_cancellable(self._capture_cancel)
                if event is None or not self._alive:
                    return
                key = (event.name or '').lower()
                if key == 'enter':
                    self._post(lambda c=combo: self._finish_hotkey(c))
                    return
                if key == 'esc':
                    self._post(lambda: self._finish_hotkey(self._original_hotkey))
                    return
                if key in _MODIFIER_KEYS:
                    continue
        except Exception:
            if self._alive:
                self._post(lambda: self._finish_hotkey(self._original_hotkey))

    def _finish_hotkey(self, value):
        self._hotkey_var.set(value)
        self._hotkey_listening = False
        try:
            self._hotkey_entry.configure(state='normal')
        except Exception:
            pass

    # ---------- сохранение ----------
    def _save(self):
        if self._hotkey_listening:
            self._error(tr('Дождитесь окончания записи хоткея (Enter или Esc)'))
            return

        old_hotkey = self.config_data.hotkey
        new_verbs = {}
        seen = set()
        existing_aliases = {a.lower() for a in self.config_data.shortcuts}
        for key, entry in self._verb_entries.items():
            name = entry.get().strip().lstrip('/')
            if not name:
                self._error(tr(
                    '«{name}»: имя не может быть пустым',
                    name=tr(VERB_DESCRIPTIONS.get(key, key)),
                ))
                return
            if not name.replace('-', '').replace('_', '').isalnum():
                self._error(tr(
                    '«{name}»: разрешены только буквы, цифры, _ и -',
                    name=name,
                ))
                return
            if name.lower() in seen:
                self._error(tr('Имя «{name}» используется дважды', name=name))
                return
            if name.lower() in existing_aliases:
                self._error(tr('«{name}» уже занято как алиас', name=name))
                return
            seen.add(name.lower())
            new_verbs[key] = name

        for key in ('font_size', 'corner_radius'):
            _, entry, min_value = self._color_widgets[key]
            try:
                value = int(entry.get())
            except ValueError:
                self._error(tr('«{key}»: должно быть целое число', key=key))
                return
            if value < min_value:
                self._error(tr('«{key}»: минимум {min_value}', key=key, min_value=min_value))
                return
            self._theme_draft[key] = value

        new_hotkey = self._hotkey_var.get().strip().lower()
        if not new_hotkey or '[' in new_hotkey:
            self._error(tr('Хоткей не задан'))
            return
        try:
            keyboard.parse_hotkey(new_hotkey)
        except (ValueError, KeyError) as e:
            self._error(tr('Некорректный хоткей «{hotkey}»: {e}', hotkey=new_hotkey, e=e))
            return

        want_explorer = bool(self._explorer_var.get())
        if want_explorer != explorer_menu.is_enabled():
            try:
                if want_explorer:
                    explorer_menu.enable()
                else:
                    explorer_menu.disable()
            except OSError as e:
                self._error(tr('Не удалось изменить меню проводника: {e}', e=e))
                return

        want_autostart = bool(self._autostart_var.get())
        if want_autostart != autostart.is_enabled():
            if not autostart.set_enabled(want_autostart):
                self._error(tr('Не удалось изменить автозапуск (нет доступа к реестру)'))
                return

        theme_path = themes_dir() / f'{self.config_data.theme}.json'
        try:
            existing = {}
            if theme_path.exists():
                raw = json.loads(theme_path.read_text(encoding='utf-8'))
                if isinstance(raw, dict):
                    existing = raw
            existing.update(self._theme_draft)
            theme_path.write_text(
                json.dumps(existing, indent=2, ensure_ascii=False),
                encoding='utf-8')
        except (OSError, ValueError) as e:
            self._error(tr('Не удалось сохранить тему: {e}', e=e))
            return

        self.config_data.data['window']['autohide_on_blur'] = bool(self._autohide_var.get())
        self.config_data.data['verbs'] = new_verbs
        self.config_data.data['hotkey'] = new_hotkey
        try:
            self.config_data.save()
        except OSError as e:
            self._error(tr('Не удалось сохранить конфиг: {e}', e=e))
            return

        try:
            self.on_apply(self._theme_draft, new_verbs, new_hotkey, old_hotkey)
        except Exception as e:
            self._error(str(e))
            return

        self._show_saved_feedback()

    def _show_saved_feedback(self):
        original_text = self.save_btn.cget('text')
        self.save_btn.configure(text=tr('✓ Сохранено'), fg_color=SUCCESS)
        def restore():
            try:
                self.save_btn.configure(text=original_text, fg_color=ACCENT)
            except Exception:
                pass
        self.after(1500, restore)

    # ---------- сброс ----------
    def _reset(self):
        if self.on_reset is None:
            return
        if not messagebox.askyesno(
            tr('Сброс к заводским настройкам'),
            tr('Сбросить все настройки?\n\n'
               'Будут сброшены: цвета, команды, хоткей, автозапуск.\n'
               'Зарегистрированные алиасы (файлы/папки) НЕ удаляются.\n\n'
               'Приложение перезапустится.'),
            parent=self,
        ):
            return
        self.on_reset()

    def _error(self, text):
        messagebox.showerror(tr('Ошибка'), text, parent=self)