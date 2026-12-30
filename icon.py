"""Кастомная иконка Ville: минималистичный терминальный промпт «›_».

Иконка рисуется программно (Pillow) — один источник для трея, окон
и файла icon.ico, который встраивается в .exe при сборке.
"""
import sys
from pathlib import Path

ICON_BG = '#121316'
ICON_BORDER = '#2a2d34'
ICON_ACCENT = '#7aa2f7'
ICON_FG = '#e7e9ee'


def _resource_dir() -> Path:
    base = getattr(sys, '_MEIPASS', None)
    if base:
        return Path(base)
    return Path(__file__).resolve().parent


def icon_path():
    """Путь к icon.ico (рядом с исходниками или внутри .exe), либо None."""
    p = _resource_dir() / 'icon.ico'
    return p if p.exists() else None


def apply_window_icon(window):
    """Поставить иконку Tk-окну (на Windows — через .ico)."""
    try:
        p = icon_path()
        if p is not None:
            window.iconbitmap(str(p))
    except Exception:
        pass


def make_icon_image(size=256):
    """Нарисовать иконку в нужном размере (RGBA PIL.Image)."""
    from PIL import Image, ImageDraw

    scale = 4
    s = size * scale
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    pad = round(s * 0.045)
    radius = round(s * 0.23)
    border = max(1, round(s * 0.018))
    d.rounded_rectangle(
        [pad, pad, s - pad - 1, s - pad - 1],
        radius=radius,
        fill=ICON_BG,
        outline=ICON_BORDER,
        width=border,
    )

    # Шеврон «›» — штрих с круглыми концами
    stroke = max(1, round(s * 0.105))
    cx, cy = s * 0.50, s * 0.50
    dx, dy = s * 0.135, s * 0.165
    p1 = (cx - dx, cy - dy)
    p2 = (cx + dx, cy)
    p3 = (cx - dx, cy + dy)
    d.line([p1, p2, p3], fill=ICON_ACCENT, width=stroke, joint='curve')
    r = stroke / 2
    for x, y in (p1, p2, p3):
        d.ellipse([x - r, y - r, x + r, y + r], fill=ICON_ACCENT)

    # Короткое подчёркивание «_» справа снизу
    bar_w = max(1, round(s * 0.075))
    bar_r = bar_w / 2
    bx1, bx2 = s * 0.585, s * 0.725
    by = cy + dy
    d.line([(bx1, by), (bx2, by)], fill=ICON_FG, width=bar_w)
    for bx in (bx1, bx2):
        d.ellipse([bx - bar_r, by - bar_r, bx + bar_r, by + bar_r], fill=ICON_FG)

    return img.resize((size, size), Image.LANCZOS)


def save_ico(path='icon.ico'):
    img = make_icon_image(256)
    img.save(
        path,
        format='ICO',
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )


if __name__ == '__main__':
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('icon.ico')
    save_ico(target)
    make_icon_image(256).save(target.with_suffix('.png'))
    print('saved', target)
