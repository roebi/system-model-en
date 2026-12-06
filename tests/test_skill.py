"""Acceptance tests for the skill folder and the release files (R-SKILL, R-INPUT, R-REL)."""

import re
import subprocess
import sys

import pytest

from conftest import CLI_SCRIPT, ROOT, SKILL_DIR

SKILL_MD = SKILL_DIR / "SKILL.md"


@pytest.fixture
def skill_text():
    return SKILL_MD.read_text(encoding="utf-8")


def test_r_skill_001_skill_folder_is_self_contained():
    for relative in (
        "SKILL.md",
        "scripts/system_model_cli.py",
        "scripts/system_model/core.py",
        "scripts/system_model/model.schema.json",
    ):
        assert (SKILL_DIR / relative).is_file(), relative


def test_r_skill_001_frontmatter_follows_the_specification(skill_text):
    match = re.match(r"---\n(.*?)\n---\n", skill_text, re.DOTALL)
    assert match, "frontmatter missing"
    fields = dict(line.split(": ", 1) for line in match.group(1).splitlines() if ": " in line)
    assert fields["name"] == SKILL_DIR.name
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", fields["name"]) and len(fields["name"]) <= 64
    assert 0 < len(fields["description"]) <= 1024


def test_r_skill_001_cli_runs_from_the_skill_folder(kiss_dir):
    result = subprocess.run(
        [sys.executable, str(CLI_SCRIPT), "system-name", "--dir", str(kiss_dir)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0 and '"system": "kiss"' in result.stdout


def test_r_skill_001_skill_names_the_uv_command(skill_text):
    assert "uv run --with jsonschema python scripts/system_model_cli.py" in skill_text


def test_r_use_001_skill_describes_the_empty_model_repo_start(skill_text):
    assert "empty" in skill_text and "init" in skill_text


def test_r_use_002_skill_asks_when_the_directory_name_does_not_fit(skill_text):
    assert "system-name" in skill_text
    assert re.search(r"does not follow.*ask", skill_text, re.IGNORECASE | re.DOTALL)


def test_r_input_001_discover_mode_writes_only_after_confirmation(skill_text):
    section = skill_text.split("## Discover mode", 1)[1].split("\n## ", 1)[0]
    assert "draft" in section.lower()
    assert re.search(r"only after the user confirms", section)


def test_r_input_002_enter_mode_adds_parts_one_by_one(skill_text):
    section = skill_text.split("## Enter mode", 1)[1].split("\n## ", 1)[0]
    assert "one by one" in section and "add-part" in section


def test_r_input_003_modes_run_in_sequence(skill_text):
    assert "Run Discover mode first, then Enter mode" in skill_text


def test_r_input_004_discover_reads_sibling_directories_and_asks_for_the_parent(skill_text):
    section = skill_text.split("## Discover mode", 1)[1].split("\n## ", 1)[0]
    assert "sibling directories" in section
    assert "parent directory" in section and "list-repos" in section
    assert "Cloning is not part of this skill" in section


def test_r_rel_001_changelog_has_the_first_release():
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert re.search(r"^## \[1\.0\.0\]", changelog, re.MULTILINE)
