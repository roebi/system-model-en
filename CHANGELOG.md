# Changelog

All notable changes per product version. Deliveries are tracked separately by
the git tags `handover/vN`.

## [1.0.0] - 2026-12-06

First usable version of the skill.

### Added
- Skill `skills/system-model-en` with Discover mode and Enter mode, following
  the agentskills.io specification.
- Core module `system_model` (pure functions): validation, derived
  dependencies, rename, impact calculator.
- JSON Schema for the structure of `model.toml`, plus Python rules for unique
  business keys, repo rules, one Interface per Interface-Kind and resolved
  consumes entries.
- CLI helper with the commands `system-name`, `init`, `list-repos`, `add-part`,
  `validate`, `deps`, `rename` and `impact`. JSON output, no prompts.
- KISS test case (1 library, 2 applications, 1 third-party product) and one
  acceptance test per requirement id.
- Gate scripts: scaffold check with ShellCheck, ruff, bandit, pytest.

### Known limits
- Impact lists direct consumers only, transitive impact is deferred.
- Interface-Access, platform modeling, test and publish routines per
  System-Part, and the container service (version 2) are deferred.
- Podman image build and run are not verified yet. Semgrep was not run because
  its rule registry was not reachable from the build sandbox.
