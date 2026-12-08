"""Тесты для всех конструкций учебного конфигурационного языка (вар. 27)."""

import pytest
import yaml
from src.cli import EXIT_ERROR, EXIT_SUCCESS, main
from src.evaluator import ConfigSemanticError
from src.parser import ConfigSyntaxError, parse_config, translate_to_yaml

OCTAL_TEN = 8
OCTAL_TWENTY_FIVE = 21
DEEP_VALUE = 7
EXPECTED_PORT = 8064
PORT_OFFSET = 16
EXPECTED_POW = 64
CPU_LIMIT = 4
RAM_LIMIT = 16
TIMEOUT_VALUE = 30
WORKERS_COUNT = 4


def test_octal_numbers_and_comments() -> None:
    """Проверяет разбор восьмеричных чисел и однострочных комментариев."""
    text = """
    \\ Комментарий перед словарем
    ([
        first: 0o10,
        second: 0O25, \\ комментарий в конце строки
    ])
    """
    result = parse_config(text)
    assert result == {"first": OCTAL_TEN, "second": OCTAL_TWENTY_FIVE}


def test_nested_dictionaries() -> None:
    """Проверяет многоуровневую вложенность словарей."""
    text = """
    ([
        outer: ([
            inner: ([
                deep_val: 0o7,
            ]),
        ]),
    ])
    """
    result = parse_config(text)
    assert result["outer"]["inner"]["deep_val"] == DEEP_VALUE


def test_constants_and_prefix_operations() -> None:
    """Проверяет объявление констант и префиксные операции + и pow()."""
    text = """
    base_port = 0o17600
    offset = 0o20
    power_base = 0o2
    power_exp = 0o6
    ([
        port: ^{base_port},
        next_port: ^{+ base_port offset},
        nested_calc: ^{+ ^{pow(power_base, power_exp)} 0o10},
    ])
    """
    result = parse_config(text)
    assert result["port"] == EXPECTED_PORT
    assert result["next_port"] == EXPECTED_PORT + PORT_OFFSET
    assert result["nested_calc"] == EXPECTED_POW + OCTAL_TEN


def test_dict_as_constant() -> None:
    """Проверяет использование словаря в качестве значения константы."""
    text = """
    default_limits = ([
        cpu: 0o4,
        ram: 0o20,
    ])
    ([
        service: ^{default_limits},
    ])
    """
    result = parse_config(text)
    assert result == {"service": {"cpu": CPU_LIMIT, "ram": RAM_LIMIT}}


def test_syntax_error_reporting() -> None:
    """Проверяет генерацию ошибки при некорректном синтаксисе."""
    bad_text = "([ invalid_number: 999 ])"
    with pytest.raises(ConfigSyntaxError):
        parse_config(bad_text)


def test_unknown_constant_error() -> None:
    """Проверяет ошибку обращения к необъявленной константе."""
    bad_text = "([ val: ^{missing_const} ])"
    with pytest.raises(ConfigSemanticError):
        parse_config(bad_text)


def test_yaml_serialization() -> None:
    """Проверяет корректность итоговой генерации YAML."""
    text = "([ timeout: 0o36 ])"
    yaml_str = translate_to_yaml(text)
    loaded = yaml.safe_load(yaml_str)
    assert loaded == {"timeout": TIMEOUT_VALUE}


def test_cli_execution(tmp_path, monkeypatch) -> None:
    """Проверяет работу CLI через ключи -i и -o."""
    in_file = tmp_path / "input.conf"
    out_file = tmp_path / "output.yaml"
    in_file.write_text("([ workers: 0o4 ])", encoding="utf-8")

    monkeypatch.setattr(
        "sys.argv", ["cli", "-i", str(in_file), "-o", str(out_file)]
    )
    assert main() == EXIT_SUCCESS
    assert yaml.safe_load(out_file.read_text(encoding="utf-8")) == {
        "workers": WORKERS_COUNT
    }

    monkeypatch.setattr(
        "sys.argv", ["cli", "-i", "non_existent.conf", "-o", str(out_file)]
    )
    assert main() == EXIT_ERROR