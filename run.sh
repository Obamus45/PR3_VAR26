#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

export PYTHONDONTWRITEBYTECODE=1

echo "=== Запуск модульных тестов ==="
python3 -B -m unittest discover -s tests -v

echo ""
echo "=== Демонстрация Этапа 1 (тесты спецификации УВМ, вариант №26) ==="
TMP_BIN="$(mktemp)"
trap 'rm -f "${TMP_BIN}"' EXIT
python3 -B -m src.cli examples/spec_test.asm "${TMP_BIN}" --test
