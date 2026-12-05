"""Синтаксический анализатор языка ассемблера УВМ (Этап 1)."""

from src.models import (
    AssemblerError,
    InstructionIR,
    InstructionSpec,
    OperandKind,
    OperandRule,
)
from src.spec import INSTRUCTION_SPECS

COMMENT_DELIMITER = ";"
OPERAND_SEPARATOR = ","
REGISTER_PREFIX = "r"
REGISTER_PREFIX_LEN = 1
AUTO_RADIX = 0
MIN_UNSIGNED_VALUE = 0
FIRST_LINE_NUMBER = 1
MAX_HEADER_PARTS = 1
HEADER_SPLIT_COUNT = 1


def strip_comment(raw_line: str) -> str:
    """Удаляет строковый комментарий и пробелы по краям строки."""
    comment_head, _, _ = raw_line.partition(COMMENT_DELIMITER)
    return comment_head.strip()


def split_instruction_line(
    clean_line: str,
    line_number: int,
) -> tuple[str, list[str]]:
    """Отделяет мнемонику команды от списка строковых аргументов."""
    parts = clean_line.split(None, HEADER_SPLIT_COUNT)
    mnemonic = parts[MIN_UNSIGNED_VALUE].lower()
    if len(parts) == MAX_HEADER_PARTS:
        return mnemonic, []
    raw_operands = parts[HEADER_SPLIT_COUNT].split(OPERAND_SEPARATOR)
    operands = [item.strip() for item in raw_operands]
    if any(not item for item in operands):
        raise AssemblerError(
            line_number,
            "пустой аргумент или лишняя запятая в списке операндов",
        )
    return mnemonic, operands


def parse_integer_literal(token: str, line_number: int) -> int:
    """Преобразует строковый числовой литерал в целое число."""
    try:
        return int(token, AUTO_RADIX)
    except ValueError as exc:
        raise AssemblerError(
            line_number,
            f"некорректный числовой литерал '{token}'",
        ) from exc


def parse_register_token(token: str, line_number: int) -> int:
    """Извлекает номер регистра из токена вида r0..r63."""
    normalized = token.lower()
    digits = normalized[REGISTER_PREFIX_LEN:]
    if not normalized.startswith(REGISTER_PREFIX) or not digits.isdigit():
        raise AssemblerError(
            line_number,
            f"ожидался регистр вида r<N>, получено '{token}'",
        )
    return int(digits)


def validate_field_range(
    value: int,
    rule: OperandRule,
    line_number: int,
) -> None:
    """Проверяет попадание значения операнда в битовый диапазон УВМ."""
    max_allowed = rule.max_value
    if value < MIN_UNSIGNED_VALUE or value > max_allowed:
        raise AssemblerError(
            line_number,
            f"значение {rule.label} ({value}) вне диапазона "
            f"{MIN_UNSIGNED_VALUE}..{max_allowed}",
        )


def parse_operand(
    token: str,
    rule: OperandRule,
    line_number: int,
) -> int:
    """Разбирает один операнд согласно его типу и битовой ширине."""
    if rule.kind is OperandKind.REGISTER:
        value = parse_register_token(token, line_number)
    else:
        value = parse_integer_literal(token, line_number)
    validate_field_range(value, rule, line_number)
    return value


def build_ordered_fields(
    spec: InstructionSpec,
    parsed_map: dict[str, int],
) -> tuple[tuple[str, int], ...]:
    """Формирует упорядоченный кортеж полей (A, B, C[, D]) инструкции."""
    values_with_opcode = {"A": spec.opcode, **parsed_map}
    return tuple(
        (field_name, values_with_opcode[field_name])
        for field_name in spec.field_order
    )


def parse_instruction(clean_line: str, line_number: int) -> InstructionIR:
    """Разбирает очищенную строку с одной командой во внутреннее ИП."""
    mnemonic, tokens = split_instruction_line(clean_line, line_number)
    spec = INSTRUCTION_SPECS.get(mnemonic)
    if spec is None:
        raise AssemblerError(
            line_number,
            f"неизвестная мнемоника команды '{mnemonic}'",
        )
    if len(tokens) != spec.operand_count:
        raise AssemblerError(
            line_number,
            f"команда '{mnemonic}' ожидает аргументов: "
            f"{spec.operand_count}, получено: {len(tokens)}",
        )
    parsed_map = {
        rule.field_name: parse_operand(token, rule, line_number)
        for token, rule in zip(tokens, spec.operands, strict=True)
    }
    ordered_fields = build_ordered_fields(spec, parsed_map)
    return InstructionIR(
        mnemonic=mnemonic,
        opcode=spec.opcode,
        fields=ordered_fields,
        line_number=line_number,
    )


def assemble_to_ir(source_text: str) -> list[InstructionIR]:
    """Транслирует исходный текст программы УВМ в список команд ИП."""
    instructions: list[InstructionIR] = []
    for line_number, raw_line in enumerate(
        source_text.splitlines(),
        start=FIRST_LINE_NUMBER,
    ):
        clean_line = strip_comment(raw_line)
        if clean_line:
            instructions.append(parse_instruction(clean_line, line_number))
    return instructions


def format_ir_lines(instructions: list[InstructionIR]) -> str:
    """Форматирует список команд ИП в многострочное текстовое представление."""
    return "\n".join(item.format_fields() for item in instructions)
