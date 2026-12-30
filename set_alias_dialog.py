"""Диалог ввода имени алиаса (из контекстного меню проводника)."""
import os
from tkinter import messagebox

import customtkinter as ctk

from commands import validate_alias_name
from i18n import tr
from icon import apply_window_icon


def _colorref(color, fallback=0):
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
        # Убрать системную акцентную (красную) рамку/заголовок окна.
        border = ctypes.c_int(_colorref(BORDER, 0x002e2826))
        dwm.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(border), ctypes.sizeof(border))
        caption = ctypes.c_int(_colorref(BG, 0x00141211))
        dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption), ctypes.sizeof(caption))
        text = ctypes.c_int(_colorref(FG, 0x00eee9e7))
        dwm.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(text), ctypes.sizeof(text))
    except Exception:
        pass


BG     = '#111214'
BORDER = '#26282e'
PANEL  = '#15171a'
INPUT  = '#1b1e23'
FG     = '#e7e9ee'
MUTED  = '#5f6570'
ACCENT = '#7aa2f7'
ACCENT_HOVER = '#93b4fa'


class SetAliasDialog(ctk.CTkToplevel):
    def __init__(self, parent, path, existing_aliases, on_accept,
                 on_close=None, verb_names=()):
        super().__init__(parent)
        self.path = path
        self.existing_aliases = {a.lower() for a in existing_aliases}
        self.on_accept = on_accept
        self.on_close = on_close
        self.verb_names = list(verb_names)

        self.title(tr('Ville — Задать алиас'))
        self.geometry('480x224')
        self.resizable(False, False)
        self.configure(fg_color=BG)
        self.attributes('-topmost', True)
        apply_window_icon(self)

        ctk.CTkLabel(
            self, text=path, anchor='w', text_color=MUTED,
            font=('Consolas', 10), wraplength=440, justify='left',
        ).pack(fill='x', padx=14, pady=(14, 0))

        ctk.CTkLabel(self, text=tr('Имя для команды /open'), anchor='w',
                     text_color=FG, font=('Segoe UI', 11)
                     ).pack(fill='x', padx=14, pady=(12, 4))

        self.entry = ctk.CTkEntry(
            self, width=440, height=34,
            fg_color=INPUT, text_color=FG, border_width=0,
            corner_radius=6, font=('Consolas', 11),
        )
        self.entry.pack(padx=14)

        base = os.path.splitext(os.path.basename(path.rstrip('\\/')))[0]
        suggested = base.lower().replace(' ', '_')[:32]
        if suggested:
            try:
                validate_alias_name(suggested, self.verb_names)
                if suggested.lower() not in self.existing_aliases:
                    self.entry.insert(0, suggested)
                    self.entry.select_range(0, 'end')
            except ValueError:
                pass

        btns = ctk.CTkFrame(self, fg_color='transparent')
        btns.pack(fill='x', padx=14, pady=(14, 14))

        ctk.CTkButton(btns, text=tr('Отмена'), width=96,
                      fg_color=INPUT, text_color=FG, hover_color=PANEL,
                      command=self._close).pack(side='right', padx=(6, 0))

        ctk.CTkButton(btns, text=tr('Сохранить'), width=108,
                      fg_color=ACCENT, text_color=BG, hover_color=ACCENT_HOVER,
                      command=self._save).pack(side='right')

        self.bind('<Return>', lambda e: self._save())
        self.bind('<Escape>', lambda e: self._close())
        self.after(50, lambda: _apply_win_rounding(self))
        self.after(50, self.entry.focus_force)

    def _close(self):
        if self.on_close is not None:
            self.on_close()
        else:
            self.destroy()

    def _save(self):
        name = self.entry.get().strip().lstrip('/')
        try:
            validate_alias_name(name, self.verb_names)
        except ValueError as e:
            messagebox.showerror(tr('Ошибка'), str(e), parent=self)
            return
        if name.lower() in self.existing_aliases:
            messagebox.showerror(tr('Ошибка'),
                                 tr('Алиас «{name}» уже занят', name=name),
                                 parent=self)
            return
        try:
            self.on_accept(name)
        except Exception as e:
            messagebox.showerror(tr('Ошибка'), str(e), parent=self)
            return
        self._close()