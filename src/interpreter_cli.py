"""Интерфейс командной строки (CLI) интерпретатора УВМ (Этап 3)."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TextIO

from src.interpreter import (
    DEFAULT_DATA_MEMORY_SIZE,
    InterpreterError,
    MemoryRange,
    UvmInterpreter,
    UvmMemory,
    format_dump_json,
    parse_memory_range,
)

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
DUMP_ENCODING = "utf-8"


def build_interpreter_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки интерпретатора УВМ."""
    parser = argparse.ArgumentParser(
        prog="uvm-run",
        description=(
            "Интерпретатор учебной виртуальной машины (УВМ), вариант №26."
        ),
    )
    parser.add_argument(
        "binary_path",
        type=Path,
        help="Путь к бинарному файлу с ассемблированной программой (.bin).",
    )
    parser.add_argument(
        "dump_path",
        type=Path,
        help="Путь к JSON-файлу для сохранения дампа памяти (.json).",
    )
    parser.add_argument(
        "memory_range",
        type=str,
        help="Диапазон адресов памяти для дампа (START:END или START-END).",
    )
    return parser


def validate_interpreter_paths(binary_path: Path, dump_path: Path) -> None:
    """Проверяет существование бинарного файла и допустимость пути дампа."""
    if not binary_path.is_file():
        raise FileNotFoundError(
            f"Бинарный файл программы не найден: '{binary_path}'"
        )
    if dump_path.is_dir():
        raise IsADirectoryError(
            f"Путь дампа указывает на директорию: '{dump_path}'"
        )


def compute_memory_size(mem_range: MemoryRange) -> int:
    """Выбирает достаточный размер памяти данных с учетом диапазона дампа."""
    required_size = mem_range.end + EXIT_FAILURE
    return max(DEFAULT_DATA_MEMORY_SIZE, required_size)


def save_memory_dump(dump_path: Path, dump_json: str) -> None:
    """Создает родительские каталоги и записывает JSON-дамп памяти в файл."""
    dump_path.parent.mkdir(parents=True, exist_ok=True)
    dump_path.write_text(dump_json + "\n", encoding=DUMP_ENCODING)


def run_interpreter_cli(
    argv: Sequence[str] | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Запускает интерпретацию бинарной программы и сохраняет дамп памяти."""
    out_stream = stdout if stdout is not None else sys.stdout
    err_stream = stderr if stderr is not None else sys.stderr
    args = build_interpreter_parser().parse_args(argv)
    try:
        validate_interpreter_paths(args.binary_path, args.dump_path)
        mem_range = parse_memory_range(args.memory_range)
        code_bytes = args.binary_path.read_bytes()
        memory = UvmMemory(code_bytes, compute_memory_size(mem_range))
        executed = UvmInterpreter(memory).run()
        dump_json = format_dump_json(memory.dump_range(mem_range))
        save_memory_dump(args.dump_path, dump_json)
    except (OSError, InterpreterError) as exc:
        print(f"Ошибка: {exc}", file=err_stream)
        return EXIT_FAILURE
    print(f"Выполнено команд: {executed}", file=out_stream)
    return EXIT_SUCCESS


def main() -> None:
    """Точка входа при запуске интерпретатора УВМ из командной строки."""
    sys.exit(run_interpreter_cli())


if __name__ == "__main__":
    main()
