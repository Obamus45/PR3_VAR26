"""Вспомогательные функции для сквозного тестирования программ УВМ."""

import io
import json
import tempfile
from pathlib import Path

from src.cli import EXIT_SUCCESS as ASM_EXIT_SUCCESS, run_cli
from src.interpreter_cli import EXIT_SUCCESS as RUN_EXIT_SUCCESS
from src.interpreter_cli import run_interpreter_cli


def assemble_and_execute(asm_path: Path, range_spec: str) -> dict[str, int]:
    """Компилирует .asm файл, запускает интерпретатор и возвращает дамп."""
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    with tempfile.TemporaryDirectory() as tmp_dir:
        bin_file = Path(tmp_dir) / "program.bin"
        dump_file = Path(tmp_dir) / "dump.json"
        asm_code = run_cli(
            [str(asm_path), str(bin_file)],
            stdout=out_buf,
            stderr=err_buf,
        )
        if asm_code != ASM_EXIT_SUCCESS:
            raise AssertionError(f"Ошибка ассемблера: {err_buf.getvalue()}")
        run_code = run_interpreter_cli(
            [str(bin_file), str(dump_file), range_spec],
            stdout=out_buf,
            stderr=err_buf,
        )
        if run_code != RUN_EXIT_SUCCESS:
            raise AssertionError(
                f"Ошибка интерпретатора: {err_buf.getvalue()}"
            )
        payload = json.loads(dump_file.read_text(encoding="utf-8"))
    return payload["memory"]
