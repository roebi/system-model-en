# system-model-en

An agent skill that creates and maintains a system model for a whole system
of own applications, libraries, services and third-party products.

Status: product version 1.0.3. The skill, the core module with its CLI helper,
the model schema and the KISS test case are in place. Version 2 (a container
service with OpenAPI, GUI and MCP) is deferred, see `docs/requirements.md`.

## Intended use

1. Create a new, empty git repo named `<systemname>-model`.
2. Open an agent session (e.g. Claude Code) in that repo, with the skill
   `skills/system-model-en` installed.
3. Use the skill: let the agent draft System-Parts from sibling git repos
   (Discover mode), then add the rest one by one (Enter mode), typically the
   third-party System-Parts.
4. The skill writes the model as one file, `model.toml`, validates it with the
   deterministic helper CLI, shows the result and commits.

## Read and write boundary

The skill and the CLI write only inside the Model-Repo (`model.toml` and its git
commit). In all other repos they only read. The write commands refuse any
directory that is not named `<systemname>-model`, never write through a symlink,
and reject unsafe values such as credentials in URLs. See the R-SAFE group in
`docs/requirements.md`.

## Layout

- `skills/system-model-en/` - the skill: `SKILL.md`, and `scripts/` with the CLI,
  the core module `system_model` and the JSON Schema
- `docs/requirements.md` - approved requirements, glossary, decisions
- `tests/` - acceptance tests (one per requirement id), the KISS test case in
  `tests/fixtures/kiss-model/`, and the gate scripts
- `CHANGELOG.md` - changes per product version

## CLI helper

```bash
cd skills/system-model-en
uv run --with jsonschema python scripts/system_model_cli.py --help
uv run --with jsonschema python scripts/system_model_cli.py validate --dir ../../tests/fixtures/kiss-model
```

Output is JSON. Exit code 0 is ok, 1 is a negative result, 2 is a usage error.
Requires Python 3.11 or newer and uv.

## Container

Podman is the default way to run everything.

```bash
./podman_build.sh                 # build the image, safe to repeat
./podman_run.sh python3 --version # run a command with the repo mounted at /work
./podman_run.sh tests/run_tests.sh   # run the test suite in the container
```

## Checks

```bash
./tests/run_gates.sh              # all hard gates, see below
./tests/run_tests.sh              # pytest only
./tests/check_scaffold.sh         # files, ids, ASCII-safe text, ShellCheck
```

`run_gates.sh` runs the scaffold check (including ShellCheck), ruff lint and
format, bandit and the pytest suite.

## License

Skills: CC BY-NC-SA 4.0 | Code: MIT

The code is under the MIT license, see `LICENSE`. The skill text
(`skills/system-model-en/SKILL.md`) is under CC BY-NC-SA 4.0. The skill folder
carries both notices in `skills/system-model-en/LICENSE.txt`, so it stays
correct when you copy the folder alone.
