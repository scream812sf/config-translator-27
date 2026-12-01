"""Точка входа командной строки для транслятора конфигураций."""

import argparse
import sys
from pathlib import Path
from src.evaluator import ConfigSemanticError
from src.parser import ConfigSyntaxError, translate_to_yaml

EXIT_SUCCESS = 0
EXIT_ERROR = 1


def create_arg_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Транслятор учебного конфигурационного языка в YAML."
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Путь к входному конфигурационному файлу.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Путь к выходному YAML-файлу.",
    )
    return parser


def process_files(input_path: Path, output_path: Path) -> None:
    """Читает входной файл, выполняет трансляцию и записывает результат."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Входной файл не найден: {input_path}")
    source_text = input_path.read_text(encoding="utf-8-sig")
    yaml_output = translate_to_yaml(source_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(yaml_output, encoding="utf-8")


def main() -> int:
    """Запускает обработку аргументов и трансляцию файла."""
    parser = create_arg_parser()
    args = parser.parse_args()
    try:
        process_files(Path(args.input), Path(args.output))
    except (FileNotFoundError, ConfigSyntaxError, ConfigSemanticError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_SUCCESS


if __name__ == "__main__":
    sys.exit(main())