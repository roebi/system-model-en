# Handover State

## Project
system-model-en

## Status
Phase 1 done (handover/v1): repo on main, approved requirements baseline in
docs/requirements.md, README, Podman defaults, scaffold check (green).

## Known issues
- podman_build.sh, podman_run.sh and the Dockerfile are checked with
  ShellCheck and bash -n only. Podman was not available in the build
  sandbox, so the image build and run have not been executed yet.
- Trivy or Grype on the image is part of phase 5.

## Deferred items
- Interface-Access (informational read or readwrite per Interface)
- Modeling the platform a System-Part runs on
- Requirements group R-PART (test routine, build/test/publish routine)
- R-NEXT-001: container service with OpenAPI, GUI and MCP (version 2)
- Optional CycloneDX export of the dependency graph

## Next steps
- Run ./podman_build.sh once locally and report the result
- Phase 2: KISS test case, JSON Schema, acceptance tests per requirement id
- Phase 3: Python core module system_model (TDD) and thin CLI helper
- Phase 4: the skill (SKILL.md, Enter mode and Discover mode)
- Phase 5: security gates, self-review, delivery
