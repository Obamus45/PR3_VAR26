"""Модель раздельной памяти и интерпретатор команд УВМ (Этапы 3–4)."""

import json
from dataclasses import dataclass

from src.alu import rotate_right_32
from src.decoder import DecodeError, decode_instruction_at
from src.models import BIT_MASK_OFFSET, BIT_SHIFT_BASE, InstructionIR
from src.spec import (
    OPCODE_LDC,
    OPCODE_LDM,
    OPCODE_ROR,
    OPCODE_STM,
    REG_ADDRESS_BITS,
)

REGISTER_COUNT = BIT_SHIFT_BASE << REG_ADDRESS_BITS
DEFAULT_DATA_MEMORY_SIZE = 65536
INITIAL_CELL_VALUE = 0
MIN_ADDRESS = 0
INITIAL_PC = 0
JSON_INDENT = 2
RANGE_SEPARATORS = (":", "-")
EXPECTED_RANGE_PARTS = 2
FIRST_PART_INDEX = 0
SECOND_PART_INDEX = 1
AUTO_RADIX = 0


class InterpreterError(RuntimeError):
    """Ошибка времени выполнения интерпретатора или обращения к памяти УВМ."""


@dataclass(frozen=True)
class MemoryRange:
    """Включительный диапазон адресов памяти данных [start, end]."""

    start: int
    end: int


class UvmMemory:
    """Гарвардская модель памяти УВМ: раздельные память команд и данных."""

    def __init__(
        self,
        code_bytes: bytes,
        data_size: int = DEFAULT_DATA_MEMORY_SIZE,
    ) -> None:
        """Создает раздельную память команд, файл регистров и память данных."""
        if data_size <= MIN_ADDRESS:
            raise InterpreterError("Размер памяти данных должен быть > 0")
        self._code_memory = bytes(code_bytes)
        self._registers = [INITIAL_CELL_VALUE] * REGISTER_COUNT
        self._data_memory = [INITIAL_CELL_VALUE] * data_size

    @property
    def code_size(self) -> int:
        """Возвращает размер памяти команд в байтах."""
        return len(self._code_memory)

    @property
    def code_bytes(self) -> bytes:
        """Возвращает неизменяемое содержимое памяти команд."""
        return self._code_memory

    @property
    def data_size(self) -> int:
        """Возвращает количество ячеек в памяти данных."""
        return len(self._data_memory)

    def read_register(self, reg_addr: int) -> int:
        """Читает значение регистра по его адресу (0..63)."""
        if reg_addr < MIN_ADDRESS or reg_addr >= REGISTER_COUNT:
            raise InterpreterError(
                f"Адрес регистра {reg_addr} вне диапазона "
                f"0..{REGISTER_COUNT - BIT_MASK_OFFSET}"
            )
        return self._registers[reg_addr]

    def write_register(self, reg_addr: int, value: int) -> None:
        """Записывает целочисленное значение в регистр по адресу (0..63)."""
        if reg_addr < MIN_ADDRESS or reg_addr >= REGISTER_COUNT:
            raise InterpreterError(
                f"Адрес регистра {reg_addr} вне диапазона "
                f"0..{REGISTER_COUNT - BIT_MASK_OFFSET}"
            )
        self._registers[reg_addr] = value

    def read_data(self, mem_addr: int) -> int:
        """Читает значение из памяти данных по указанному адресу."""
        if mem_addr < MIN_ADDRESS or mem_addr >= self.data_size:
            raise InterpreterError(
                f"Адрес памяти данных {mem_addr} вне диапазона "
                f"0..{self.data_size - BIT_MASK_OFFSET}"
            )
        return self._data_memory[mem_addr]

    def write_data(self, mem_addr: int, value: int) -> None:
        """Записывает значение в память данных по указанному адресу."""
        if mem_addr < MIN_ADDRESS or mem_addr >= self.data_size:
            raise InterpreterError(
                f"Адрес памяти данных {mem_addr} вне диапазона "
                f"0..{self.data_size - BIT_MASK_OFFSET}"
            )
        self._data_memory[mem_addr] = value

    def dump_range(self, mem_range: MemoryRange) -> dict[str, object]:
        """Формирует словарь дампа памяти данных в заданном диапазоне."""
        if mem_range.start < MIN_ADDRESS or mem_range.end >= self.data_size:
            raise InterpreterError(
                f"Диапазон дампа {mem_range.start}:{mem_range.end} выходит "
                f"за границы памяти 0..{self.data_size - BIT_MASK_OFFSET}"
            )
        cells = {
            str(addr): self._data_memory[addr]
            for addr in range(mem_range.start, mem_range.end + BIT_SHIFT_BASE)
        }
        return {
            "range": {"start": mem_range.start, "end": mem_range.end},
            "memory": cells,
        }


class UvmInterpreter:
    """Интерпретатор машинного кода учебной виртуальной машины (Этапы 3–4)."""

    def __init__(self, memory: UvmMemory) -> None:
        """Связывает интерпретатор с экземпляром раздельной памяти УВМ."""
        self.memory = memory

    def execute_instruction(self, instruction: InstructionIR) -> None:
        """Выполняет одну декодированную инструкцию ИП над памятью и АЛУ."""
        fields = instruction.to_dict()
        opcode = instruction.opcode
        if opcode == OPCODE_LDC:
            self.memory.write_register(fields["B"], fields["C"])
        elif opcode == OPCODE_LDM:
            value = self.memory.read_data(fields["B"])
            self.memory.write_register(fields["C"], value)
        elif opcode == OPCODE_STM:
            base_addr = self.memory.read_register(fields["B"])
            target_addr = base_addr + fields["D"]
            value = self.memory.read_register(fields["C"])
            self.memory.write_data(target_addr, value)
        elif opcode == OPCODE_ROR:
            first_val = self.memory.read_register(fields["B"])
            shift_val = self.memory.read_register(fields["C"])
            rotated = rotate_right_32(first_val, shift_val)
            self.memory.write_register(fields["B"], rotated)
        else:
            raise InterpreterError(
                f"Неподдерживаемый код операции A={opcode} "
                f"('{instruction.mnemonic}')"
            )

    def run(self) -> int:
        """Выполняет основной цикл: чтение, декодирование в ИП, исполнение."""
        program_counter = INITIAL_PC
        executed_count = INITIAL_PC
        try:
            while program_counter < self.memory.code_size:
                instruction, program_counter = decode_instruction_at(
                    self.memory.code_bytes,
                    program_counter,
                )
                self.execute_instruction(instruction)
                executed_count += BIT_SHIFT_BASE
        except DecodeError as exc:
            raise InterpreterError(str(exc)) from exc
        return executed_count


def split_range_tokens(raw_range: str) -> tuple[str, str]:
    """Разделяет строку диапазона по двоеточию или дефису на две части."""
    text = raw_range.strip()
    for separator in RANGE_SEPARATORS:
        if separator in text:
            parts = text.split(separator)
            if len(parts) == EXPECTED_RANGE_PARTS:
                return (
                    parts[FIRST_PART_INDEX].strip(),
                    parts[SECOND_PART_INDEX].strip(),
                )
            break
    raise InterpreterError(
        f"Некорректный формат диапазона '{raw_range}', ожидается START:END"
    )


def parse_memory_range(raw_range: str) -> MemoryRange:
    """Разбирает строку диапазона адресов вида START:END или START-END."""
    left_token, right_token = split_range_tokens(raw_range)
    try:
        start = int(left_token, AUTO_RADIX)
        end = int(right_token, AUTO_RADIX)
    except ValueError as exc:
        raise InterpreterError(
            f"Границы диапазона должны быть целыми числами: '{raw_range}'"
        ) from exc
    if start < MIN_ADDRESS or end < start:
        raise InterpreterError(
            f"Некорректные границы диапазона: {start}..{end}"
        )
    return MemoryRange(start=start, end=end)


def format_dump_json(dump_payload: dict[str, object]) -> str:
    """Сериализует структуру дампа памяти данных в строку формата JSON."""
    return json.dumps(dump_payload, ensure_ascii=False, indent=JSON_INDENT)
