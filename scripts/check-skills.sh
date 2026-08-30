#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)

bash "$SCRIPT_DIR/check-personal-skills.sh"
python3 -m py_compile "$SCRIPT_DIR/manage-locked-skills.py"
python3 "$SCRIPT_DIR/manage-locked-skills.py" verify-lock
python3 -m unittest discover -s "$SCRIPT_DIR/tests" -p 'test_*.py'
python3 -B "$SCRIPT_DIR/check-atomic-analysis-skills.py" --root "$SCRIPT_DIR/.."

printf 'Skill setup checks passed.\n'
