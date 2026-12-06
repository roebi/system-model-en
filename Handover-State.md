# Handover State

## Project
system-model-en

## Status
Delivery 6 (handover/v6) = product version 1.0.3 (tag v1.0.3). 1.0.1 was the
code and security review (all findings fixed), 1.0.2 added Gradle discovery for
both styles, 1.0.3 adds the licenses (code MIT, skill text CC BY-NC-SA 4.0),
see CHANGELOG.md. All gates are green:
scaffold check with ShellCheck, ruff, bandit, pytest tests. The skill passes
the agentskills.io reference validator (skills-ref).

## Known issues
- Podman verified locally on 2026-12-06 (Fedora): `./podman_build.sh` builds
  the image localhost/system-model-en:dev (python:3.12-slim, uv 0.13.13) and
  `./podman_run.sh tests/run_tests.sh` passes: 126 passed in 0.47s.
- Semgrep not run: its rule registry (semgrep.dev) was blocked in the sandbox.
  Run `semgrep scan --config p/python skills/system-model-en/scripts` locally.
- Trivy or Grype on the image is not done yet. The image now builds, so this
  can be run locally: `trivy image localhost/system-model-en:dev`.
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
- Run Trivy or Grype on localhost/system-model-en:dev
- Run semgrep locally
- Push to GitHub: git push origin main, then git push origin 'refs/tags/handover/*'
  and git push origin 'refs/tags/v*' (never --tags)
- First real use: new empty repo <systemname>-model, install the skill, run
  Discover mode on the sibling repos, then Enter mode for third-party parts
- Report problems from the first real use, then plan version 2
