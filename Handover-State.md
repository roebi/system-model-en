# Handover State

## Project
system-model-en

## Status
Delivery 7 (handover/v7). Product version 1.0.3 is published on GitHub as
release v1.0.3; the tag v1.0.3 is on commit 31bc78b (the Podman handover
commit). 1.0.1 was the code and security review (all findings fixed), 1.0.2
added Gradle discovery for both styles, 1.0.3 adds the licenses (code MIT,
skill text CC BY-NC-SA 4.0), see CHANGELOG.md. All gates are green:
scaffold check with ShellCheck, ruff, bandit, pytest tests. The skill passes
the agentskills.io reference validator (skills-ref).

## Known issues
- Podman verified locally on 2026-12-06 (Fedora): `./podman_build.sh` builds
  the image localhost/system-model-en:dev (python:3.12-slim, uv 0.13.13) and
  `./podman_run.sh tests/run_tests.sh` passes: 126 passed in 0.47s.
- Semgrep not run: its rule registry (semgrep.dev) was blocked in the sandbox.
  Run `semgrep scan --config p/python skills/system-model-en/scripts` locally.
- Trivy on the image (2026-12-06): Critical findings fixed by `apt-get
  upgrade` (openssl, libzstd, shadow have fixes in Debian 13). High findings
  in pip 25.0.1 (bundled in python:3.12-slim) fixed: pip is removed, uv 0.13.13
  is copied as a static binary from ghcr.io/astral-sh/uv. Checked with the OSV
  database, not yet with a Trivy rerun after rebuild (Trivy was not available
  in the agent container).
- Remaining Debian 13 findings have no fix in trixie yet (e.g. pam
  CVE-2025-8941, perl, tar, sqlite3, util-linux, systemd). They go away with
  later Debian point releases and a rebuild (`--pull=newer` + apt upgrade).
  Use `trivy image --ignore-unfixed` to see only the findings you can fix.
- Residual risk: the uv command does not pin the `jsonschema` version. A
  lock file or an exact pin would remove this.
- The skill was tested through the CLI and by content tests of SKILL.md. It has
  not yet been used by a real agent session on a real system.

## How to run
- `./tests/run_gates.sh` runs all hard gates (needs uv).
- CLI: `uv run --with jsonschema python scripts/system_model_cli.py --help`
  from `skills/system-model-en`.

## Deferred items
- Interface-Access (informational read or readwrite per Interface)
- Modeling the platform a System-Part runs on
- Requirements group R-PART (test routine, build/test/publish routine)
- R-NEXT-001: container service with OpenAPI, GUI and MCP (version 2)
- Transitive impact (R-IMPACT-007)
- Optional CycloneDX export of the dependency graph

## Next steps
- Rebuild and rerun `trivy image --severity HIGH,CRITICAL localhost/system-model-en:dev`
  to confirm the pip fix, then `./podman_run.sh tests/run_tests.sh`
- Run semgrep locally
- Only v1.0.3 is on GitHub. The tags handover/v1 to v7 and v1.0.0 to v1.0.2
  are local only. GitHub Desktop does not push tags made on the command line.
- First real use: new empty repo <systemname>-model, install the skill, run
  Discover mode on the sibling repos, then Enter mode for third-party parts
- Report problems from the first real use, then plan version 2
