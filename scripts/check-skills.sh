#!/usr/bin/env bash

set -euo pipefail

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)

bash "$SCRIPT_DIR/check-personal-skills.sh"
python3 -m unittest discover -s "$SCRIPT_DIR/tests" -p 'test_*.py'

printf 'Skill setup checks passed.\n'
