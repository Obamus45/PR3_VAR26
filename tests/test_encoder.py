"""Модульные тесты генератора машинного кода УВМ (Этап 2, вариант №26)."""

import unittest
from pathlib import Path

from src.encoder import (
    encode_instruction,
    encode_program,
    format_bytes_hex,
    format_program_bytes,
)
from src.models import AssemblerError, InstructionIR
from src.parser import assemble_to_ir

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPEC_PROGRAM_PATH = PROJECT_ROOT / "examples" / "spec_test.asm"
FIRST_INDEX = 0
SPEC_TOTAL_BYTES = 15


class TestMachineCodeEncoder(unittest.TestCase):
    """Проверка кодирования всех команд спецификации УВМ в машинный код."""

    def test_encode_ldc_spec_bytes(self) -> None:
        """Проверяет кодирование ldc (A=6, B=51, C=14) -> 0xC6, 0xEC, 0x00."""
        instruction = assemble_to_ir("ldc r51, 14")[FIRST_INDEX]
        raw_bytes = encode_instruction(instruction)
        self.assertEqual(raw_bytes, bytes([0xC6, 0xEC, 0x00]))
        self.assertEqual(format_bytes_hex(raw_bytes), "0xC6, 0xEC, 0x00")

    def test_encode_ldm_spec_bytes(self) -> None:
        """Проверяет кодирование ldm (A=49, B=416, C=33) -> 5 байт."""
        instruction = assemble_to_ir("ldm r33, 416")[FIRST_INDEX]
        raw_bytes = encode_instruction(instruction)
        expected = bytes([0x31, 0x68, 0x00, 0x00, 0x84])
        self.assertEqual(raw_bytes, expected)
        self.assertEqual(
            format_bytes_hex(raw_bytes),
            "0x31, 0x68, 0x00, 0x00, 0x84",
        )

    def test_encode_stm_spec_bytes(self) -> None:
        """Проверяет кодирование stm (A=22, B=9, C=14, D=118) -> 4 байта."""
        instruction = assemble_to_ir("stm r9, 118, r14")[FIRST_INDEX]
        raw_bytes = encode_instruction(instruction)
        expected = bytes([0x56, 0xE2, 0xD8, 0x01])
        self.assertEqual(raw_bytes, expected)
        self.assertEqual(
            format_bytes_hex(raw_bytes),
            "0x56, 0xE2, 0xD8, 0x01",
        )

    def test_encode_ror_spec_bytes(self) -> None:
        """Проверяет кодирование ror (A=50, B=61, C=0) -> 0x72, 0x0F, 0x00."""
        instruction = assemble_to_ir("ror r61, r0")[FIRST_INDEX]
        raw_bytes = encode_instruction(instruction)
        self.assertEqual(raw_bytes, bytes([0x72, 0x0F, 0x00]))
        self.assertEqual(format_bytes_hex(raw_bytes), "0x72, 0x0F, 0x00")

    def test_encode_full_spec_program(self) -> None:
        """Проверяет кодирование полного файла тестов из спецификации УВМ."""
        source_text = SPEC_PROGRAM_PATH.read_text(encoding="utf-8")
        instructions = assemble_to_ir(source_text)
        binary_data = encode_program(instructions)
        expected_hex = (
            "0xC6, 0xEC, 0x00\n"
            "0x31, 0x68, 0x00, 0x00, 0x84\n"
            "0x56, 0xE2, 0xD8, 0x01\n"
            "0x72, 0x0F, 0x00"
        )
        self.assertEqual(len(binary_data), SPEC_TOTAL_BYTES)
        self.assertEqual(format_program_bytes(instructions), expected_hex)

    def test_unknown_mnemonic_in_ir_raises_error(self) -> None:
        """Проверяет ошибку при передаче некорректной мнемоники в кодер."""
        invalid_ir = InstructionIR(
            mnemonic="nop",
            opcode=0,
            fields=(("A", 0),),
            line_number=1,
        )
        with self.assertRaises(AssemblerError):
            encode_instruction(invalid_ir)


if __name__ == "__main__":
    unittest.main()
