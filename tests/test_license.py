"""Acceptance tests for the license requirements (R-LIC)."""

from conftest import ROOT, SKILL_DIR

MIT_PERMISSION = "Permission is hereby granted, free of charge, to any person obtaining a copy"
CC_NAME = "CC BY-NC-SA 4.0"
CC_LINK = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
COPYRIGHT = "Copyright (c) 2026 roebi"
FRONTMATTER_LICENSE = "license: CC BY-NC-SA 4.0 for SKILL.md, MIT for scripts/ (see LICENSE.txt)"


def read(path):
    return path.read_text(encoding="utf-8")


def test_r_lic_001_code_is_mit():
    text = read(ROOT / "LICENSE")
    assert text.startswith("MIT License")
    assert MIT_PERMISSION in text
    assert 'THE SOFTWARE IS PROVIDED "AS IS"' in text


def test_r_lic_002_skill_content_is_cc_by_nc_sa():
    text = read(SKILL_DIR / "LICENSE.txt")
    assert CC_NAME in text and CC_LINK in text
    assert "SKILL.md" in text


def test_r_lic_003_root_license_names_the_copyright_holder():
    assert COPYRIGHT in read(ROOT / "LICENSE")


def test_r_lic_004_skill_folder_carries_both_notices():
    text = read(SKILL_DIR / "LICENSE.txt")
    assert CC_NAME in text and CC_LINK in text
    assert "MIT License" in text and MIT_PERMISSION in text
    assert COPYRIGHT in text
    assert "scripts/" in text


def test_r_lic_005_frontmatter_names_both_licenses():
    lines = read(SKILL_DIR / "SKILL.md").split("---", 2)[1].splitlines()
    assert FRONTMATTER_LICENSE in lines


def test_r_lic_006_readme_has_the_license_section():
    text = read(ROOT / "README.md")
    assert "## License" in text
    assert "Skills: CC BY-NC-SA 4.0 | Code: MIT" in text
