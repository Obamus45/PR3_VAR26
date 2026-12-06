"""Модели данных промежуточного представления и спецификаций команд УВМ."""

from dataclasses import dataclass
from enum import Enum

BIT_SHIFT_BASE = 1
BIT_MASK_OFFSET = 1


class AssemblerError(ValueError):
    """Исключение синтаксического или семантического разбора ассемблера."""

    def __init__(self, line_number: int, reason: str) -> None:
        """Инициализирует ошибку с номером строки и текстом причины."""
        self.line_number = line_number
        self.reason = reason
        super().__init__(f"Строка {line_number}: {reason}")


class OperandKind(Enum):
    """Допустимые категории операндов в языке ассемблера УВМ."""

    REGISTER = "register"
    IMMEDIATE = "immediate"


@dataclass(frozen=True)
class OperandRule:
    """Правило разбора и валидации одного операнда инструкции."""

    field_name: str
    kind: OperandKind
    bit_width: int
    label: str

    @property
    def max_value(self) -> int:
        """Возвращает максимальное допустимое беззнаковое значение поля."""
        return (BIT_SHIFT_BASE << self.bit_width) - BIT_MASK_OFFSET


@dataclass(frozen=True)
class BitFieldLayout:
    """Описание битового смещения и ширины одного поля машинной команды."""

    field_name: str
    bit_offset: int
    bit_width: int

    @property
    def bit_mask(self) -> int:
        """Возвращает битовую маску для ширины данного поля."""
        return (BIT_SHIFT_BASE << self.bit_width) - BIT_MASK_OFFSET


@dataclass(frozen=True)
class InstructionSpec:
    """Описание формата, операндов и битовой упаковки команды УВМ."""

    mnemonic: str
    opcode: int
    size_bytes: int
    operands: tuple[OperandRule, ...]
    field_order: tuple[str, ...]
    bit_layout: tuple[BitFieldLayout, ...]

    @property
    def operand_count(self) -> int:
        """Возвращает ожидаемое количество операндов мнемоники."""
        return len(self.operands)


@dataclass(frozen=True)
class InstructionIR:
    """Внутреннее промежуточное представление одной команды УВМ."""

    mnemonic: str
    opcode: int
    fields: tuple[tuple[str, int], ...]
    line_number: int

    def to_dict(self) -> dict[str, int]:
        """Преобразует поля инструкции в словарь имя_поля -> значение."""
        return dict(self.fields)

    def format_fields(self) -> str:
        """Форматирует поля команды в строковый вид из спецификации УВМ."""
        parts = [f"{name}={value}" for name, value in self.fields]
        return ", ".join(parts)
