#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

export PYTHONDONTWRITEBYTECODE=1
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8

find_python() {
    for candidate in "python3" "python" "py -3"; do
        if ${candidate} -c "import sys" >/dev/null 2>&1; then
            echo "${candidate}"
            return 0
        fi
    done
    echo "Ошибка: интерпретатор Python 3 не найден в PATH." >&2
    return 1
}

PY_CMD="$(find_python)"

echo "=== Запуск всех модульных и интеграционных тестов ==="
${PY_CMD} -B -m unittest discover -s tests -v

RAW_TMP="$(mktemp -d)"
trap 'rm -rf "${RAW_TMP}"' EXIT
if command -v cygpath >/dev/null 2>&1; then
    TMP_DIR="$(cygpath -m "${RAW_TMP}")"
else
    TMP_DIR="${RAW_TMP}"
fi

echo ""
echo "=== Этап 2: байтовый вывод тестов спецификации УВМ №26 ==="
${PY_CMD} -B -m src.cli examples/spec_test.asm "${TMP_DIR}/spec.bin" --test

for CASE_NUM in 1 2 3; do
    echo ""
    echo "=== Этап 5: векторная задача ROR длины 6 (Пример ${CASE_NUM}) ==="
    ASM_FILE="examples/vector_ror_case${CASE_NUM}.asm"
    BIN_FILE="${TMP_DIR}/vec_${CASE_NUM}.bin"
    DUMP_FILE="${TMP_DIR}/vec_${CASE_NUM}.json"
    ${PY_CMD} -B -m src.cli "${ASM_FILE}" "${BIN_FILE}"
    ${PY_CMD} -B -m src.interpreter_cli "${BIN_FILE}" "${DUMP_FILE}" "300:325"
    cat "${DUMP_FILE}"
done
