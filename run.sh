#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

export PYTHONDONTWRITEBYTECODE=1

echo "=== Запуск модульных и интеграционных тестов ==="
python3 -B -m unittest discover -s tests -v

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "${TMP_DIR}"' EXIT

echo ""
echo "=== Этап 2: ассемблирование тестов спецификации УВМ №26 ==="
python3 -B -m src.cli examples/spec_test.asm "${TMP_DIR}/spec.bin" --test

echo ""
echo "=== Этап 3: копирование массива (100..104 -> 110..114) ==="
python3 -B -m src.cli examples/array_copy.asm "${TMP_DIR}/copy.bin"
python3 -B -m src.interpreter_cli \
    "${TMP_DIR}/copy.bin" "${TMP_DIR}/copy_dump.json" "100:114"
cat "${TMP_DIR}/copy_dump.json"

echo ""
echo "=== Этап 4: вычисления АЛУ ror (адреса 200..205) ==="
python3 -B -m src.cli examples/alu_ror.asm "${TMP_DIR}/alu.bin"
python3 -B -m src.interpreter_cli \
    "${TMP_DIR}/alu.bin" "${TMP_DIR}/alu_dump.json" "200:205"
cat "${TMP_DIR}/alu_dump.json"
