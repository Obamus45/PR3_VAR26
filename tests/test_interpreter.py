"""Тесты декодера, раздельной памяти и интерпретатора УВМ (Этапы 3–4)."""

import io
import tempfile
import unittest
from pathlib import Path

from src.decoder import DecodeError, decode_instruction_at, decode_program
from src.encoder import encode_program
from src.interpreter import (
    InterpreterError,
    MemoryRange,
    UvmInterpreter,
    UvmMemory,
    parse_memory_range,
)
from src.interpreter_cli import EXIT_FAILURE, run_interpreter_cli
from src.models import InstructionIR
from src.parser import assemble_to_ir, format_ir_lines
from tests.helpers import assemble_and_execute

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPEC_PROGRAM_PATH = PROJECT_ROOT / "examples" / "spec_test.asm"
ARRAY_COPY_PATH = PROJECT_ROOT / "examples" / "array_copy.asm"
EXPECTED_SPEC_IR = (
    "A=6, B=51, C=14\n"
    "A=49, B=416, C=33\n"
    "A=22, B=9, C=14, D=118\n"
    "A=50, B=61, C=0"
)
ARRAY_VALUES = (15, 42, 108, 255, 511)
SRC_BASE_ADDR = 100
DST_BASE_ADDR = 110
ZERO_GAP_START = 105
ZERO_GAP_END = 110
ZERO_VALUE = 0


class TestBinaryDecoder(unittest.TestCase):
    """Проверка декодирования машинного кода УВМ обратно в структуры ИП."""

    def test_roundtrip_decode_spec_program(self) -> None:
        """Проверяет декодирование всех байтовых тестов спецификации УВМ."""
        source_text = SPEC_PROGRAM_PATH.read_text(encoding="utf-8")
        encoded = encode_program(assemble_to_ir(source_text))
        decoded = decode_program(encoded)
        self.assertEqual(format_ir_lines(decoded), EXPECTED_SPEC_IR)

    def test_decode_errors_on_corrupted_bytes(self) -> None:
        """Проверяет ошибки декодера при неверном опкоде и обрыве команды."""
        with self.assertRaises(DecodeError):
            decode_instruction_at(bytes([0x01, 0x00, 0x00]), ZERO_VALUE)
        with self.assertRaises(DecodeError):
            decode_instruction_at(bytes([0xC6, 0xEC]), ZERO_VALUE)


class TestMemoryAndExecution(unittest.TestCase):
    """Проверка гарвардской модели памяти и базовых команд УВМ."""

    def test_harvard_memory_separation(self) -> None:
        """Проверяет независимость памяти команд и памяти данных."""
        asm_src = "ldc r1, 0\nldc r2, 77\nstm r1, 0, r2"
        code = encode_program(assemble_to_ir(asm_src))
        memory = UvmMemory(code, data_size=64)
        UvmInterpreter(memory).run()
        self.assertEqual(memory.read_data(ZERO_VALUE), 77)
        self.assertEqual(memory.code_bytes, code)

    def test_unknown_opcode_in_ir_raises_error(self) -> None:
        """Проверяет ошибку исполнения при неизвестном коде операции ИП."""
        bad_ir = InstructionIR(
            mnemonic="unknown",
            opcode=99,
            fields=(("A", 99),),
            line_number=0,
        )
        interpreter = UvmInterpreter(UvmMemory(b"", data_size=16))
        with self.assertRaises(InterpreterError):
            interpreter.execute_instruction(bad_ir)

    def test_memory_and_range_validation_errors(self) -> None:
        """Проверяет ошибки границ памяти и некорректных диапазонов."""
        memory = UvmMemory(b"", data_size=16)
        with self.assertRaises(InterpreterError):
            memory.read_data(16)
        with self.assertRaises(InterpreterError):
            memory.read_register(64)
        for bad_range in ("10", "20:10", "-1:5", "a:b"):
            with self.subTest(raw=bad_range):
                with self.assertRaises(InterpreterError):
                    parse_memory_range(bad_range)

    def test_parse_memory_range_formats(self) -> None:
        """Проверяет разбор диапазонов через двоеточие и дефис."""
        self.assertEqual(parse_memory_range("100:114"), MemoryRange(100, 114))
        self.assertEqual(parse_memory_range("0x10-0x20"), MemoryRange(16, 32))


class TestArrayCopyIntegration(unittest.TestCase):
    """Сквозная проверка ассемблирования, интерпретации и JSON-дампа."""

    def test_array_copy_program_and_json_dump(self) -> None:
        """Проверяет копирование массива из 100..104 в 110..114 и дамп JSON."""
        cells = assemble_and_execute(ARRAY_COPY_PATH, "100:114")
        for idx, expected_val in enumerate(ARRAY_VALUES):
            self.assertEqual(cells[str(SRC_BASE_ADDR + idx)], expected_val)
            self.assertEqual(cells[str(DST_BASE_ADDR + idx)], expected_val)
        for gap_addr in range(ZERO_GAP_START, ZERO_GAP_END):
            self.assertEqual(cells[str(gap_addr)], ZERO_VALUE)

    def test_interpreter_cli_missing_binary_fails(self) -> None:
        """Проверяет код ошибки CLI интерпретатора при отсутствии файла."""
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing = str(Path(tmp_dir) / "missing.bin")
            dump = str(Path(tmp_dir) / "dump.json")
            code = run_interpreter_cli(
                [missing, dump, "0:10"],
                stdout=out_buf,
                stderr=err_buf,
            )
        self.assertEqual(code, EXIT_FAILURE)
        self.assertIn("Ошибка:", err_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
