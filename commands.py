"""Реестр команд и их исполнение.

Глаголы:
  /openset <путь> <алиас>   — зарегистрировать файл/папку/программу
  /open <алиас|путь>        — открыть
  /openlist                 — список зарегистрированного
  /opendel <алиас>          — удалить регистрацию
  /calc <выражение>         — вычислить
  /lang <ru|en>             — сменить язык интерфейса

Имена глаголов настраиваются в config.verbs — если пользователь
переименовал 'openset' → 'fset', он вводит /fset, а код всё равно
вызывает cmd_openset. Обратный маппинг строится в __init__.
"""
import os
import re
from pathlib import Path

import calc
from i18n import SUPPORTED, get_language, set_language, tr
from parser import parse, ParseError


# алфавит алиасов: латинские буквы, цифры, _ и -, длина 1..32
ALIAS_RE = re.compile(r'^[A-Za-z0-9_\-]{1,32}$')


def validate_alias_name(alias, verb_names=()):
    """Единая проверка алиаса для /openset и диалога из проводника.
    Бросает ValueError с понятным пользователю текстом."""
    if not isinstance(alias, str) or not ALIAS_RE.match(alias):
        raise ValueError(tr(
            'Недопустимый алиас "{alias}". '
            'Разрешены латинские буквы, цифры, _ и -, длина 1–32.',
            alias=alias,
        ))
    if alias.lower() in {str(v).lower() for v in verb_names if v}:
        raise ValueError(
            tr('Алиас "{alias}" совпадает с именем команды. Выберите другой.', alias=alias)
        )


class CommandError(Exception):
    """Ожидаемая ошибка выполнения команды — показывается пользователю."""
    pass
class ExitRequested(Exception):
    """Сигнал: пользователь запросил выход. Ловится в window.py."""
    pass
class SettingsRequested(Exception):
    """Сигнал: открыть окно настроек. Ловится в window.py."""
    pass
class ClearRequested(Exception):
    """Сигнал: очистить вывод. Ловится в window.py."""
    pass
class RestartRequested(Exception):
    """Сигнал: перезапустить приложение."""
    pass


class CommandRegistry:
    def __init__(self, config):
        self.config = config
        # {'fset': 'openset', 'open': 'open', ...}
        # ключ — то, что печатает пользователь (в нижнем регистре:
        # parser приводит глагол к нижнему, так что /Calc и /calc равны),
        # значение — суффикс cmd_*
        self._verb_keys = {v.lower(): k for k, v in config.verbs.items()}
        # результат последнего /calc — только в памяти, в YAML не пишется
        self._last_ans = None

    # ---------- публичный API ----------
    def execute(self, text: str) -> str:
        """Разобрать и выполнить строку. Возвращает текст для лога
        или пустую строку, если показывать нечего. Бросает CommandError
        для понятных пользователю ошибок."""
        try:
            parsed = parse(text)
        except ParseError as e:
            raise CommandError(str(e))
        if parsed is None:
            return ''

        verb_key = self._verb_keys.get(parsed.verb)
        if verb_key is None:
            raise CommandError(tr('Неизвестная команда: /{verb}', verb=parsed.verb))

        handler = getattr(self, f'cmd_{verb_key}', None)
        if handler is None:
            raise CommandError(tr('Команда /{verb} не реализована', verb=parsed.verb))

        return handler(parsed.args, parsed.force) or ''

    # ---------- /openset ----------
    def cmd_openset(self, args, force):
        if len(args) < 2:
            raise CommandError(tr(
                'Использование: /openset <путь> <алиас>\n'
                'Пример: /openset "C:\\Users\\me\\Documents" docs'
            ))
        if len(args) > 2:
            raise CommandError(tr(
                'Слишком много аргументов. Путь с пробелами берите в кавычки:\n'
                '/openset "C:\\Program Files\\App" alias'
            ))

        path = self._normalize_path(args[0])
        alias = args[1]
        self._validate_alias(alias)

        exists = Path(path).exists()
        if not exists and not force:
            raise CommandError(tr(
                'Путь не существует: {path}\n'
                'Зарегистрировать на будущее — добавьте --force',
                path=path,
            ))

        table = self.config.shortcuts
        existing_key = self._find_alias(table, alias)
        if existing_key is not None and not force:
            current = table[existing_key]
            if existing_key != alias or current.lower() != path.lower():
                raise CommandError(tr(
                    'Алиас "{alias}" уже занят: {current}\n'
                    'Перезаписать: /openset --force "{path}" {alias}\n'
                    'Удалить: /opendel {existing_key}',
                    alias=alias, current=current, path=path, existing_key=existing_key,
                ))
        if existing_key is not None and existing_key != alias:
            del table[existing_key]

        table[alias] = path
        self.config.save()
        return tr('Зарегистрировано: {alias} → {path}', alias=alias, path=path)

    # ---------- /open ----------
    def cmd_open(self, args, force):
        if not args:
            raise CommandError(tr('Использование: /open <алиас|путь>'))

        alias = args[0]
        table = self.config.shortcuts
        key = self._find_alias(table, alias)

        if key is not None:
            path = table[key]
            if not Path(path).exists():
                raise CommandError(tr(
                    'Путь не найден: {path}\n'
                    'Алиас сохранён. Удалить: /opendel {key}',
                    path=path, key=key,
                ))
        else:
            # fallback: пользователь мог ввести путь напрямую
            expanded = os.path.expandvars(alias)
            if not Path(expanded).exists():
                raise CommandError(tr(
                    'Алиас "{alias}" не зарегистрирован и путь не найден\n'
                    'Зарегистрировать: /openset "{alias}" <алиас>',
                    alias=alias,
                ))
            path = expanded

        try:
            os.startfile(path)  # Windows: как двойной клик в проводнике
        except OSError as e:
            raise CommandError(tr('Не удалось открыть {path}: {e}', path=path, e=e))
        return tr('Открыто: {path}', path=path)

    # ---------- /openlist ----------
    def cmd_openlist(self, args, force):
        table = self.config.shortcuts
        if not table:
            return tr('Список пуст. Добавьте: /openset "<путь>" <алиас>')
        lines = [tr('Зарегистрировано:')]
        for name in sorted(table, key=lambda s: str(s).lower()):
            path = table[name]
            mark = '' if Path(path).exists() else tr('  (путь не найден)')
            lines.append(f'  {name} → {path}{mark}')
        return '\n'.join(lines)

    # ---------- /opendel ----------
    def cmd_opendel(self, args, force):
        if not args:
            raise CommandError(tr('Использование: /opendel <алиас>'))
        alias = args[0]
        table = self.config.shortcuts
        key = self._find_alias(table, alias)
        if key is None:
            raise CommandError(tr('Алиас "{alias}" не найден', alias=alias))
        del table[key]
        self.config.save()
        return tr('Удалено: {key}', key=key)

    # ---------- /calc ----------
    def cmd_calc(self, args, force):
        # --force для /calc смысла не имеет: если пользователь ввёл
        # /calc --force 2+2, parser вынул флаг, а в args осталось ['2+2'].
        # Просто игнорируем force, считаем выражение.
        if not args:
            raise CommandError(tr('Использование: /calc <выражение>'))

        expr = ' '.join(args)
        try:
            result = calc.evaluate(expr, self._last_ans)
            formatted = calc.format_result(result)
        except calc.CalcError as e:
            raise CommandError(str(e))

        self._last_ans = result
        return f'= {formatted}'

    # ---------- /lang ----------
    def cmd_lang(self, args, force):
        if not args:
            return tr('Язык: {lang}. Доступные: ru, en', lang=get_language())
        if len(args) > 1:
            raise CommandError(tr('Использование: /lang <ru|en>'))
        code = args[0].strip().lower()
        if code not in SUPPORTED:
            raise CommandError(tr(
                'Неизвестный язык: {code}. Доступные: ru, en', code=args[0],
            ))
        self.config.data['language'] = code
        self.config.save()
        set_language(code)
        return tr('Язык изменён: {lang}', lang=code)

    # ---------- /help ----------
    def cmd_help(self, args, force):
        descriptions = {
            'openset':  'зарегистрировать путь под алиасом',
            'open':     'открыть алиас или путь',
            'openlist': 'список зарегистрированного',
            'opendel':  'удалить алиас',
            'calc':     'вычислить (ans, sqrt, pi, ...)',
            'lang':     'сменить язык (ru/en)',
            'settings': 'открыть настройки',
            'help':     'эта справка',
            'clear':    'очистить вывод',
            'restart':  'перезапустить приложение',
            'exit':     'закрыть приложение',
        }
        lines = [tr('Доступные команды:'), '']
        for key, user_name in self.config.verbs.items():
            desc = tr(descriptions.get(key, '')) if key in descriptions else ''
            lines.append(f'  /{user_name:<10} {desc}')
        lines += [
            '',
            tr('Примеры:'),
            '  /openset "C:\\Users\\me\\Documents" docs',
            '  /open docs',
            '  /calc sqrt(2)*pi',
        ]
        return '\n'.join(lines)

    # ---------- /exit ----------
    def cmd_exit(self, args, force):
        raise ExitRequested()
    def cmd_settings(self, args, force):
        raise SettingsRequested()
    def cmd_clear(self, args, force):
        raise ClearRequested()
    def cmd_restart(self, args, force):
        raise RestartRequested()

    # ---------- helpers ----------
    @staticmethod
    def _normalize_path(raw: str) -> str:
        """Раскрыть %VAR% и привести к абсолютному пути."""
        expanded = os.path.expandvars(raw)
        try:
            return str(Path(expanded).resolve())
        except OSError as e:
            raise CommandError(tr('Путь невалиден: {e}', e=e))

    @staticmethod
    def _find_alias(table: dict, alias: str):
        """Найти ключ алиаса без учёта регистра (Docs == docs)."""
        if alias in table:
            return alias
        low = alias.lower()
        for key in table:
            if isinstance(key, str) and key.lower() == low:
                return key
        return None

    def _validate_alias(self, alias: str) -> None:
        try:
            validate_alias_name(alias, self.config.verbs.values())
        except ValueError as e:
            raise CommandError(str(e))
