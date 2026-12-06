"""Acceptance tests for the CLI (R-CLI, R-USE, R-INPUT-004)."""

import subprocess
import sys

import pytest

from conftest import CLI_SCRIPT, MAIN_REPO_URL, ROOT


@pytest.fixture
def empty_model_repo(tmp_path):
    target = tmp_path / "kiss-model"
    target.mkdir()
    return target


def init(run_cli, target):
    return run_cli("init", "--dir", target, "--main-repo", MAIN_REPO_URL)


def test_r_use_001_first_run_starts_in_an_empty_model_repo(run_cli, empty_model_repo):
    code, out = init(run_cli, empty_model_repo)
    assert code == 0 and out["ok"] is True
    assert run_cli("validate", "--dir", empty_model_repo)[0] == 0


def test_r_use_001_later_runs_extend_the_existing_model(run_cli, empty_model_repo):
    init(run_cli, empty_model_repo)
    code, _ = run_cli(
        "add-part",
        "--dir",
        empty_model_repo,
        "--name",
        "kiss-lib",
        "--type",
        "library",
        "--origin",
        "own",
        "--repo",
        "https://git.example.org/kiss/kiss-lib.git",
        "--provides",
        "file",
    )
    assert code == 0
    _, deps = run_cli("deps", "--dir", empty_model_repo)
    assert "kiss-lib" in deps["dependencies"]


def test_r_use_002_system_name_is_derived_from_the_directory(run_cli, kiss_dir):
    code, out = run_cli("system-name", "--dir", kiss_dir)
    assert (code, out["system"]) == (0, "kiss")


def test_r_use_002_wrong_directory_name_is_reported_and_nothing_is_written(run_cli, tmp_path):
    wrong = tmp_path / "kiss"
    wrong.mkdir()
    code, out = init(run_cli, wrong)
    assert code == 1 and out["ok"] is False
    assert list(wrong.iterdir()) == []


def test_r_use_003_cli_takes_no_prompts(kiss_dir):
    result = subprocess.run(
        [sys.executable, str(CLI_SCRIPT), "validate", "--dir", str(kiss_dir)],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0
    scripts = (ROOT / "skills" / "system-model-en" / "scripts").rglob("*.py")
    assert not any("input(" in path.read_text(encoding="utf-8") for path in scripts)


def test_r_cli_001_commands_answer_with_json_and_exit_codes(run_cli, kiss_dir):
    assert run_cli("validate", "--dir", kiss_dir)[0] == 0
    assert run_cli("deps", "--dir", kiss_dir)[1]["ok"] is True
    assert run_cli("impact", "--dir", kiss_dir, "--candidate", "kiss-lib=2.0.0")[1]["ok"] is True
    assert run_cli("rename", "--dir", kiss_dir, "--old", "kiss-lib", "--new", "kiss-core")[0] == 0


def test_r_cli_001_negative_result_exits_with_1(run_cli, kiss_dir):
    code, out = run_cli("impact", "--dir", kiss_dir, "--candidate", "ghost")
    assert code == 1 and out["ok"] is False


def test_r_cli_001_usage_error_exits_with_2(run_cli):
    assert run_cli("no-such-command")[0] == 2


def test_r_cli_002_model_file_is_model_toml_and_deterministic(run_cli, tmp_path):
    contents = []
    for name in ("a", "b"):
        target = tmp_path / name / "kiss-model"
        target.mkdir(parents=True)
        init(run_cli, target)
        contents.append((target / "model.toml").read_bytes())
    assert contents[0] == contents[1]


def test_r_cli_002_written_file_reads_back_equal(run_cli, kiss_dir, kiss):
    from system_model import storage

    run_cli("rename", "--dir", kiss_dir, "--old", "kiss-lib", "--new", "kiss-lib")
    code, _ = run_cli("rename", "--dir", kiss_dir, "--old", "kiss-lib", "--new", "kiss-core")
    assert code == 0
    data = storage.read_model(kiss_dir)
    assert data["system_part"][0]["name"] == "kiss-core"


def test_r_cli_003_add_part_accepts_unresolved_consumes_and_validate_reports_it(run_cli, empty_model_repo):
    init(run_cli, empty_model_repo)
    code, _ = run_cli(
        "add-part",
        "--dir",
        empty_model_repo,
        "--name",
        "kiss-app-a",
        "--type",
        "application",
        "--origin",
        "own",
        "--repo",
        "https://git.example.org/kiss/kiss-app-a.git",
        "--consumes",
        "kiss-vendor:openapi",
    )
    assert code == 0
    code, out = run_cli("validate", "--dir", empty_model_repo)
    assert code == 1
    assert "unresolved_consumes" in {e["code"] for e in out["errors"]}


def test_r_cli_003_add_part_rejects_part_local_errors_and_keeps_the_file(run_cli, kiss_dir):
    before = (kiss_dir / "model.toml").read_bytes()
    code, out = run_cli(
        "add-part", "--dir", kiss_dir, "--name", "kiss-lib", "--type", "library", "--origin", "own"
    )
    assert code == 1 and out["ok"] is False
    assert (kiss_dir / "model.toml").read_bytes() == before


def test_r_cli_004_init_uses_the_documented_defaults(run_cli, empty_model_repo):
    from system_model import storage

    init(run_cli, empty_model_repo)
    data = storage.read_model(empty_model_repo)
    assert data["system"] == "kiss"
    assert data["main_repo"] == {
        "url": MAIN_REPO_URL,
        "production": "main",
        "candidate": "feature/candidate-*",
    }
    assert data["system_part"] == []


def test_r_cli_004_init_never_overwrites_an_existing_model(run_cli, kiss_dir):
    before = (kiss_dir / "model.toml").read_bytes()
    code, _ = init(run_cli, kiss_dir)
    assert code == 1
    assert (kiss_dir / "model.toml").read_bytes() == before


def test_r_cli_005_and_r_input_004_list_repos_reads_sibling_directories(run_cli, tmp_path):
    repo_a = tmp_path / "app-a" / ".git"
    repo_a.mkdir(parents=True)
    (repo_a / "config").write_text(
        '[remote "origin"]\n\turl = https://git.example.org/kiss/app-a.git\n', encoding="utf-8"
    )
    (tmp_path / "app-b" / ".git").mkdir(parents=True)
    (tmp_path / "not-a-repo").mkdir()
    (tmp_path / "notes.txt").write_text("x", encoding="utf-8")
    code, out = run_cli("list-repos", "--parent", tmp_path)
    assert code == 0
    assert out["repos"] == [
        {"dir": "app-a", "origin_url": "https://git.example.org/kiss/app-a.git"},
        {"dir": "app-b", "origin_url": None},
    ]


def test_r_cli_005_missing_parent_is_a_negative_result(run_cli, tmp_path):
    code, out = run_cli("list-repos", "--parent", tmp_path / "missing")
    assert code == 1 and out["ok"] is False
