"""Декодер машинного кода УВМ во внутреннее промежуточное представление."""

from src.models import InstructionIR, InstructionSpec
from src.spec import OPCODE_BIT_MASK, SPECS_BY_OPCODE

BYTE_ORDER_LITTLE = "little"
INITIAL_OFFSET = 0


class DecodeError(ValueError):
    """Ошибка декодирования бинарной инструкции УВМ."""

    def __init__(self, byte_offset: int, reason: str) -> None:
        """Инициализирует ошибку декодирования со смещением в байтах."""
        self.byte_offset = byte_offset
        self.reason = reason
        super().__init__(f"Смещение {byte_offset}: {reason}")


def unpack_fields(
    spec: InstructionSpec,
    packed_word: int,
) -> tuple[tuple[str, int], ...]:
    """Извлекает значения полей (A, B, C[, D]) из упакованного слова."""
    extracted = {
        layout.field_name: (packed_word >> layout.bit_offset) & layout.bit_mask
        for layout in spec.bit_layout
    }
    return tuple((name, extracted[name]) for name in spec.field_order)


def decode_instruction_at(
    code_memory: bytes,
    offset: int,
) -> tuple[InstructionIR, int]:
    """Читает и декодирует одну команду из памяти команд по смещению."""
    if offset < INITIAL_OFFSET or offset >= len(code_memory):
        raise DecodeError(offset, "выход за пределы памяти команд")
    opcode = code_memory[offset] & OPCODE_BIT_MASK
    spec = SPECS_BY_OPCODE.get(opcode)
    if spec is None:
        raise DecodeError(offset, f"неизвестный код операции A={opcode}")
    next_offset = offset + spec.size_bytes
    if next_offset > len(code_memory):
        raise DecodeError(
            offset,
            f"неожиданный конец файла при чтении команды '{spec.mnemonic}'",
        )
    chunk = code_memory[offset:next_offset]
    packed_word = int.from_bytes(chunk, byteorder=BYTE_ORDER_LITTLE)
    fields = unpack_fields(spec, packed_word)
    instruction = InstructionIR(
        mnemonic=spec.mnemonic,
        opcode=opcode,
        fields=fields,
        line_number=offset,
    )
    return instruction, next_offset


def decode_program(code_memory: bytes) -> list[InstructionIR]:
    """Декодирует всю память команд в список инструкций ИП."""
    instructions: list[InstructionIR] = []
    offset = INITIAL_OFFSET
    while offset < len(code_memory):
        instruction, offset = decode_instruction_at(code_memory, offset)
        instructions.append(instruction)
    return instructions
