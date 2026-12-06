"""Shared fixtures for the system-model-en tests."""

import json
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "kiss-model" / "model.toml"
SKILL_DIR = ROOT / "skills" / "system-model-en"
CLI_SCRIPT = SKILL_DIR / "scripts" / "system_model_cli.py"
MAIN_REPO_URL = "https://git.example.org/kiss/kiss-main.git"


@pytest.fixture
def kiss():
    return tomllib.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.fixture
def schema():
    from system_model import storage

    return storage.load_schema()


@pytest.fixture
def codes(schema):
    from system_model import core

    def _codes(data):
        return {error["code"] for error in core.validate(data, schema)}

    return _codes


@pytest.fixture
def kiss_dir(tmp_path):
    """A Model-Repo directory named kiss-model holding the KISS model."""
    target = tmp_path / "kiss-model"
    target.mkdir()
    (target / "model.toml").write_bytes(FIXTURE.read_bytes())
    return target


@pytest.fixture
def run_cli(capsys):
    def _run(*argv):
        from system_model import cli

        code = cli.main([str(item) for item in argv])
        out = capsys.readouterr().out
        return code, (json.loads(out) if out.strip() else None)

    return _run


def part(name, **overrides):
    base = {"name": name, "type": "application", "origin": "third-party"}
    base.update(overrides)
    return base
