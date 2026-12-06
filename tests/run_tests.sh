#!/usr/bin/env bash
# Runs the pytest suite with uv. Extra arguments are passed to pytest.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${repo_root}"
exec uv run --with pytest --with jsonschema pytest -q "$@"
