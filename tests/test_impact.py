"""Acceptance tests for the impact calculator (R-IMPACT)."""

import pytest


@pytest.fixture
def impact(kiss):
    from system_model import core

    def _impact(*candidates):
        return core.impact(kiss, list(candidates))

    return _impact


def branches(result):
    return [combo["branch"] for combo in result["combinations"]]


def test_r_impact_001_two_candidates_list_all_combinations(impact):
    result = impact("kiss-lib", "kiss-app-a")
    parts = [combo["candidate_parts"] for combo in result["combinations"]]
    assert parts == [["kiss-lib"], ["kiss-app-a"], ["kiss-lib", "kiss-app-a"]]


def test_r_impact_002_combination_names_parts_that_become_productive(impact):
    result = impact("kiss-lib", "kiss-app-a")
    changes = [combo["productive_change_on_success"] for combo in result["combinations"]]
    assert changes == [["kiss-lib"], ["kiss-app-a"], ["kiss-lib", "kiss-app-a"]]


def test_r_impact_003_combination_is_a_main_repo_feature_branch(impact):
    result = impact("kiss-lib", "kiss-app-a")
    assert branches(result) == [
        "feature/candidate-kiss-lib",
        "feature/candidate-kiss-app-a",
        "feature/candidate-kiss-lib+kiss-app-a",
    ]
    assert {combo["merge_into"] for combo in result["combinations"]} == {"main"}


def test_r_impact_004_consumers_of_a_library_are_rebuilt_and_retested(impact):
    retest = impact("kiss-lib")["combinations"][0]["retest"]
    assert {(r["part"], r["action"]) for r in retest} == {
        ("kiss-vendor", "rebuild_and_retest"),
        ("kiss-app-a", "rebuild_and_retest"),
    }


def test_r_impact_004_consumers_of_other_types_are_retested(impact):
    retest = impact("kiss-app-a")["combinations"][0]["retest"]
    assert [(r["part"], r["action"]) for r in retest] == [("kiss-app-b", "retest")]


def test_r_impact_004_a_candidate_consumer_is_not_listed_for_retest(impact):
    both = impact("kiss-lib", "kiss-app-a")["combinations"][2]["retest"]
    assert "kiss-app-a" not in {r["part"] for r in both}


def test_r_impact_005_version_label_is_echoed(impact):
    result = impact("kiss-lib=2.0.0")
    assert result["versions"] == {"kiss-lib": "2.0.0"}
    assert result["combinations"][0]["candidate_parts"] == ["kiss-lib"]


def test_r_impact_005_candidate_without_version_has_no_label(impact):
    assert impact("kiss-lib")["versions"] == {"kiss-lib": None}


def test_r_impact_005_unknown_candidate_fails(kiss):
    from system_model import core

    with pytest.raises(core.ModelError):
        core.impact(kiss, ["ghost"])


@pytest.mark.parametrize("names", [[], ["kiss-lib", "kiss-app-a", "kiss-app-b"]])
def test_r_impact_006_needs_one_or_two_candidates(kiss, names):
    from system_model import core

    with pytest.raises(core.ModelError):
        core.impact(kiss, names)


def test_r_impact_006_one_candidate_gives_one_combination(impact):
    assert len(impact("kiss-lib")["combinations"]) == 1


def test_r_impact_006_pattern_without_star_is_extended(kiss):
    from system_model import core

    kiss["main_repo"]["candidate"] = "feature/candidate"
    result = core.impact(kiss, ["kiss-lib"])
    assert branches(result) == ["feature/candidate-kiss-lib"]


def test_r_impact_007_only_direct_consumers_are_listed(impact):
    retest = impact("kiss-lib")["combinations"][0]["retest"]
    assert "kiss-app-b" not in {r["part"] for r in retest}
