"""Тесты АЛУ и команды циклического сдвига вправо ror (Этап 4)."""

import unittest
from pathlib import Path

from src.alu import rotate_right_32
from src.encoder import encode_program
from src.interpreter import UvmInterpreter, UvmMemory
from src.parser import assemble_to_ir
from tests.helpers import assemble_and_execute

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ALU_PROGRAM_PATH = PROJECT_ROOT / "examples" / "alu_ror.asm"
SPEC_PROGRAM_PATH = PROJECT_ROOT / "examples" / "spec_test.asm"
ALU_BASE_ADDR = 200
SPEC_EXECUTED_COUNT = 4
EXPECTED_ALU_RESULTS = (
    16,
    2147483648,
    3221225475,
    1,
    373,
    42,
)


class TestAluRotateRight(unittest.TestCase):
    """Модульная и сквозная проверка 32-битной операции ROR в УВМ."""

    def test_rotate_right_32_edge_cases(self) -> None:
        """Проверяет функцию rotate_right_32 на типовых и краевых сдвигах."""
        self.assertEqual(rotate_right_32(0, 5), 0)
        self.assertEqual(rotate_right_32(0xFFFFFFFF, 13), 0xFFFFFFFF)
        self.assertEqual(rotate_right_32(1, 1), 0x80000000)
        self.assertEqual(rotate_right_32(0x80000000, 31), 1)
        self.assertEqual(rotate_right_32(15, 2), 0xC0000003)
        self.assertEqual(rotate_right_32(256, 36), 16)

    def test_spec_program_executes_all_four_commands(self) -> None:
        """Проверяет исполнение контрольной программы со всеми 4 командами."""
        source_text = SPEC_PROGRAM_PATH.read_text(encoding="utf-8")
        code = encode_program(assemble_to_ir(source_text))
        memory = UvmMemory(code)
        executed = UvmInterpreter(memory).run()
        self.assertEqual(executed, SPEC_EXECUTED_COUNT)
        self.assertEqual(memory.read_register(51), 14)

    def test_alu_ror_program_saves_results_to_memory(self) -> None:
        """Проверяет программу alu_ror.asm и сохранение результатов в дамп."""
        cells = assemble_and_execute(ALU_PROGRAM_PATH, "200:205")
        for offset, expected in enumerate(EXPECTED_ALU_RESULTS):
            self.assertEqual(cells[str(ALU_BASE_ADDR + offset)], expected)


if __name__ == "__main__":
    unittest.main()
