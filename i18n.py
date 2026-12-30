"""Локализация интерфейса: русский (по умолчанию) и английский.

Ключ перевода — исходная русская строка. tr() подставляет аргументы
через str.format, если они переданы.
"""
import threading

SUPPORTED = ('ru', 'en')

_lock = threading.Lock()
_language = 'ru'

_EN = {
    # ---------- общие / ошибки ----------
    'Ошибка': 'Error',
    'Ошибка: {e}': 'Error: {e}',
    'Команда…': 'Command…',

    # ---------- алиасы ----------
    'Недопустимый алиас "{alias}". Разрешены латинские буквы, цифры, _ и -, длина 1–32.':
        'Invalid alias "{alias}". Allowed: Latin letters, digits, _ and -, length 1–32.',
    'Алиас "{alias}" совпадает с именем команды. Выберите другой.':
        'Alias "{alias}" conflicts with a command name. Choose another.',
    'Алиас «{name}» уже занят': 'Alias "{name}" is already taken',
    'Путь не существует: {path}': 'Path does not exist: {path}',
    'Зарегистрировано: {alias} → {path}': 'Registered: {alias} → {path}',
    'Зарегистрировано:': 'Registered:',
    '  (путь не найден)': '  (path not found)',
    'Список пуст. Добавьте: /openset "<путь>" <алиас>':
        'The list is empty. Add one: /openset "<path>" <alias>',
    'Удалено: {key}': 'Deleted: {key}',
    'Открыто: {path}': 'Opened: {path}',
    'Не удалось открыть {path}: {e}': 'Failed to open {path}: {e}',
    'Путь не найден: {path}\nАлиас сохранён. Удалить: /opendel {key}':
        'Path not found: {path}\nAlias is saved. Delete: /opendel {key}',
    'Алиас "{alias}" не зарегистрирован и путь не найден\nЗарегистрировать: /openset "{alias}" <алиас>':
        'Alias "{alias}" is not registered and the path was not found\nRegister: /openset "{alias}" <alias>',
    'Алиас "{alias}" уже занят: {current}\nПерезаписать: /openset --force "{path}" {alias}\nУдалить: /opendel {existing_key}':
        'Alias "{alias}" is already taken: {current}\nOverwrite: /openset --force "{path}" {alias}\nDelete: /opendel {existing_key}',
    'Путь не существует: {path}\nЗарегистрировать на будущее — добавьте --force':
        'Path does not exist: {path}\nTo register it anyway, add --force',
    'Алиас "{alias}" не найден': 'Alias "{alias}" not found',
    'Путь невалиден: {e}': 'Invalid path: {e}',
    'Путь не существует: {path}': 'Path does not exist: {path}',

    # ---------- команды ----------
    'Неизвестная команда: /{verb}': 'Unknown command: /{verb}',
    'Ошибка в кавычках: {e}': 'Quote error: {e}',
    'Команда /{verb} не реализована': 'Command /{verb} is not implemented',
    'Использование: /openset <путь> <алиас>\nПример: /openset "C:\\Users\\me\\Documents" docs':
        'Usage: /openset <path> <alias>\nExample: /openset "C:\\Users\\me\\Documents" docs',
    'Слишком много аргументов. Путь с пробелами берите в кавычки:\n/openset "C:\\Program Files\\App" alias':
        'Too many arguments. Quote paths containing spaces:\n/openset "C:\\Program Files\\App" alias',
    'Использование: /open <алиас|путь>': 'Usage: /open <alias|path>',
    'Использование: /opendel <алиас>': 'Usage: /opendel <alias>',
    'Использование: /calc <выражение>': 'Usage: /calc <expression>',
    'Использование: /lang <ru|en>': 'Usage: /lang <ru|en>',
    'Доступные команды:': 'Available commands:',
    'Примеры:': 'Examples:',
    'зарегистрировать путь под алиасом': 'register a path under an alias',
    'открыть алиас или путь': 'open an alias or path',
    'список зарегистрированного': 'list registered aliases',
    'удалить алиас': 'delete an alias',
    'вычислить (ans, sqrt, pi, ...)': 'calculate (ans, sqrt, pi, ...)',
    'эта справка': 'this help',
    'закрыть приложение': 'close the app',
    'очистить вывод': 'clear the output',
    'перезапустить приложение': 'restart the app',
    'открыть настройки': 'open settings',
    'сменить язык (ru/en)': 'change language (ru/en)',
    'Язык: {lang}. Доступные: ru, en': 'Language: {lang}. Available: ru, en',
    'Неизвестный язык: {code}. Доступные: ru, en':
        'Unknown language: {code}. Available: ru, en',
    'Язык изменён: {lang}': 'Language changed: {lang}',

    # ---------- калькулятор ----------
    'Логические значения не поддерживаются': 'Boolean values are not supported',
    'Недопустимая константа: {value}': 'Invalid constant: {value}',
    'ans недоступен — нет предыдущего результата': 'ans is unavailable — no previous result',
    'Неизвестное имя: {name}': 'Unknown name: {name}',
    'Оператор не разрешён: {name}': 'Operator is not allowed: {name}',
    'Слишком большая степень (|показатель| > 10000)': 'Exponent is too large (|exponent| > 10000)',
    'Деление на ноль': 'Division by zero',
    'Слишком большое число': 'Number is too large',
    'Результат не является действительным числом (комплексные числа не поддерживаются)':
        'Result is not a real number (complex numbers are not supported)',
    'Результат не является действительным числом': 'Result is not a real number',
    'Унарный оператор не разрешён': 'Unary operator is not allowed',
    'Вызов функции не разрешён': 'Function call is not allowed',
    'Функция не разрешена: {fname}': 'Function is not allowed: {fname}',
    'Именованные аргументы не поддерживаются': 'Keyword arguments are not supported',
    'Недопустимая конструкция: {name}': 'Unsupported construct: {name}',
    'Пустое выражение': 'Empty expression',
    'Синтаксическая ошибка: {msg}': 'Syntax error: {msg}',
    'Результат не является числом': 'Result is not a number',
    'factorial принимает целое число': 'factorial expects an integer',
    'factorial от отрицательного числа': 'factorial of a negative number',
    'factorial: n ≤ 1000': 'factorial: n ≤ 1000',

    # ---------- трей / окно / уведомления ----------
    'Показать': 'Show',
    'Настройки…': 'Settings…',
    'Открыть конфиг': 'Open config',
    'Открыть папку тем': 'Open themes folder',
    'Выход': 'Exit',
    'Не удалось зарегистрировать хоткей «{hotkey}»: {e}':
        'Failed to register hotkey "{hotkey}": {e}',

    # ---------- настройки ----------
    'Ville — Настройки': 'Ville — Settings',
    'Внешний вид': 'Appearance',
    'Команды': 'Commands',
    'Общие': 'General',
    'Сохранить': 'Save',
    'Готово': 'Done',
    'Сброс…': 'Reset…',
    'Цвета темы': 'Theme colors',
    'Размеры': 'Sizes',
    'Размер шрифта': 'Font size',
    'Радиус закругления': 'Corner radius',
    'Изменить': 'Change',
    'Цвет: {key}': 'Color: {key}',
    'Фон окна': 'Window background',
    'Рамка окна': 'Window border',
    'Фон поля ввода': 'Input background',
    'Текст ввода': 'Input text',
    'Фон списка': 'List background',
    'Текст списка': 'List text',
    'Текст ошибок': 'Error text',
    'Подсветка при наведении': 'Hover highlight',
    'Акцент': 'Accent',
    'Футер': 'Footer',
    'зарегистрировать путь': 'register a path',
    'открыть алиас': 'open an alias',
    'список алиасов': 'list aliases',
    'удалить алиас': 'delete an alias',
    'калькулятор': 'calculator',
    'справка': 'help',
    'выход': 'exit',
    'настройки': 'settings',
    'очистить вывод': 'clear output',
    'перезапустить': 'restart',
    'сменить язык': 'change language',
    'Имя команды, которое вы вводите в поле.': 'The command name you type in the input.',
    'Запуск': 'Startup',
    'Запускать вместе с Windows': 'Launch with Windows',
    'Поведение окна': 'Window behavior',
    'Скрывать при клике вне окна': 'Hide when clicking outside the window',
    'Проводник': 'Explorer',
    'Пункт «Задать алиас в Ville» в меню': 'Item "Set alias in Ville" in the menu',
    'Горячая клавиша': 'Hotkey',
    'Клик по полю, затем комбинация. Enter — ОК, Esc — отмена.':
        'Click the field, then press a combination. Enter — OK, Esc — cancel.',
    'Нажмите комбинацию…': 'Press a combination…',
    '{combo}   [Enter — ОК, Esc — отмена]': '{combo}   [Enter — OK, Esc — cancel]',
    'Дождитесь окончания записи хоткея (Enter или Esc)':
        'Wait for hotkey capture to finish (Enter or Esc)',
    '«{name}»: имя не может быть пустым': '"{name}": name cannot be empty',
    '«{name}»: разрешены только буквы, цифры, _ и -':
        '"{name}": only letters, digits, _ and - are allowed',
    'Имя «{name}» используется дважды': 'Name "{name}" is used twice',
    '«{name}» уже занято как алиас': '"{name}" is already taken as an alias',
    '«{key}»: должно быть целое число': '"{key}": must be an integer',
    '«{key}»: минимум {min_value}': '"{key}": minimum {min_value}',
    'Хоткей не задан': 'Hotkey is not set',
    'Некорректный хоткей «{hotkey}»: {e}': 'Invalid hotkey "{hotkey}": {e}',
    'Не удалось изменить меню проводника: {e}': 'Failed to update Explorer menu: {e}',
    'Не удалось изменить автозапуск (нет доступа к реестру)':
        'Failed to change autostart (registry access denied)',
    'Не удалось сохранить тему: {e}': 'Failed to save theme: {e}',
    'Не удалось сохранить конфиг: {e}': 'Failed to save config: {e}',
    '✓ Сохранено': '✓ Saved',
    'Сброс к заводским настройкам': 'Reset to defaults',
    'Сбросить все настройки?\n\nБудут сброшены: цвета, команды, хоткей, автозапуск.\nЗарегистрированные алиасы (файлы/папки) НЕ удаляются.\n\nПриложение перезапустится.':
        'Reset all settings?\n\nThe following will be reset: colors, commands, hotkey, autostart.\nRegistered aliases (files/folders) are NOT deleted.\n\nThe app will restart.',

    # ---------- диалог алиаса / проводник ----------
    'Ville — Задать алиас': 'Ville — Set alias',
    'Имя для команды /open': 'Name for /open',
    'Отмена': 'Cancel',
    'Задать алиас в Ville': 'Set alias in Ville',
}


def get_language() -> str:
    return _language


def set_language(lang: str) -> bool:
    global _language
    code = str(lang or '').strip().lower()
    if code not in SUPPORTED:
        return False
    with _lock:
        _language = code
    return True


def tr(text: str, **kwargs) -> str:
    template = _EN.get(text, text) if _language == 'en' else text
    if kwargs:
        try:
            return template.format(**kwargs)
        except Exception:
            return template
    return template
