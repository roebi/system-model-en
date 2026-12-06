"""Finds the git repos in a parent directory (helper for Discover mode)."""

import configparser
from pathlib import Path

ORIGIN_SECTION = 'remote "origin"'
MAX_CONFIG_BYTES = 1_000_000


def _origin_url(git_path):
    config_file = git_path / "config"
    if not config_file.is_file() or config_file.stat().st_size > MAX_CONFIG_BYTES:
        return None
    parser = configparser.ConfigParser(strict=False, interpolation=None)
    try:
        parser.read_string(config_file.read_text(encoding="utf-8"))
    except (configparser.Error, UnicodeDecodeError):
        return None
    return parser.get(ORIGIN_SECTION, "url", fallback=None)


def list_repos(parent):
    parent = Path(parent)
    if not parent.is_dir():
        raise NotADirectoryError(f"'{parent}' is not a directory")
    repos = []
    for child in sorted(parent.iterdir()):
        git_path = child / ".git"
        if child.is_dir() and git_path.exists():
            repos.append({"dir": child.name, "origin_url": _origin_url(git_path)})
    return repos
