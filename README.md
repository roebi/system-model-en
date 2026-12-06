# system-model-en

An agent skill that creates and maintains a system model for a whole system
of own applications, libraries, services and third-party products.

Status: phase 1 (requirements baseline and scaffold). The core module, the
skill itself and the checks follow in later phases, see `Handover-State.md`.

## Intended use

1. Create a new, empty git repo named `<systemname>-model`.
2. Open an agent session (e.g. Claude Code) in that repo.
3. Use the skill: describe System-Parts one by one, let the agent draft them
   from sibling git repos, or both in sequence.
4. The skill writes the model as one TOML file, validates it with the
   deterministic helper CLI, shows the result and commits.

## Documents

- `docs/requirements.md` - approved requirements baseline, glossary, decisions

## Container

Podman is the default way to run everything.

```bash
./podman_build.sh                 # build the image, safe to repeat
./podman_run.sh python3 --version # run a command with the repo mounted at /work
```

## Checks

```bash
./tests/check_scaffold.sh         # files, ids, ASCII-safe text, ShellCheck
```
