"""Acceptance tests for the model requirements (R-MODEL, R-NAME, R-REPO, R-ARCH)."""
import ast
import copy
from pathlib import Path

import pytest

from conftest import ROOT, part

CORE_FILE = ROOT / "skills" / "system-model-en" / "scripts" / "system_model" / "core.py"


def test_r_name_001_toml_uses_short_attribute_names(schema):
    part_properties = schema["$defs"]["system_part"]["properties"]
    assert "type" in part_properties
    assert "origin" in part_properties
    assert "system_part_type" not in part_properties


def test_r_repo_001_system_name_comes_from_model_repo_name():
    from system_model import core

    assert core.system_name_from_dir("kiss-model") == "kiss"


def test_r_repo_001_other_directory_names_are_rejected():
    from system_model import core

    with pytest.raises(core.ModelError):
        core.system_name_from_dir("kiss")


def test_r_arch_001_core_has_no_interface_or_io_imports():
    tree = ast.parse(CORE_FILE.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])
    forbidden = {"argparse", "sys", "os", "pathlib", "subprocess", "cli", "storage", "json"}
    assert imported.isdisjoint(forbidden)


def test_r_model_001_kiss_fixture_is_valid(kiss, codes):
    assert codes(kiss) == set()


def test_r_model_001_third_party_part_needs_no_repo(kiss, codes):
    vendor = next(p for p in kiss["system_part"] if p["name"] == "kiss-vendor")
    assert "repo" not in vendor
    assert codes(kiss) == set()


def test_r_model_001_own_part_without_repo_is_invalid(kiss, codes):
    next(p for p in kiss["system_part"] if p["name"] == "kiss-app-b").pop("repo")
    assert "own_part_without_repo" in codes(kiss)


def test_r_model_001_duplicate_business_key_is_invalid(kiss, codes):
    kiss["system_part"].append(part("kiss-lib"))
    assert "duplicate_name" in codes(kiss)


def test_r_model_001_one_repo_is_one_own_part(kiss, codes):
    lib_repo = kiss["system_part"][0]["repo"]
    next(p for p in kiss["system_part"] if p["name"] == "kiss-app-b")["repo"] = lib_repo
    assert "duplicate_repo" in codes(kiss)


@pytest.mark.parametrize("extra", ["id", "version"])
def test_r_model_001_no_numeric_id_and_no_stored_version(kiss, codes, extra):
    kiss["system_part"][0][extra] = 1
    assert "schema" in codes(kiss)


def test_r_model_002_unresolved_consumes_is_invalid(kiss, codes):
    kiss["system_part"][3]["consumes"] = [{"part": "ghost", "kind": "openapi"}]
    assert "unresolved_consumes" in codes(kiss)


def test_r_model_002_consumed_kind_must_be_provided(kiss, codes):
    kiss["system_part"][3]["consumes"] = [{"part": "kiss-app-a", "kind": "mcp"}]
    assert "unresolved_consumes" in codes(kiss)


def test_r_model_002_dependencies_are_derived_by_matching(kiss):
    from system_model import core

    deps = core.derive_dependencies(kiss)
    assert deps["kiss-app-a"]["depends_on"] == ["kiss-lib", "kiss-vendor"]
    assert deps["kiss-lib"]["dependency_of"] == ["kiss-app-a", "kiss-vendor"]
    assert deps["kiss-app-b"]["dependency_of"] == []


def test_r_model_002_dependencies_are_never_stored(kiss, codes):
    kiss["system_part"][0]["depends_on"] = ["x"]
    assert "schema" in codes(kiss)


def test_r_model_003_toml_round_trip_keeps_the_data(kiss):
    from system_model import tomlio

    assert tomlio.loads(tomlio.dumps(kiss)) == kiss


@pytest.mark.parametrize(
    "field, value",
    [("type", "database"), ("origin", "borrowed"), ("name", "1bad name")],
)
def test_r_model_003_schema_rejects_bad_values(kiss, codes, field, value):
    kiss["system_part"][0][field] = value
    assert "schema" in codes(kiss)


def test_r_model_003_schema_rejects_unknown_interface_kind(kiss, codes):
    kiss["system_part"][0]["provides"] = ["telepathy"]
    assert "schema" in codes(kiss)


def test_r_model_004_update_bot_is_optional_and_informational(kiss, codes):
    lib = kiss["system_part"][0]
    lib.pop("update_bot")
    assert codes(kiss) == set()
    lib["update_bot"] = "renovate"
    assert codes(kiss) == set()


def test_r_model_006_rename_updates_every_reference(kiss, codes):
    from system_model import core

    renamed = core.rename(kiss, "kiss-lib", "kiss-core")
    names = [p["name"] for p in renamed["system_part"]]
    consumed = [c["part"] for p in renamed["system_part"] for c in p["consumes"]]
    assert "kiss-core" in names and "kiss-lib" not in names
    assert "kiss-lib" not in consumed and "kiss-core" in consumed
    assert codes(renamed) == set()


def test_r_model_006_rename_to_existing_name_fails(kiss):
    from system_model import core

    with pytest.raises(core.ModelError):
        core.rename(kiss, "kiss-lib", "kiss-app-a")


def test_r_model_006_rename_of_unknown_name_fails(kiss):
    from system_model import core

    with pytest.raises(core.ModelError):
        core.rename(kiss, "ghost", "phantom")


def test_r_model_006_rename_does_not_change_the_input(kiss):
    from system_model import core

    before = copy.deepcopy(kiss)
    core.rename(kiss, "kiss-lib", "kiss-core")
    assert kiss == before


@pytest.mark.parametrize("field", ["url", "production", "candidate"])
def test_r_model_007_to_009_main_repo_fields_are_required(kiss, codes, field):
    del kiss["main_repo"][field]
    assert "schema" in codes(kiss)


def test_r_model_010_one_interface_per_kind(kiss, codes):
    kiss["system_part"][0]["provides"] = ["file", "file"]
    assert "duplicate_interface_kind" in codes(kiss)


def test_r_model_011_configuration_is_a_list_of_paths(kiss, codes):
    kiss["system_part"][0]["configuration"] = "config/kiss-lib.properties"
    assert "schema" in codes(kiss)


def test_r_model_003_core_and_schema_agree_on_the_business_key_pattern(schema):
    from system_model import core

    assert schema["$defs"]["business_key"]["pattern"] == core.BUSINESS_KEY_PATTERN
