#!/usr/bin/env bash
# Scaffold check for system-model-en.
# Verifies the files, executable bits, requirement ids, ASCII-safe text and ShellCheck.
set -u

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
failures=0

pass() {
  printf 'ok:   %s\n' "$1"
}

fail() {
  printf 'FAIL: %s\n' "$1"
  failures=$((failures + 1))
}

check_file_exists() {
  local path="$1"
  if [ -f "${repo_root}/${path}" ]; then
    pass "exists ${path}"
  else
    fail "missing ${path}"
  fi
}

check_executable() {
  local path="$1"
  if [ -x "${repo_root}/${path}" ]; then
    pass "executable ${path}"
  else
    fail "not executable ${path}"
  fi
}

check_requirement_id() {
  local id="$1"
  if grep -qF -- "- ${id}:" "${repo_root}/docs/requirements.md" 2>/dev/null; then
    pass "requirements has ${id}"
  else
    fail "requirements lacks ${id}"
  fi
}

check_ascii_only() {
  local path="$1"
  if [ ! -f "${repo_root}/${path}" ]; then
    return
  fi
  if LC_ALL=C grep -qP '[^\x00-\x7F]' "${repo_root}/${path}"; then
    fail "non-ASCII characters in ${path}"
  else
    pass "ASCII only ${path}"
  fi
}

check_shellcheck() {
  local path="$1"
  if ! command -v shellcheck >/dev/null 2>&1; then
    fail "shellcheck is not installed"
    return
  fi
  if shellcheck "${repo_root}/${path}"; then
    pass "shellcheck ${path}"
  else
    fail "shellcheck ${path}"
  fi
}

scripts=(podman_build.sh podman_run.sh entrypoint.sh tests/check_scaffold.sh tests/run_tests.sh tests/run_gates.sh)
skill_dir=skills/system-model-en
core_dir=${skill_dir}/scripts/system_model
sources=(
  "${skill_dir}/SKILL.md" "${skill_dir}/scripts/system_model_cli.py"
  "${core_dir}/__init__.py" "${core_dir}/core.py" "${core_dir}/tomlio.py" "${core_dir}/storage.py"
  "${core_dir}/repos.py" "${core_dir}/cli.py" "${core_dir}/model.schema.json"
  tests/conftest.py tests/test_safety.py tests/test_model.py tests/test_impact.py tests/test_cli.py tests/test_skill.py
  tests/fixtures/kiss-model/model.toml pytest.ini ruff.toml CHANGELOG.md
  LICENSE "${skill_dir}/LICENSE.txt" tests/test_license.py
)
texts=(README.md Dockerfile .gitignore Handover-State.md docs/requirements.md "${scripts[@]}" "${sources[@]}")
requirement_ids=(
  G-01 G-02 G-03 G-04
  R-NAME-001 R-REPO-001 R-ARCH-001
  R-USE-001 R-USE-002 R-USE-003
  R-MODEL-001 R-MODEL-002 R-MODEL-003 R-MODEL-004 R-MODEL-006
  R-MODEL-007 R-MODEL-008 R-MODEL-009 R-MODEL-010 R-MODEL-011
  R-INPUT-001 R-INPUT-002 R-INPUT-003 R-INPUT-004 R-INPUT-005
  R-IMPACT-001 R-IMPACT-002 R-IMPACT-003 R-IMPACT-004
  R-IMPACT-005 R-IMPACT-006 R-IMPACT-007
  R-CLI-001 R-CLI-002 R-CLI-003 R-CLI-004 R-CLI-005
  R-CLI-006 R-SAFE-001 R-SAFE-002 R-SAFE-003 R-SAFE-004 R-SAFE-005
  R-LIC-001 R-LIC-002 R-LIC-003 R-LIC-004 R-LIC-005 R-LIC-006
  R-SKILL-001 R-REL-001
  N-001 R-NEXT-001
)

for path in "${texts[@]}"; do
  check_file_exists "${path}"
  check_ascii_only "${path}"
done

for path in "${scripts[@]}"; do
  check_executable "${path}"
  check_shellcheck "${path}"
done

for id in "${requirement_ids[@]}"; do
  check_requirement_id "${id}"
done

if [ "${failures}" -gt 0 ]; then
  printf '\n%s check(s) failed\n' "${failures}"
  exit 1
fi
printf '\nall checks passed\n'
