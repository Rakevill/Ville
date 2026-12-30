# Ville

> Панель-лаунчер для Windows с командами в стиле слэш-консоли, автодополнением путей и алиасов, калькулятором и кастомизируемыми темами.

![версия](https://img.shields.io/badge/version-0.0.6--beta-blue)
![платформа](https://img.shields.io/badge/platform-Windows-lightgrey)
![лицензия](https://img.shields.io/badge/license-MIT-green)

**Язык / Language:** Русский · [English](#english)

> ⚠️ **AI-generated code.** Проект написан преимущественно с помощью
> AI-ассистента. См. [раздел «О проекте»](#о-проекте) ниже.

## Что это

Ville — это небольшое окно, которое висит на горячей клавише. Нажимаете `Ctrl+Alt+Space` — появляется, печатаете команду, Enter. Нажали ещё раз — скрылось. Вместо мыши и поиска по меню «Пуск» — одна строка ввода.

## Установка

### Готовый `.exe`

Скачайте `Ville.exe` из [Releases](https://github.com/Rakevill/Ville/releases/latest) и запустите. Программа живёт в трее, окно вызывается по хоткею.

### Из исходников

    git clone https://github.com/Rakevill/Ville.git
    cd Ville
    pip install -r requirements.txt
    python main.py

Требуется Python 3.10+.

## Использование

### Хоткей

`Ctrl+Alt+Space` — показать/скрыть окно.

Если комбинация занята другой программой, поменяйте в `config.yaml` (см. ниже) на `ctrl+shift+space`, `alt+space` или любую свободную.

### Команды

Все команды начинаются со слеша. Слеш не обязателен — `openset` и `/openset` работают одинаково.

| Команда | Что делает |
|---|---|
| `/openset <путь> <алиас>` | Зарегистрировать файл, папку или программу под коротким именем |
| `/open <алиас>` | Открыть зарегистрированное (или прямой путь) |
| `/openlist` | Список всех зарегистрированных алиасов |
| `/opendel <алиас>` | Удалить регистрацию |
| `/calc <выражение>` | Калькулятор |
| `/lang <ru\|en>` | Сменить язык интерфейса (ru/en) |
| `/help` | Справка по командам |
| `/settings` | Открыть окно настроек |
| `/clear` | Очистить вывод |
| `/restart` | Перезапустить приложение |
| `/exit` | Закрыть приложение |

### Примеры

    /openset "C:\Users\me\Documents" docs
    /open docs

    /openset "C:\Program Files\Microsoft VS Code\Code.exe" code
    /open code

    /calc 2+2
    /calc sqrt(2)*pi
    /calc (2+3)*4/2
    /calc ans*2

### Калькулятор

Поддерживает:

- Арифметику: `+ - * / // % **`, скобки
- Степень: `2^10` или `2**10`
- Функции: `sqrt, abs, round, min, max, sin, cos, tan, log, log10, exp, floor, ceil, factorial`
- Константы: `pi, e, tau`
- `ans` — результат предыдущего вычисления в текущей сессии

Безопасен: не выполняет произвольный код, только числа и разрешённые операции.

## Автодополнение

- `/` → список всех команд
- `/open <начало>` → список зарегистрированных алиасов
- `/lang <код>` → подсказка языков `en` и `ru`
- `/openset "C:\Prog` → список файлов и папок, навигация по файловой системе

Клавиши:

| Клавиша | Действие |
|---|---|
| `↑` `↓` | Выбрать пункт в подсказке / листать историю команд |
| `Tab` | Подставить выбранное в поле ввода |
| `Enter` | Выполнить (с навигацией по подсказке — подставить и выполнить) |
| `Esc` | Скрыть подсказку / скрыть окно |

История команд хранится между запусками — до 100 последних.

## Настройка

### Конфиг

`%APPDATA%\LauncherLauncher\config.yaml`

Открыть из трея: правый клик по иконке → **Открыть конфиг**.

    hotkey: ctrl+alt+space

    verbs:
      openset:  openset
      open:     open
      openlist: openlist
      opendel:  opendel
      calc:     calc
      lang:     lang
      help:     help
      exit:     exit

    window:
      x: 200
      y: 200
      width: 680
      height: 460
      always_on_top: true
      autohide_on_blur: true
      start_hidden: false

    theme: default
    language: ru

    shortcuts:
      docs: "C:\\Users\\me\\Documents"
      code: "C:\\Program Files\\Microsoft VS Code\\Code.exe"

### Переименование команд

Любой глагол можно переименовать в `verbs`:

    verbs:
      openset: fset        # теперь /fset вместо /openset
      open: o
      calc: c

Это работает и в автодополнении — подсказки сразу показывают новые имена.

### Темы

`%APPDATA%\LauncherLauncher\themes\default.json`

Открыть из трея: правый клик по иконке → **Открыть папку тем**.

Тема — это JSON с цветами, шрифтом и радиусом:

    {
      "name": "Default",
      "theme_version": 2,
      "window_bg":     "#111214",
      "window_border": "#26282e",
      "input_bg":      "#17191d",
      "input_fg":      "#e7e9ee",
      "list_bg":       "#0d0e11",
      "list_fg":       "#b8bec8",
      "list_error":    "#e06c75",
      "accent":        "#7aa2f7",
      "footer_fg":     "#5f6570",
      "list_hover":    "#1b1e23",
      "font_family":   "Segoe UI",
      "font_size":     14,
      "font_mono":     "Consolas",
      "corner_radius": 8
    }

Создайте свой файл (`mytheme.json`), поставьте `theme: mytheme` в конфиге, перезапустите. Недостающие ключи автоматически берутся из дефолтной темы — можно переопределить только то, что хочется.

Палитра по умолчанию — минималистичный графит с акцентом `#7aa2f7`.

## Сборка `.exe` из исходников

    pip install pyinstaller
    pyinstaller --onefile --windowed --name Ville --icon icon.ico --add-data "icon.ico;." main.py

Готовый файл — `dist\Ville.exe`.

## Трей

Правый клик по иконке в трее:

- **Показать** (или двойной клик) — вызвать окно
- **Открыть конфиг** — открыть `config.yaml`
- **Открыть папку тем** — открыть папку с темами
- **Выход** — закрыть приложение (или команда `/exit`)

## Известные ограничения

- Только Windows.
- Нет автопроверки обновлений — новые версии скачиваются вручную из Releases.
- `keyboard` (глобальный хоткей) иногда конфликтует с антивирусами — если хоткей перестал работать, проверьте карантин.

Присылайте баги и предложения в [Issues](https://github.com/Rakevill/Ville/issues).

## О проекте

Код написан преимущественно с помощью AI-ассистента (DeepSeek) и
отредактирован вручную. Функциональность проверена тестами и ручным
использованием, но возможны неточности, которые обычно не встречаются
в коде, написанном человеком «с нуля».

Если вы нашли баг или странное решение — это ожидаемо. Issues приветствуются.

## Лицензия

MIT — см. [LICENSE](LICENSE).

---

## English

> A launcher panel for Windows with slash-console style commands, path and alias autocomplete, a calculator, and customizable themes.

![version](https://img.shields.io/badge/version-0.0.6--beta-blue)
![platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![license](https://img.shields.io/badge/license-MIT-green)

**Language:** [Русский](README.md)

> ⚠️ **AI-generated code.** This project was written mostly with the help of an
> AI assistant. See [About the project](#about-the-project) below.

## What it is

Ville is a small window bound to a hotkey. Press `Ctrl+Alt+Space` — it appears; type a command and press Enter. Press the hotkey again — it hides. One input line instead of the mouse and Start menu search.

## Installation

### Prebuilt `.exe`

Download `Ville.exe` from [Releases](https://github.com/Rakevill/Ville/releases/latest) and run it. The app lives in the system tray; the window is summoned by the hotkey.

### From source

    git clone https://github.com/Rakevill/Ville.git
    cd Ville
    pip install -r requirements.txt
    python main.py

Python 3.10+ is required.

## Usage

### Hotkey

`Ctrl+Alt+Space` — show/hide the window.

If the combination is taken by another program, change it in `config.yaml` (see below) to `ctrl+shift+space`, `alt+space`, or any free combination.

### Commands

All commands start with a slash. The slash is optional — `openset` and `/openset` work the same.

| Command | What it does |
|---|---|
| `/openset <path> <alias>` | Register a file, folder, or program under a short name |
| `/open <alias>` | Open a registered path (or a direct path) |
| `/openlist` | List all registered aliases |
| `/opendel <alias>` | Remove a registration |
| `/calc <expression>` | Calculator |
| `/lang <ru\|en>` | Change interface language (ru/en) |
| `/help` | Command help |
| `/settings` | Open the settings window |
| `/clear` | Clear the output |
| `/restart` | Restart the app |
| `/exit` | Close the app |

### Examples

    /openset "C:\Users\me\Documents" docs
    /open docs

    /openset "C:\Program Files\Microsoft VS Code\Code.exe" code
    /open code

    /calc 2+2
    /calc sqrt(2)*pi
    /calc (2+3)*4/2
    /calc ans*2

### Calculator

Supports:

- Arithmetic: `+ - * / // % **`, parentheses
- Power: `2^10` or `2**10`
- Functions: `sqrt, abs, round, min, max, sin, cos, tan, log, log10, exp, floor, ceil, factorial`
- Constants: `pi, e, tau`
- `ans` — the result of the previous calculation in the current session

Safe: it does not execute arbitrary code, only numbers and allowed operations.

## Autocomplete

- `/` → list of all commands
- `/open <prefix>` → list of registered aliases
- `/lang <code>` → language hints `en` and `ru`
- `/openset "C:\Prog` → list of files and folders, filesystem navigation

Keys:

| Key | Action |
|---|---|
| `↑` `↓` | Select an item in the suggestion list / browse command history |
| `Tab` | Insert the selected item into the input field |
| `Enter` | Execute (with an active suggestion — insert and execute) |
| `Esc` | Hide suggestions / hide the window |

Command history is persisted across launches — up to the last 100 commands.

## Configuration

### Config file

`%APPDATA%\LauncherLauncher\config.yaml`

Open from the tray: right-click the icon → **Open config** (Russian UI: «Открыть конфиг»).

    hotkey: ctrl+alt+space

    verbs:
      openset:  openset
      open:     open
      openlist: openlist
      opendel:  opendel
      calc:     calc
      lang:     lang
      help:     help
      exit:     exit

    window:
      x: 200
      y: 200
      width: 680
      height: 460
      always_on_top: true
      autohide_on_blur: true
      start_hidden: false

    theme: default
    language: ru

    shortcuts:
      docs: "C:\\Users\\me\\Documents"
      code: "C:\\Program Files\\Microsoft VS Code\\Code.exe"

### Renaming commands

Any verb can be renamed in `verbs`:

    verbs:
      openset: fset        # now /fset instead of /openset
      open: o
      calc: c

This works in autocomplete too — suggestions immediately show the new names.

### Themes

`%APPDATA%\LauncherLauncher\themes\default.json`

Open from the tray: right-click the icon → **Open themes folder** (Russian UI: «Открыть папку тем»).

A theme is a JSON file with colors, font, and radius:

    {
      "name": "Default",
      "theme_version": 2,
      "window_bg":     "#111214",
      "window_border": "#26282e",
      "input_bg":      "#17191d",
      "input_fg":      "#e7e9ee",
      "list_bg":       "#0d0e11",
      "list_fg":       "#b8bec8",
      "list_error":    "#e06c75",
      "accent":        "#7aa2f7",
      "footer_fg":     "#5f6570",
      "list_hover":    "#1b1e23",
      "font_family":   "Segoe UI",
      "font_size":     14,
      "font_mono":     "Consolas",
      "corner_radius": 8
    }

Create your own file (`mytheme.json`), set `theme: mytheme` in the config, and restart. Missing keys are automatically taken from the default theme — you can override only what you want.

The default palette is a minimalist graphite scheme with a `#7aa2f7` accent.

## Building `.exe` from source

    pip install pyinstaller
    pyinstaller --onefile --windowed --name Ville --icon icon.ico --add-data "icon.ico;." main.py

The result is `dist\Ville.exe`.

## Tray

Right-click the tray icon:

- **Show** (or double-click) — summon the window
- **Open config** — open `config.yaml`
- **Open themes folder** — open the themes directory
- **Exit** — close the app (or the `/exit` command)

## Known limitations

- Windows only.
- No automatic update check — download new versions manually from Releases.
- `keyboard` (global hotkey) sometimes conflicts with antivirus software — if the hotkey stops working, check the quarantine.

Send bugs and suggestions to [Issues](https://github.com/Rakevill/Ville/issues).

## About the project

The code was written mostly with the help of an AI assistant (DeepSeek) and
edited by hand. Functionality has been verified with tests and manual use,
but there may be rough edges that are unusual in code written by a human
from scratch.

If you find a bug or an odd solution — that's expected. Issues are welcome.

## License

MIT — see [LICENSE](LICENSE).
