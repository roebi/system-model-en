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
- podman_build.sh, podman_run.sh and the Dockerfile are checked with
  ShellCheck and bash -n only. Podman was not available in the build sandbox,
  so the image build and run have not been executed.
- Semgrep not run: its rule registry (semgrep.dev) was blocked in the sandbox.
  Run `semgrep scan --config p/python skills/system-model-en/scripts` locally.
- Trivy or Grype on the image is not done yet (needs the image build).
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
- Run ./podman_build.sh and ./podman_run.sh tests/run_tests.sh locally and report
- Run semgrep locally
- Push to GitHub: git push origin main, then git push origin 'refs/tags/handover/*'
  and git push origin 'refs/tags/v*' (never --tags)
- First real use: new empty repo <systemname>-model, install the skill, run
  Discover mode on the sibling repos, then Enter mode for third-party parts
- Report problems from the first real use, then plan version 2
