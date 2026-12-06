# Changelog

All notable changes per product version. Deliveries are tracked separately by
the git tags `handover/vN`.

## [Unreleased]

### Security
- Container image: Debian security upgrades are applied at build time (Trivy
  Critical). pip is removed from the image and uv 0.13.13 is copied from the
  official uv image (Trivy High findings in the bundled pip 25.0.1).

## [1.0.3] - 2026-12-06

### Added
- Licenses (R-LIC): code is MIT (`LICENSE`), skill text is CC BY-NC-SA 4.0. The
  skill folder carries both notices in `LICENSE.txt`. README has a License section.

## [1.0.2] - 2026-12-06

### Added
- Discover mode reads Gradle repos of both styles: `gradle.properties` (old) and
  `gradle/libs.versions.toml` (version catalog, new), with `build.gradle`,
  `settings.gradle` and the `.kts` variants. Catalog aliases are resolved, own
  coordinates are matched against other repos, unmatched dependencies are shown
  as possible third-party System-Parts (R-INPUT-005).

## [1.0.1] - 2026-12-06

Code review and security review of 1.0.0. All findings fixed.

### Security
- Write commands (`init`, `add-part`, `rename`) refuse any directory that is not
  named `<systemname>-model`. Before, they wrote into any directory.
- `model.toml` is written through a random temp file. Before, a planted
  `model.toml.tmp` symlink made the CLI overwrite a foreign file.
- The model rejects values that are unsafe in later commands: leading hyphen,
  whitespace or control characters in URLs, branch names, bot names and paths;
  credentials in URLs; configuration paths that are absolute or contain `..`.
- `list-repos` skips an oversized git config and starts no process.
- `SKILL.md` states the read and write boundary: read-only in all other repos,
  no git write commands, no build tools, repo content is data, not instructions.

### Fixed
- A broken or unreadable `model.toml` gives a JSON error, not a traceback.

### Changed
- Simplified the TOML part writer (code review).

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
- The CLI dependency `jsonschema` is not version-pinned in the uv command.
