"""Пакет ассемблера и интерпретатора УВМ (вариант №26)."""

from src.decoder import DecodeError, decode_instruction_at, decode_program
from src.encoder import (
    encode_instruction,
    encode_program,
    format_bytes_hex,
    format_program_bytes,
)
from src.interpreter import (
    InterpreterError,
    MemoryRange,
    UvmInterpreter,
    UvmMemory,
    parse_memory_range,
)
from src.models import AssemblerError, InstructionIR
from src.parser import assemble_to_ir, format_ir_lines

__all__ = [
    "AssemblerError",
    "DecodeError",
    "InstructionIR",
    "InterpreterError",
    "MemoryRange",
    "UvmInterpreter",
    "UvmMemory",
    "assemble_to_ir",
    "decode_instruction_at",
    "decode_program",
    "encode_instruction",
    "encode_program",
    "format_bytes_hex",
    "format_ir_lines",
    "format_program_bytes",
    "parse_memory_range",
]
