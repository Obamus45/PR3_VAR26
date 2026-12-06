"""Арифметико-логическое устройство (АЛУ) учебной виртуальной машины."""

from src.models import BIT_MASK_OFFSET, BIT_SHIFT_BASE

WORD_BITS = 32
WORD_MASK = (BIT_SHIFT_BASE << WORD_BITS) - BIT_MASK_OFFSET
ZERO_SHIFT = 0


def rotate_right_32(value: int, shift: int) -> int:
    """Выполняет 32-битный побитовый циклический сдвиг значения вправо."""
    word = value & WORD_MASK
    effective_shift = shift % WORD_BITS
    if effective_shift == ZERO_SHIFT:
        return word
    right_part = word >> effective_shift
    left_part = word << (WORD_BITS - effective_shift)
    return (right_part | left_part) & WORD_MASK
