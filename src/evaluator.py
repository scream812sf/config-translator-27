"""Модуль вычисления константных выражений и преобразования AST."""

from typing import Any, Dict, List
from lark import Transformer, v_args

OCTAL_BASE = 8
EXPECTED_PAIR_ITEMS = 2


class ConfigSemanticError(Exception):
    """Исключение при семантической ошибке в конфигурации."""


@v_args(inline=True)
class ConfigTransformer(Transformer):
    """Преобразователь дерева разбора Lark в структуры Python."""

    def __init__(self) -> None:
        """Инициализирует таблицу констант."""
        super().__init__()
        self.constants: Dict[str, Any] = {}

    def number(self, token: Any) -> int:
        """Преобразует восьмеричный строковый токен в целое число."""
        return int(str(token), OCTAL_BASE)

    def var_ref(self, token: Any) -> Any:
        """Возвращает значение объявленной константы по имени."""
        name = str(token)
        if name not in self.constants:
            raise ConfigSemanticError(f"Неизвестная константа: {name}")
        return self.constants[name]

    def const_decl(self, name_token: Any, value: Any) -> None:
        """Сохраняет объявленную константу в таблицу."""
        self.constants[str(name_token)] = value
        return None

    def const_expr(self, result: Any) -> Any:
        """Возвращает результат вычисления константного выражения."""
        return result

    def add_expr(self, left: Any, right: Any) -> int:
        """Вычисляет операцию сложения двух числовых операндов."""
        self._ensure_numbers(left, right, "+")
        return left + right

    def pow_expr(self, base: Any, exp: Any) -> int:
        """Вычисляет возведение в степень pow(base, exp)."""
        self._ensure_numbers(base, exp, "pow")
        return base ** exp

    def dict_pair(self, key_token: Any, value: Any) -> tuple:
        """Формирует пару ключ-значение для словаря."""
        return (str(key_token), value)

    def dict_value(self, *pairs: tuple) -> Dict[str, Any]:
        """Собирает словарь из пар ключ-значение."""
        result: Dict[str, Any] = {}
        for pair in pairs:
            if len(pair) == EXPECTED_PAIR_ITEMS:
                key, val = pair
                result[key] = val
        return result

    def start(self, *statements: Any) -> Dict[str, Any]:
        """Возвращает итоговый корневой словарь конфигурации."""
        dicts: List[Dict[str, Any]] = [
            item for item in statements if isinstance(item, dict)
        ]
        if not dicts:
            return {}
        merged: Dict[str, Any] = {}
        for item in dicts:
            merged.update(item)
        return merged

    def _ensure_numbers(self, left: Any, right: Any, op_name: str) -> None:
        """Проверяет, что оба операнда являются целыми числами."""
        if not isinstance(left, int) or not isinstance(right, int):
            raise ConfigSemanticError(
                f"Операция '{op_name}' поддерживает только числа"
            )