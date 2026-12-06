# system-model-en - Requirements baseline

Status: approved (questions Q20 to Q23). Language: English.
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
- R-MODEL-003: The model is one TOML file in the Model-Repo, validated against a schema.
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

### Impact

- R-IMPACT-001: Given a higher candidate version for one or both System-Parts, the calculator lists the combinations to test.
- R-IMPACT-002: For each combination, the output names the System-Parts whose productive version would change on success.
- R-IMPACT-003: A combination is expressed as a feature branch of the Main-Repo with the candidate versions. Merging it into main makes them productive.
- R-IMPACT-004: For a consumer of a System-Part whose System-Part-Type is library, the output states that the consumer must be rebuilt and retested. For other consumers, it must be retested.

### Non-goals

- N-001: Feature changes to a System-Part are not covered by the model baseline.

### Deferred (not in the baseline)

- R-NEXT-001: Version 2 offers the core as a container service with an OpenAPI, a GUI and an MCP interface. It gets its own requirements round first.
- Interface-Access: an optional, informational read or readwrite attribute per Interface (open question Q18).
- Modeling the platform a System-Part runs on.
- The requirements group R-PART: test routine and build/test/publish routine per System-Part.
- An optional CycloneDX export of the dependency graph.

## Decisions and rationale

- D-01 Format: own TOML. In our comparison, Backstage catalog descriptors (YAML, backstage.io) and CycloneDX (JSON, XML or Protobuf, ECMA-424, cyclonedx.org) model parts and dependencies well. Neither covers per-part test and publish routines or impact rules.
- D-02 Vocabulary: the provides and consumes idea is borrowed from the Backstage relations providesApi and consumesApi.
- D-03 Prior art, short scan: Renovate (docs.renovatebot.com) and Dependabot (docs.github.com) update dependencies inside one repo. Pact can-i-deploy (docs.pact.io) checks API compatibility per environment. Nx affected (nx.dev) finds impacted projects inside one monorepo. Each covers one slice, none covers the combination across repos and third-party products.
- D-04 Dependencies are derived by matching provides and consumes, so one fact is never stored twice.
- D-05 The first test case is a synthetic KISS system: 1 library, 2 applications, 1 third-party product. The real system comes later.
- D-06 Versions and System-Part-Configurations live in the Main-Repo. The Model-Repo holds structure and pointers only.
