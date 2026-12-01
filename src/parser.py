"""Модуль синтаксического разбора и сериализации в YAML."""

from pathlib import Path
from typing import Any, Dict
import yaml
from lark import Lark, UnexpectedInput
from lark.exceptions import VisitError
from src.evaluator import ConfigSemanticError, ConfigTransformer

GRAMMAR_PATH = Path(__file__).parent / "grammar.lark"


class ConfigSyntaxError(Exception):
    """Исключение при синтаксической ошибке во входном тексте."""


def build_parser() -> Lark:
    """Создает и возвращает экземпляр синтаксического анализатора Lark."""
    grammar_text = GRAMMAR_PATH.read_text(encoding="utf-8")
    return Lark(grammar_text, start="start", parser="lalr")


def parse_config(source_text: str) -> Dict[str, Any]:
    """Разбирает текст на учебном языке и возвращает словарь данных."""
    parser = build_parser()
    try:
        tree = parser.parse(source_text)
    except UnexpectedInput as exc:
        raise ConfigSyntaxError(
            f"Синтаксическая ошибка (строка {exc.line}, "
            f"столбец {exc.column}): {exc}"
        ) from exc

    transformer = ConfigTransformer()
    try:
        return transformer.transform(tree)
    except VisitError as exc:
        if isinstance(exc.orig_exc, ConfigSemanticError):
            raise exc.orig_exc from exc
        raise


def translate_to_yaml(source_text: str) -> str:
    """Транслирует входной конфигурационный текст в строку формата YAML."""
    data = parse_config(source_text)
    return yaml.safe_dump(
        data,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )