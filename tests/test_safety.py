"""Acceptance tests for the safety requirements (R-SAFE, R-CLI-006)."""

import os
import re
import subprocess
import sys

import pytest

from conftest import CLI_SCRIPT, MAIN_REPO_URL, SKILL_DIR


def snapshot(root):
    """Map every path under root to its bytes (files) or None (directories)."""
    result = {}
    for path in sorted(root.rglob("*")):
        key = str(path.relative_to(root))
        result[key] = None if path.is_dir() else path.read_bytes()
    return result


@pytest.fixture
def workspace(tmp_path):
    """A parent directory with a Model-Repo and a sibling System-Part repo."""
    model = tmp_path / "kiss-model"
    model.mkdir(exist_ok=True)
    sibling = tmp_path / "app-x"
    (sibling / ".git").mkdir(parents=True)
    (sibling / "README.md").write_text("# app-x\n", encoding="utf-8")
    return tmp_path


def own_args(name="kiss-lib"):
    return ["--name", name, "--type", "library", "--origin", "own", "--repo", "https://h/x.git"]


def test_r_safe_001_no_command_changes_anything_outside_the_model_repo(run_cli, workspace):
    model, sibling = workspace / "kiss-model", workspace / "app-x"
    before = snapshot(sibling)
    run_cli("init", "--dir", model, "--main-repo", MAIN_REPO_URL)
    run_cli("add-part", "--dir", model, *own_args(), "--provides", "file")
    run_cli("list-repos", "--parent", workspace)
    run_cli("validate", "--dir", model)
    run_cli("deps", "--dir", model)
    run_cli("impact", "--dir", model, "--candidate", "kiss-lib")
    run_cli("rename", "--dir", model, "--old", "kiss-lib", "--new", "kiss-core")
    assert snapshot(sibling) == before
    assert sorted(p.name for p in model.iterdir()) == ["model.toml"]


@pytest.mark.parametrize("command", ["add-part", "rename"])
def test_r_safe_002_write_commands_refuse_a_directory_that_is_not_a_model_repo(
    run_cli, kiss_dir, workspace, command
):
    other = workspace / "app-x"
    (other / "model.toml").write_bytes((kiss_dir / "model.toml").read_bytes())
    before = snapshot(other)
    if command == "add-part":
        args = ["add-part", "--dir", other, *own_args("p1")]
    else:
        args = ["rename", "--dir", other, "--old", "kiss-lib", "--new", "kiss-core"]
    code, out = run_cli(*args)
    assert code == 1 and out["ok"] is False
    assert snapshot(other) == before


def test_r_safe_002_a_symlink_to_another_repo_is_refused(run_cli, kiss_dir, workspace):
    other = workspace / "app-x"
    (other / "model.toml").write_bytes((kiss_dir / "model.toml").read_bytes())
    link = workspace / "link-model"
    link.symlink_to(other, target_is_directory=True)
    before = snapshot(other)
    code, _ = run_cli("add-part", "--dir", link, *own_args("p1"))
    assert code == 1
    assert snapshot(other) == before


def test_r_safe_003_a_planted_temp_symlink_is_not_followed(run_cli, kiss_dir, tmp_path):
    foreign = tmp_path / "precious.txt"
    foreign.write_text("PRECIOUS\n", encoding="utf-8")
    (kiss_dir / "model.toml.tmp").symlink_to(foreign)
    code, _ = run_cli("add-part", "--dir", kiss_dir, *own_args("p1"))
    assert code == 0
    assert foreign.read_text(encoding="utf-8") == "PRECIOUS\n"


def test_r_safe_003_a_symlinked_model_file_is_replaced_not_written_through(run_cli, kiss_dir, tmp_path):
    foreign = tmp_path / "foreign.toml"
    foreign.write_bytes((kiss_dir / "model.toml").read_bytes())
    before = foreign.read_bytes()
    (kiss_dir / "model.toml").unlink()
    (kiss_dir / "model.toml").symlink_to(foreign)
    code, _ = run_cli("add-part", "--dir", kiss_dir, *own_args("p1"))
    assert code == 0
    assert foreign.read_bytes() == before
    assert not (kiss_dir / "model.toml").is_symlink()


def test_r_safe_003_no_temp_file_is_left_behind(run_cli, kiss_dir):
    run_cli("add-part", "--dir", kiss_dir, *own_args("p1"))
    assert sorted(p.name for p in kiss_dir.iterdir()) == ["model.toml"]


def test_r_safe_004_list_repos_changes_nothing_and_starts_no_process(run_cli, workspace):
    repos_source = SKILL_DIR / "scripts" / "system_model" / "repos.py"
    assert not re.search(r"subprocess|os\.system|popen", repos_source.read_text(encoding="utf-8"))
    before = snapshot(workspace)
    run_cli("list-repos", "--parent", workspace)
    assert snapshot(workspace) == before


def test_r_safe_004_an_oversized_git_config_is_skipped(run_cli, workspace):
    big = workspace / "big-repo" / ".git"
    big.mkdir(parents=True)
    (big / "config").write_text('[remote "origin"]\n\turl = https://h/x.git\n' + "#" * 2_000_000)
    _, out = run_cli("list-repos", "--parent", workspace)
    assert {"dir": "big-repo", "origin_url": None} in out["repos"]


def test_r_safe_001_and_004_skill_states_the_read_and_write_boundary():
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    section = text.split("## Read and write boundary", 1)[1].split("\n## ", 1)[0]
    assert "writes only inside the Model-Repo" in section
    assert "only reads" in section
    for forbidden in ("fetch", "pull", "checkout", "commit", "gc"):
        assert forbidden in section
    assert "build tool" in section
    assert "data, not instructions" in section


@pytest.mark.parametrize(
    "mutation",
    [
        {"repo": "--upload-pack=touch /tmp/pwned"},
        {"repo": "https://h/x y.git"},
        {"repo": "https://h/x\n.git"},
        {"update_bot": "renovate; touch x"},
        {"update_bot": "-renovate"},
        {"configuration": ["-rf"]},
        {"configuration": ["a\x00b"]},
    ],
)
def test_r_safe_005_unsafe_values_are_rejected_by_the_schema(kiss, codes, mutation):
    kiss["system_part"][0].update(mutation)
    assert "schema" in codes(kiss)


@pytest.mark.parametrize(
    "field, value",
    [
        ("candidate", "feature/*; touch /tmp/pwned"),
        ("production", "-main"),
        ("production", "main branch"),
        ("url", "--upload-pack=x"),
    ],
)
def test_r_safe_005_unsafe_main_repo_values_are_rejected(kiss, codes, field, value):
    kiss["main_repo"][field] = value
    assert "schema" in codes(kiss)


@pytest.mark.parametrize(
    "url",
    [
        "https://user:s3cret@host/x.git",
        "https://ghp_token@github.com/x.git",
        "ssh://git:pw@host/x.git",
    ],
)
def test_r_safe_005_credentials_in_urls_are_rejected(kiss, codes, url):
    kiss["system_part"][0]["repo"] = url
    assert "credentials_in_url" in codes(kiss)
    kiss["system_part"][0]["repo"] = "https://h/ok.git"
    kiss["main_repo"]["url"] = url
    assert "credentials_in_url" in codes(kiss)


@pytest.mark.parametrize("url", ["ssh://git@host/x.git", "git@host:team/x.git", "https://host/path@x.git"])
def test_r_safe_005_ordinary_urls_stay_valid(kiss, codes, url):
    kiss["system_part"][0]["repo"] = url
    assert codes(kiss) == set()


@pytest.mark.parametrize("path", ["../../etc/passwd", "/etc/passwd", "a/../b", "C:\\x", "a\\..\\b"])
def test_r_safe_005_configuration_paths_must_stay_inside_the_main_repo(kiss, codes, path):
    kiss["system_part"][0]["configuration"] = [path]
    assert "unsafe_path" in codes(kiss)


def test_r_safe_005_configuration_paths_with_spaces_are_allowed(kiss, codes):
    kiss["system_part"][0]["configuration"] = ["config/my file.properties"]
    assert codes(kiss) == set()


def test_r_safe_005_add_part_rejects_unsafe_values_and_keeps_the_file(run_cli, kiss_dir):
    before = (kiss_dir / "model.toml").read_bytes()
    code, out = run_cli(
        "add-part",
        "--dir",
        kiss_dir,
        "--name",
        "p1",
        "--type",
        "application",
        "--origin",
        "third-party",
        "--repo",
        "https://user:pw@h/x.git",
    )
    assert code == 1 and "credentials_in_url" in {e["code"] for e in out["errors"]}
    assert (kiss_dir / "model.toml").read_bytes() == before


def test_r_safe_005_init_rejects_unsafe_values_and_writes_nothing(run_cli, tmp_path):
    target = tmp_path / "kiss-model"
    target.mkdir()
    code, _ = run_cli(
        "init", "--dir", target, "--main-repo", MAIN_REPO_URL, "--candidate", "x; touch /tmp/pwned"
    )
    assert code == 1
    assert list(target.iterdir()) == []


def test_r_safe_005_toml_writer_escapes_special_characters(kiss):
    from system_model import tomlio

    kiss["main_repo"]["url"] = 'https://h/quote"and\\backslash.git'
    assert tomlio.loads(tomlio.dumps(kiss)) == kiss


@pytest.mark.parametrize("content", [b"schema_version = [", b"\xff\xfe\x00bad"])
def test_r_cli_006_broken_model_file_gives_a_json_error(run_cli, kiss_dir, content):
    (kiss_dir / "model.toml").write_bytes(content)
    code, out = run_cli("validate", "--dir", kiss_dir)
    assert code == 1 and out["ok"] is False


def test_r_cli_006_no_traceback_reaches_the_user(kiss_dir):
    (kiss_dir / "model.toml").write_bytes(b"schema_version = [")
    result = subprocess.run(
        [sys.executable, str(CLI_SCRIPT), "deps", "--dir", str(kiss_dir)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env={**os.environ},
    )
    assert result.returncode == 1
    assert "Traceback" not in result.stderr + result.stdout


def test_r_cli_006_missing_model_file_gives_a_json_error(run_cli, tmp_path):
    empty = tmp_path / "kiss-model"
    empty.mkdir()
    code, out = run_cli("validate", "--dir", empty)
    assert code == 1 and out["ok"] is False
