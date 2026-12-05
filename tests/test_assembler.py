"""Тесты транслятора языка ассемблера УВМ в промежуточное представление."""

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
EXPECTED_SPEC_LINES = (
    "A=6, B=51, C=14\n"
    "A=49, B=416, C=33\n"
    "A=22, B=9, C=14, D=118\n"
    "A=50, B=61, C=0"
)


class TestSpecificationCommands(unittest.TestCase):
    """Проверка трансляции всех четырех команд спецификации УВМ №26."""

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
        self.assertEqual(format_ir_lines(instructions), EXPECTED_SPEC_LINES)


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
    """Интеграционная проверка CLI-приложения ассемблера УВМ."""

    def test_cli_test_mode_outputs_spec_fields(self) -> None:
        """Проверяет вывод CLI в режиме тестирования (--test)."""
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_bin = str(Path(tmp_dir) / "result.bin")
            code = run_cli(
                [str(SPEC_PROGRAM_PATH), out_bin, "--test"],
                stdout=stdout_buf,
                stderr=stderr_buf,
            )
        self.assertEqual(code, EXIT_SUCCESS)
        self.assertEqual(stdout_buf.getvalue().strip(), EXPECTED_SPEC_LINES)
        self.assertEqual(stderr_buf.getvalue(), "")

    def test_cli_standard_mode_reports_count(self) -> None:
        """Проверяет работу CLI без флага --test."""
        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            out_bin = str(Path(tmp_dir) / "result.bin")
            code = run_cli(
                [str(SPEC_PROGRAM_PATH), out_bin],
                stdout=stdout_buf,
                stderr=stderr_buf,
            )
        self.assertEqual(code, EXIT_SUCCESS)
        self.assertIn("4", stdout_buf.getvalue())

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
