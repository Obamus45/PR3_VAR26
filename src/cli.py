"""Интерфейс командной строки (CLI) ассемблера УВМ (Этап 2)."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from src.encoder import encode_program, format_program_bytes
from src.models import AssemblerError, InstructionIR
from src.parser import assemble_to_ir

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
        help="Режим тестирования (вывод байтового представления команд).",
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


def write_binary_output(output_path: Path, machine_code: bytes) -> None:
    """Создает родительские каталоги и сохраняет двоичный машинный код."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(machine_code)


def report_assembly_result(
    instructions: Sequence[InstructionIR],
    test_mode: bool,
    out_stream: TextIO,
) -> None:
    """Выводит число ассемблированных команд и байты в режиме --test."""
    print(f"Ассемблировано команд: {len(instructions)}", file=out_stream)
    if test_mode:
        byte_dump = format_program_bytes(instructions)
        if byte_dump:
            print(byte_dump, file=out_stream)


def run_cli(
    argv: Sequence[str] | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Выполняет ассемблирование файла, запись бинарного кода и отчет."""
    out_stream = stdout if stdout is not None else sys.stdout
    err_stream = stderr if stderr is not None else sys.stderr
    args = build_argument_parser().parse_args(argv)
    try:
        validate_paths(args.input_path, args.output_path)
        source_text = args.input_path.read_text(encoding=SOURCE_ENCODING)
        instructions = assemble_to_ir(source_text)
        machine_code = encode_program(instructions)
        write_binary_output(args.output_path, machine_code)
    except (OSError, AssemblerError) as exc:
        print(f"Ошибка: {exc}", file=err_stream)
        return EXIT_FAILURE
    report_assembly_result(instructions, args.test, out_stream)
    return EXIT_SUCCESS


def main() -> None:
    """Точка входа при запуске модуля ассемблера из командной строки."""
    sys.exit(run_cli())


if __name__ == "__main__":
    main()
