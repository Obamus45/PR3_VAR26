"""Тесты синтаксического разбора, промежуточного ИП и CLI ассемблера УВМ."""

import io
import tempfile
import unittest
from pathlib import Path

from src.cli import EXIT_FAILURE, EXIT_SUCCESS, run_cli
from src.models import AssemblerError
from src.parser import assemble_to_ir, format_ir_lines

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPEC_PROGRAM_PATH = PROJECT_ROOT / "examples" / "spec_test.asm"
FIRST_INDEX = 0
SINGLE_INSTRUCTION_COUNT = 1
SPEC_INSTRUCTION_COUNT = 4
EXPECTED_SPEC_IR_LINES = (
    "A=6, B=51, C=14\n"
    "A=49, B=416, C=33\n"
    "A=22, B=9, C=14, D=118\n"
    "A=50, B=61, C=0"
)
EXPECTED_CLI_TEST_OUTPUT = (
    "Ассемблировано команд: 4\n"
    "0xC6, 0xEC, 0x00\n"
    "0x31, 0x68, 0x00, 0x00, 0x84\n"
    "0x56, 0xE2, 0xD8, 0x01\n"
    "0x72, 0x0F, 0x00"
)
EXPECTED_SPEC_BINARY = bytes(
    [
        0xC6, 0xEC, 0x00,
        0x31, 0x68, 0x00, 0x00, 0x84,
        0x56, 0xE2, 0xD8, 0x01,
        0x72, 0x0F, 0x00,
    ]
)


class TestSpecificationCommands(unittest.TestCase):
    """Проверка трансляции в ИП всех четырех команд спецификации УВМ №26."""

    def test_load_constant_spec(self) -> None:
        """Проверяет команду загрузки константы (A=6, B=51, C=14)."""
        result = assemble_to_ir("ldc r51, 14")
        self.assertEqual(len(result), SINGLE_INSTRUCTION_COUNT)
        instruction = result[FIRST_INDEX]
        self.assertEqual(instruction.to_dict(), {"A": 6, "B": 51, "C": 14})
        self.assertEqual(instruction.format_fields(), "A=6, B=51, C=14")

    def test_read_memory_spec(self) -> None:
        """Проверяет команду чтения из памяти (A=49, B=416, C=33)."""
        result = assemble_to_ir("ldm r33, 416")
        self.assertEqual(len(result), SINGLE_INSTRUCTION_COUNT)
        instruction = result[FIRST_INDEX]
        self.assertEqual(instruction.to_dict(), {"A": 49, "B": 416, "C": 33})
        self.assertEqual(instruction.format_fields(), "A=49, B=416, C=33")

    def test_write_memory_spec(self) -> None:
        """Проверяет команду записи в память (A=22, B=9, C=14, D=118)."""
        result = assemble_to_ir("stm r9, 118, r14")
        self.assertEqual(len(result), SINGLE_INSTRUCTION_COUNT)
        instruction = result[FIRST_INDEX]
        expected = {"A": 22, "B": 9, "C": 14, "D": 118}
        self.assertEqual(instruction.to_dict(), expected)
        self.assertEqual(
            instruction.format_fields(),
            "A=22, B=9, C=14, D=118",
        )

    def test_rotate_right_spec(self) -> None:
        """Проверяет циклический сдвиг вправо (A=50, B=61, C=0)."""
        result = assemble_to_ir("ror r61, r0")
        self.assertEqual(len(result), SINGLE_INSTRUCTION_COUNT)
        instruction = result[FIRST_INDEX]
        self.assertEqual(instruction.to_dict(), {"A": 50, "B": 61, "C": 0})
        self.assertEqual(instruction.format_fields(), "A=50, B=61, C=0")

    def test_full_spec_program_file(self) -> None:
        """Проверяет контрольный файл со всеми тестами из спецификации."""
        source_text = SPEC_PROGRAM_PATH.read_text(encoding="utf-8")
        instructions = assemble_to_ir(source_text)
        self.assertEqual(len(instructions), SPEC_INSTRUCTION_COUNT)
        self.assertEqual(
            format_ir_lines(instructions),
            EXPECTED_SPEC_IR_LINES,
        )


class TestSyntaxAndValidation(unittest.TestCase):
    """Проверка лексических возможностей и валидации ошибок разбора."""

    def test_comments_case_and_hex_literals(self) -> None:
        """Проверяет комментарии, регистронезависимость и hex/bin литералы."""
        program = (
            "; начальный комментарий\n\n"
            "  LDC R51, 0x0E ; загрузка 14\n"
            "  LDM r33, 0x1A0\n"
            "  STM R9, 0b1110110, r14\n"
        )
        instructions = assemble_to_ir(program)
        expected = (
            "A=6, B=51, C=14\n"
            "A=49, B=416, C=33\n"
            "A=22, B=9, C=14, D=118"
        )
        self.assertEqual(format_ir_lines(instructions), expected)

    def test_boundary_values_accepted(self) -> None:
        """Проверяет граничные допустимые значения полей команд УВМ."""
        program = (
            "ldc r0, 0\n"
            "ldc r63, 511\n"
            "ldm r63, 268435455\n"
            "stm r63, 127, r0\n"
        )
        instructions = assemble_to_ir(program)
        self.assertEqual(len(instructions), SPEC_INSTRUCTION_COUNT)

    def test_invalid_inputs_raise_assembler_error(self) -> None:
        """Проверяет генерацию AssemblerError на некорректных инструкциях."""
        invalid_cases = (
            "add r1, r2",
            "ldc r1",
            "ldc r1, 10, 20",
            "ldc r1, ",
            "ldc 51, 14",
            "ldc r64, 14",
            "ldc r51, 512",
            "ldc r51, -1",
            "ldm r33, 268435456",
            "stm r9, 128, r14",
            "ldc r51, not_a_number",
        )
        for bad_line in invalid_cases:
            with self.subTest(line=bad_line):
                with self.assertRaises(AssemblerError):
                    assemble_to_ir(bad_line)


class TestAssemblerCli(unittest.TestCase):
    """Интеграционная проверка CLI-приложения ассемблера УВМ (Этап 2)."""

    def test_cli_test_mode_writes_bin_and_prints_bytes(self) -> None:
        """Проверяет запись бинарного файла и байтовый вывод с --test."""
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_file = Path(tmp_dir) / "nested" / "result.bin"
            code = run_cli(
                [str(SPEC_PROGRAM_PATH), str(out_file), "--test"],
                stdout=stdout_buf,
                stderr=stderr_buf,
            )
            written_bytes = out_file.read_bytes()
        self.assertEqual(code, EXIT_SUCCESS)
        self.assertEqual(written_bytes, EXPECTED_SPEC_BINARY)
        self.assertEqual(
            stdout_buf.getvalue().strip(),
            EXPECTED_CLI_TEST_OUTPUT,
        )
        self.assertEqual(stderr_buf.getvalue(), "")

    def test_cli_standard_mode_writes_bin_and_count(self) -> None:
        """Проверяет запись бинарного файла и вывод числа команд без --test."""
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_file = Path(tmp_dir) / "result.bin"
            code = run_cli(
                [str(SPEC_PROGRAM_PATH), str(out_file)],
                stdout=stdout_buf,
                stderr=stderr_buf,
            )
            written_bytes = out_file.read_bytes()
        self.assertEqual(code, EXIT_SUCCESS)
        self.assertEqual(written_bytes, EXPECTED_SPEC_BINARY)
        self.assertEqual(
            stdout_buf.getvalue().strip(),
            "Ассемблировано команд: 4",
        )

    def test_cli_missing_file_returns_failure(self) -> None:
        """Проверяет код возврата при отсутствии входного файла."""
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing = str(Path(tmp_dir) / "missing.asm")
            out_bin = str(Path(tmp_dir) / "result.bin")
            code = run_cli(
                [missing, out_bin, "--test"],
                stdout=stdout_buf,
                stderr=stderr_buf,
            )
        self.assertEqual(code, EXIT_FAILURE)
        self.assertIn("Ошибка:", stderr_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
