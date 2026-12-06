"""Спецификация системы команд учебной виртуальной машины (вариант №26)."""

from src.models import (
    BIT_MASK_OFFSET,
    BIT_SHIFT_BASE,
    BitFieldLayout,
    InstructionSpec,
    OperandKind,
    OperandRule,
)

OPCODE_LDC = 6
OPCODE_LDM = 49
OPCODE_STM = 22
OPCODE_ROR = 50

OPCODE_BITS = 6
OPCODE_BIT_MASK = (BIT_SHIFT_BASE << OPCODE_BITS) - BIT_MASK_OFFSET
REG_ADDRESS_BITS = 6
CONST_BITS = 9
MEM_ADDRESS_BITS = 28
OFFSET_BITS = 7

OFFSET_FIELD_A = 0
OFFSET_FIELD_B = 6
OFFSET_LDC_C = 12
OFFSET_LDM_C = 34
OFFSET_STM_C = 12
OFFSET_STM_D = 18
OFFSET_ROR_C = 12

SIZE_LDC_BYTES = 3
SIZE_LDM_BYTES = 5
SIZE_STM_BYTES = 4
SIZE_ROR_BYTES = 3

FIELDS_ABC = ("A", "B", "C")
FIELDS_ABCD = ("A", "B", "C", "D")

INSTRUCTION_SPECS: dict[str, InstructionSpec] = {
    "ldc": InstructionSpec(
        mnemonic="ldc",
        opcode=OPCODE_LDC,
        size_bytes=SIZE_LDC_BYTES,
        operands=(
            OperandRule(
                field_name="B",
                kind=OperandKind.REGISTER,
                bit_width=REG_ADDRESS_BITS,
                label="регистра-назначения B",
            ),
            OperandRule(
                field_name="C",
                kind=OperandKind.IMMEDIATE,
                bit_width=CONST_BITS,
                label="константы C",
            ),
        ),
        field_order=FIELDS_ABC,
        bit_layout=(
            BitFieldLayout("A", OFFSET_FIELD_A, OPCODE_BITS),
            BitFieldLayout("B", OFFSET_FIELD_B, REG_ADDRESS_BITS),
            BitFieldLayout("C", OFFSET_LDC_C, CONST_BITS),
        ),
    ),
    "ldm": InstructionSpec(
        mnemonic="ldm",
        opcode=OPCODE_LDM,
        size_bytes=SIZE_LDM_BYTES,
        operands=(
            OperandRule(
                field_name="C",
                kind=OperandKind.REGISTER,
                bit_width=REG_ADDRESS_BITS,
                label="регистра-назначения C",
            ),
            OperandRule(
                field_name="B",
                kind=OperandKind.IMMEDIATE,
                bit_width=MEM_ADDRESS_BITS,
                label="адреса памяти B",
            ),
        ),
        field_order=FIELDS_ABC,
        bit_layout=(
            BitFieldLayout("A", OFFSET_FIELD_A, OPCODE_BITS),
            BitFieldLayout("B", OFFSET_FIELD_B, MEM_ADDRESS_BITS),
            BitFieldLayout("C", OFFSET_LDM_C, REG_ADDRESS_BITS),
        ),
    ),
    "stm": InstructionSpec(
        mnemonic="stm",
        opcode=OPCODE_STM,
        size_bytes=SIZE_STM_BYTES,
        operands=(
            OperandRule(
                field_name="B",
                kind=OperandKind.REGISTER,
                bit_width=REG_ADDRESS_BITS,
                label="базового регистра B",
            ),
            OperandRule(
                field_name="D",
                kind=OperandKind.IMMEDIATE,
                bit_width=OFFSET_BITS,
                label="смещения D",
            ),
            OperandRule(
                field_name="C",
                kind=OperandKind.REGISTER,
                bit_width=REG_ADDRESS_BITS,
                label="регистра-источника C",
            ),
        ),
        field_order=FIELDS_ABCD,
        bit_layout=(
            BitFieldLayout("A", OFFSET_FIELD_A, OPCODE_BITS),
            BitFieldLayout("B", OFFSET_FIELD_B, REG_ADDRESS_BITS),
            BitFieldLayout("C", OFFSET_STM_C, REG_ADDRESS_BITS),
            BitFieldLayout("D", OFFSET_STM_D, OFFSET_BITS),
        ),
    ),
    "ror": InstructionSpec(
        mnemonic="ror",
        opcode=OPCODE_ROR,
        size_bytes=SIZE_ROR_BYTES,
        operands=(
            OperandRule(
                field_name="B",
                kind=OperandKind.REGISTER,
                bit_width=REG_ADDRESS_BITS,
                label="первого операнда B",
            ),
            OperandRule(
                field_name="C",
                kind=OperandKind.REGISTER,
                bit_width=REG_ADDRESS_BITS,
                label="второго операнда C",
            ),
        ),
        field_order=FIELDS_ABC,
        bit_layout=(
            BitFieldLayout("A", OFFSET_FIELD_A, OPCODE_BITS),
            BitFieldLayout("B", OFFSET_FIELD_B, REG_ADDRESS_BITS),
            BitFieldLayout("C", OFFSET_ROR_C, REG_ADDRESS_BITS),
        ),
    ),
}

SPECS_BY_OPCODE: dict[int, InstructionSpec] = {
    spec.opcode: spec for spec in INSTRUCTION_SPECS.values()
}
