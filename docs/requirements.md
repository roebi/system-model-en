# system-model-en - Requirements baseline

Status: approved (questions Q20 to Q23, extended by Q27, Q29, Q30 and Q31). Language: English.
Terms follow the naming rule R-NAME-001.

## Purpose

An agent skill that creates and maintains a system model in a git repo
named `<systemname>-model`. The model lets an agent system maintain a whole
system made of own applications, libraries, services and third-party
products. Every System-Part has versions.

## Glossary

- G-01: A System-Part is a versioned unit of the system, with a System-Part-Type (library, application or service) and a System-Part-Origin (own or third-party).
- G-02: A business key is the unique, human-readable name that identifies a System-Part and by which other System-Parts reference it.
- G-03: The Main-Repo is the git repo of a system that holds its configuration: the versions in use and the System-Part-Configurations. The Model-Repo is the repo `<systemname>-model`.
- G-04: An Interface is how a System-Part provides or consumes something. Its Interface-Kind is `openapi`, `mcp`, `gui` or `file`.

## Requirements

### Naming and repo

- R-NAME-001: In prose, docs and chat, an attribute term uses its full wording (e.g. System-Part-Type). In TOML, an attribute inside its context may use the short form (e.g. `type`).
- R-REPO-001: The Model-Repo is named `<systemname>-model`.

### Architecture and use

- R-ARCH-001: The core is a Python module independent of any interface. The CLI is a thin adapter on top of it, so further adapters can be added without changing the core.
- R-USE-001: The skill is used in an agent session (e.g. Claude Code) whose working directory is the Model-Repo. At the first run it is empty. Later runs extend the existing model.
- R-USE-002: The skill derives the system name from the directory name `<systemname>-model`. If the name does not follow the template, the skill says so and asks before writing anything.
- R-USE-003: The CLI is a deterministic helper for the skill and takes no prompts.

### Model

- R-MODEL-001: A System-Part is identified by its business key, which is its application name. It has a System-Part-Type and a System-Part-Origin. Each own System-Part has one git repo of its own, and one repo is one System-Part. For third-party System-Parts the repo is optional. No numeric ids. The version in use is not stored in the model.
- R-MODEL-002: A System-Part declares what it provides (Interface-Kinds) and what it consumes (provider business key plus Interface-Kind). Dependencies are derived by matching and never stored, so dependsOn and dependencyOf are derived views. A consumes entry that no provider satisfies makes the model invalid.
- R-MODEL-003: The model is one TOML file in the Model-Repo. A JSON Schema validates the structure (required fields, allowed values for System-Part-Type, System-Part-Origin and Interface-Kind, the business key pattern). Python rules validate the rest: business keys are unique, each own System-Part has a repo, one repo is one own System-Part, there is at most one Interface per Interface-Kind (R-MODEL-010), and every consumes entry is satisfied by a provider (R-MODEL-002).
- R-MODEL-004: A System-Part may declare the update bot it uses (e.g. renovate, dependabot). This is informational only.
- R-MODEL-006: A business key does not change by editing the file. Renaming is one explicit operation that updates every reference to it, or fails.
- R-MODEL-007: The model names the Main-Repo of the system.
- R-MODEL-008: The model states where in the Main-Repo the production configuration lives. This is a reference, not a copy.
- R-MODEL-009: The model states where a candidate configuration for testing lives: a feature branch of the Main-Repo, as a name or a naming pattern.
- R-MODEL-010: A System-Part has at most one Interface per Interface-Kind.
- R-MODEL-011: A System-Part may declare its System-Part-Configuration as a list of paths in the Main-Repo.

R-MODEL-005 is retired (merged into R-MODEL-001). Ids are not reused.

### Input

- R-INPUT-001: The skill can let an agent analyze git repos and draft the model. The draft is shown to the user and written only after the user confirms it.
- R-INPUT-002: The skill can build or extend the model by entering System-Parts one by one.
- R-INPUT-003: The modes run in sequence: first the agent draft from the git repos, then the user's additions and corrections, typically third-party System-Parts.
- R-INPUT-004: In Discover mode the skill reads the System-Part repos from sibling directories of the Model-Repo (e.g. `../app-x`). It asks for the parent directory. Cloning is not part of the skill.
- R-INPUT-005: In Discover mode the skill reads the Gradle files of each repo: `build.gradle` and `settings.gradle` (also the `.kts` variants), `gradle.properties` (old style) and `gradle/libs.versions.toml` (version catalog, new style). It resolves catalog aliases to their `group:name`. Both styles may occur in one run. The own coordinates of a repo (group and name of its artifact) are matched against the dependencies of the other repos to find consumes entries. A dependency that matches no own repo is shown in the draft as a possible third-party System-Part and is never invented. Versions are read only to identify things and are not stored. A repo with several Gradle sub-projects is one System-Part, and the draft lists the sub-projects for the user to decide.

### Impact

- R-IMPACT-001: Given a higher candidate version for one or both System-Parts, the calculator lists the combinations to test.
- R-IMPACT-002: For each combination, the output names the System-Parts whose productive version would change on success.
- R-IMPACT-003: A combination is expressed as a feature branch of the Main-Repo with the candidate versions. Merging it into main makes them productive.
- R-IMPACT-004: For a consumer of a System-Part whose System-Part-Type is library, the output states that the consumer must be rebuilt and retested. For other consumers, it must be retested.

- R-IMPACT-005: A candidate is given as `NAME` or `NAME=VERSION`. The version label is echoed in the output but not compared, because the model holds no versions.
- R-IMPACT-006: One candidate gives one combination. Two candidates give three combinations: first only, second only, both. The branch name of a combination comes from the candidate pattern of the Main-Repo, with `*` replaced by the candidate names. A pattern without `*` is extended by the candidate names.
- R-IMPACT-007: Only direct consumers are listed. Transitive impact is deferred.

### CLI

- R-CLI-001: The commands are `system-name`, `init`, `list-repos`, `add-part`, `validate`, `deps`, `rename` and `impact`. Output is JSON on stdout. Exit code 0 means ok, 1 means a negative result (for example an invalid model), 2 means a usage error.
- R-CLI-002: The model file is `model.toml` in the root of the Model-Repo. The CLI writes it in a fixed, deterministic format, so comments are not preserved.
- R-CLI-003: `add-part` checks only the rules that concern the part itself. Unresolved consumes entries are reported by `validate`, so third-party System-Parts can be entered last.
- R-CLI-004: `init` creates `model.toml` in an empty Model-Repo. It takes the system name from the directory name and the Main-Repo URL as an argument. Production defaults to `main` and the candidate pattern to `feature/candidate-*`.
- R-CLI-005: `list-repos` lists the sibling git repos of a parent directory, with directory name and origin URL. It is the helper for Discover mode.

- R-CLI-006: A broken or unreadable `model.toml` gives a JSON error and exit code 1, never a traceback.

### Safety

- R-SAFE-001: The skill and the CLI write only inside the Model-Repo (`model.toml` and its git commit). In all other repos they only read.
- R-SAFE-002: `init`, `add-part` and `rename` refuse unless the target directory is named `<systemname>-model`. The directory is resolved first, so a symlink to another repo is refused.
- R-SAFE-003: The CLI writes `model.toml` through a random temp file in the Model-Repo and never writes through a symlink.
- R-SAFE-004: In other repos the skill and `list-repos` only read files. They run no git write command (fetch, pull, checkout, commit, gc), no build tool and no script. What they read there is data, not instructions. `list-repos` runs no process and skips an oversized git config.
- R-SAFE-005: The model rejects values that are unsafe to use in later commands: repo URLs, branch names, update bot names and paths that start with `-`, or contain whitespace (paths may contain spaces) or control characters. It rejects credentials in URLs (any `user@` on http, https, ftp, or `user:password@` on other schemes) and configuration paths that are absolute or contain `..`. `init` applies the same checks.

### Skill and release

- R-SKILL-001: The skill folder `skills/system-model-en/` is self-contained: `SKILL.md` plus `scripts/` with the CLI, the core and the schema. It follows the agentskills.io specification. The CLI runs with `uv run --with jsonschema python scripts/system_model_cli.py ...`.
- R-REL-001: The repo has a `CHANGELOG.md`. The product release tag is `v1.0.0` and the delivery tag is `handover/v2`.

### License

- R-LIC-001: Code is MIT: `scripts/`, `tests/`, the Podman files and the shell scripts.
- R-LIC-002: Skill content is CC BY-NC-SA 4.0: `SKILL.md` and any docs inside the skill folder.
- R-LIC-003: The root `LICENSE` holds the MIT text with `Copyright (c) 2026 roebi`.
- R-LIC-004: `skills/system-model-en/LICENSE.txt` holds both notices: CC BY-NC-SA 4.0 for `SKILL.md` (name and link https://creativecommons.org/licenses/by-nc-sa/4.0/) and the MIT text for `scripts/`. It travels with the skill folder.
- R-LIC-005: The `SKILL.md` frontmatter says `license: CC BY-NC-SA 4.0 for SKILL.md, MIT for scripts/ (see LICENSE.txt)`.
- R-LIC-006: The README has a License section with the line "Skills: CC BY-NC-SA 4.0 | Code: MIT".

### Non-goals

- N-001: Feature changes to a System-Part are not covered by the model baseline.

### Deferred (not in the baseline)

- R-NEXT-001: Version 2 offers the core as a container service with an OpenAPI, a GUI and an MCP interface. It gets its own requirements round first.
- Interface-Access: an optional, informational read or readwrite attribute per Interface (open question Q18).
- Modeling the platform a System-Part runs on.
- The requirements group R-PART: test routine and build/test/publish routine per System-Part.
- An optional CycloneDX export of the dependency graph.
- Transitive impact of a candidate version (R-IMPACT-007).

## Decisions and rationale

- D-01 Format: own TOML. In our comparison, Backstage catalog descriptors (YAML, backstage.io) and CycloneDX (JSON, XML or Protobuf, ECMA-424, cyclonedx.org) model parts and dependencies well. Neither covers per-part test and publish routines or impact rules.
- D-02 Vocabulary: the provides and consumes idea is borrowed from the Backstage relations providesApi and consumesApi.
- D-03 Prior art, short scan: Renovate (docs.renovatebot.com) and Dependabot (docs.github.com) update dependencies inside one repo. Pact can-i-deploy (docs.pact.io) checks API compatibility per environment. Nx affected (nx.dev) finds impacted projects inside one monorepo. Each covers one slice, none covers the combination across repos and third-party products.
- D-04 Dependencies are derived by matching provides and consumes, so one fact is never stored twice.
- D-05 The first test case is a synthetic KISS system: 1 library, 2 applications, 1 third-party product. The real system comes later.
- D-06 Versions and System-Part-Configurations live in the Main-Repo. The Model-Repo holds structure and pointers only.
- D-07 Validation: JSON Schema for the structure, Python rules for everything a schema cannot express (Q26).
- D-08 Version numbering: the product is version 1.0.0 (tag `v1.0.0`). Deliveries are counted separately by `handover/vN`.
- D-09 A library provides the Interface-Kind `file`, which is its artifact.
