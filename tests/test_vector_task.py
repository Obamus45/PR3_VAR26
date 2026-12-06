"""Тесты тестовой задачи Этапа 5: поэлементный ROR двух векторов длины 6."""

import unittest
from dataclasses import dataclass
from pathlib import Path

from src.alu import rotate_right_32
from tests.helpers import assemble_and_execute

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = PROJECT_ROOT / "examples"
VEC_A_BASE = 300
VEC_B_BASE = 310
VEC_C_BASE = 320
VECTOR_LENGTH = 6
DUMP_RANGE = "300:325"


@dataclass(frozen=True)
class VectorCaseSpec:
    """Ожидаемые входные и выходные векторы для одного примера Этапа 5."""

    filename: str
    vec_a: tuple[int, ...]
    vec_b: tuple[int, ...]
    expected_c: tuple[int, ...]


VECTOR_CASES: tuple[VectorCaseSpec, ...] = (
    VectorCaseSpec(
        filename="vector_ror_case1.asm",
        vec_a=(64, 128, 256, 511, 320, 48),
        vec_b=(2, 3, 4, 0, 6, 4),
        expected_c=(16, 16, 16, 511, 5, 3),
    ),
    VectorCaseSpec(
        filename="vector_ror_case2.asm",
        vec_a=(1, 3, 7, 15, 255, 5),
        vec_b=(1, 2, 3, 4, 8, 1),
        expected_c=(
            2147483648,
            3221225472,
            3758096384,
            4026531840,
            4278190080,
            2147483650,
        ),
    ),
    VectorCaseSpec(
        filename="vector_ror_case3.asm",
        vec_a=(0, 511, 42, 170, 85, 300),
        vec_b=(19, 4, 32, 1, 33, 2),
        expected_c=(0, 4026531871, 42, 85, 2147483690, 75),
    ),
)


class TestStage5VectorTask(unittest.TestCase):
    """Сквозная проверка трех программ Этапа 5 над различными данными."""

    def verify_vector_case(self, case: VectorCaseSpec) -> None:
        """Проверяет исходные векторы A, B и новый результирующий вектор C."""
        cells = assemble_and_execute(EXAMPLES_DIR / case.filename, DUMP_RANGE)
        self.assertEqual(len(case.expected_c), VECTOR_LENGTH)
        for idx in range(VECTOR_LENGTH):
            val_a = cells[str(VEC_A_BASE + idx)]
            val_b = cells[str(VEC_B_BASE + idx)]
            val_c = cells[str(VEC_C_BASE + idx)]
            self.assertEqual(val_a, case.vec_a[idx])
            self.assertEqual(val_b, case.vec_b[idx])
            self.assertEqual(val_c, case.expected_c[idx])
            self.assertEqual(val_c, rotate_right_32(val_a, val_b))

    def test_vector_ror_case_1_exact_shifts(self) -> None:
        """Проверяет пример 1: сдвиги степеней двойки и чисел без переноса."""
        self.verify_vector_case(VECTOR_CASES[0])

    def test_vector_ror_case_2_high_bit_wraps(self) -> None:
        """Проверяет пример 2: циклический перенос младших бит в старшие."""
        self.verify_vector_case(VECTOR_CASES[1])

    def test_vector_ror_case_3_mixed_and_modulo_shifts(self) -> None:
        """Проверяет пример 3: нулевые элементы и сдвиги >= 32 разрядов."""
        self.verify_vector_case(VECTOR_CASES[2])


if __name__ == "__main__":
    unittest.main()
