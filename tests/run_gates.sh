#!/usr/bin/env bash
# Runs all hard gates: scaffold check (incl. ShellCheck), ruff lint and format,
# bandit (Python SAST) and the pytest suite. Stops at the first failing gate.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${repo_root}"

bash tests/check_scaffold.sh
uv run --with ruff ruff check skills tests
uv run --with ruff ruff format --check skills tests
uv run --with bandit bandit -q -r skills/system-model-en/scripts
bash tests/run_tests.sh
