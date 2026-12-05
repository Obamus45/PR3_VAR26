"""Интерфейс командной строки (CLI) ассемблера УВМ (Этап 1)."""

import argparse
import sys
from pathlib import Path
from typing import Sequence, TextIO

from src.models import AssemblerError
from src.parser import assemble_to_ir, format_ir_lines

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
SOURCE_ENCODING = "utf-8"


def build_argument_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки для ассемблера УВМ."""
    parser = argparse.ArgumentParser(
        prog="uvm-asm",
        description=(
            "Ассемблер учебной виртуальной машины (УВМ), вариант №26."
        ),
    )
    parser.add_argument(
        "input_path",
        type=Path,
        help="Путь к исходному файлу с текстом программы (.asm).",
    )
    parser.add_argument(
        "output_path",
        type=Path,
        help="Путь к двоичному файлу-результату (.bin).",
    )
    parser.add_argument(
        "-t",
        "--test",
        action="store_true",
        help="Режим тестирования (вывод промежуточного представления).",
    )
    return parser


def validate_paths(input_path: Path, output_path: Path) -> None:
    """Проверяет корректность входного и выходного путей командной строки."""
    if not input_path.is_file():
        raise FileNotFoundError(
            f"Исходный файл не найден: '{input_path}'"
        )
    if output_path.is_dir():
        raise IsADirectoryError(
            f"Выходной путь указывает на директорию: '{output_path}'"
        )


def run_cli(
    argv: Sequence[str] | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Выполняет разбор аргументов, трансляцию в ИП и вывод результата."""
    out_stream = stdout if stdout is not None else sys.stdout
    err_stream = stderr if stderr is not None else sys.stderr
    parser = build_argument_parser()
    args = parser.parse_args(argv)
    try:
        validate_paths(args.input_path, args.output_path)
        source_text = args.input_path.read_text(encoding=SOURCE_ENCODING)
        instructions = assemble_to_ir(source_text)
    except (OSError, AssemblerError) as exc:
        print(f"Ошибка: {exc}", file=err_stream)
        return EXIT_FAILURE
    if args.test:
        formatted_output = format_ir_lines(instructions)
        if formatted_output:
            print(formatted_output, file=out_stream)
    else:
        print(
            f"Ассемблировано команд в промежуточное представление: "
            f"{len(instructions)}",
            file=out_stream,
        )
    return EXIT_SUCCESS


def main() -> None:
    """Точка входа при запуске модуля ассемблера из командной строки."""
    sys.exit(run_cli())


if __name__ == "__main__":
    main()
