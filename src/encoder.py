"""Генератор двоичного машинного кода из промежуточного представления УВМ."""

from collections.abc import Sequence

from src.models import AssemblerError, InstructionIR, InstructionSpec
from src.spec import INSTRUCTION_SPECS

INITIAL_PACKED_VALUE = 0
BYTE_ORDER_LITTLE = "little"
HEX_BYTE_SEPARATOR = ", "


def pack_instruction_bits(
    spec: InstructionSpec,
    field_map: dict[str, int],
) -> int:
    """Упаковывает поля одной команды в целое число по битовой разметке."""
    packed = INITIAL_PACKED_VALUE
    for layout in spec.bit_layout:
        raw_value = field_map[layout.field_name]
        masked_value = raw_value & layout.bit_mask
        packed |= masked_value << layout.bit_offset
    return packed


def encode_instruction(instruction: InstructionIR) -> bytes:
    """Преобразует одну команду ИП в последовательность байт УВМ."""
    spec = INSTRUCTION_SPECS.get(instruction.mnemonic)
    if spec is None:
        raise AssemblerError(
            instruction.line_number,
            f"неизвестная мнемоника для кодирования '{instruction.mnemonic}'",
        )
    packed_word = pack_instruction_bits(spec, instruction.to_dict())
    return packed_word.to_bytes(spec.size_bytes, byteorder=BYTE_ORDER_LITTLE)


def encode_program(instructions: Sequence[InstructionIR]) -> bytes:
    """Преобразует список команд ИП в единый двоичный машинный код."""
    return b"".join(encode_instruction(item) for item in instructions)


def format_bytes_hex(raw_bytes: bytes) -> str:
    """Форматирует байты в шестнадцатеричный вид из спецификации УВМ."""
    return HEX_BYTE_SEPARATOR.join(
        f"0x{byte_val:02X}" for byte_val in raw_bytes
    )


def format_program_bytes(instructions: Sequence[InstructionIR]) -> str:
    """Форматирует машинный код всех команд построчно в байтовом виде."""
    return "\n".join(
        format_bytes_hex(encode_instruction(item)) for item in instructions
    )
