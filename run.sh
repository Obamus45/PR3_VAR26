#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

export PYTHONDONTWRITEBYTECODE=1

echo "=== Запуск всех модульных и интеграционных тестов ==="
python3 -B -m unittest discover -s tests -v

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "${TMP_DIR}"' EXIT

echo ""
echo "=== Этап 2: байтовый вывод тестов спецификации УВМ №26 ==="
python3 -B -m src.cli examples/spec_test.asm "${TMP_DIR}/spec.bin" --test

for CASE_NUM in 1 2 3; do
    echo ""
    echo "=== Этап 5: векторная задача ROR длины 6 (Пример ${CASE_NUM}) ==="
    ASM_FILE="examples/vector_ror_case${CASE_NUM}.asm"
    BIN_FILE="${TMP_DIR}/vec_${CASE_NUM}.bin"
    DUMP_FILE="${TMP_DIR}/vec_${CASE_NUM}.json"
    python3 -B -m src.cli "${ASM_FILE}" "${BIN_FILE}"
    python3 -B -m src.interpreter_cli "${BIN_FILE}" "${DUMP_FILE}" "300:325"
    cat "${DUMP_FILE}"
done
