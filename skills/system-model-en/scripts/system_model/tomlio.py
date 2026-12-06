"""Reading and deterministic writing of model.toml text."""

import json
import tomllib

PART_KEYS = ("name", "type", "origin", "repo", "update_bot", "provides", "consumes", "configuration")


def loads(text):
    return tomllib.loads(text)


def _string(value):
    return json.dumps(value, ensure_ascii=False)


def _strings(values):
    return "[" + ", ".join(_string(v) for v in values) + "]"


def _consumes(entries):
    rows = [f"{{ part = {_string(e['part'])}, kind = {_string(e['kind'])} }}" for e in entries]
    if len(rows) <= 1:
        return "[" + "".join(rows) + "]"
    return "[\n" + "".join(f"  {row},\n" for row in rows) + "]"


def _part_lines(part):
    unknown = set(part) - set(PART_KEYS)
    if unknown:
        raise ValueError(f"unknown System-Part keys: {sorted(unknown)}")
    lines = ["[[system_part]]"]
    for key in PART_KEYS:
        if key in ("provides", "consumes"):
            value = part.get(key, [])
        elif key == "configuration":
            value = part.get(key, [])
            if not value:
                continue
        elif key in part:
            value = part[key]
        else:
            continue
        if key == "consumes":
            lines.append(f"{key} = {_consumes(value)}")
        elif isinstance(value, list):
            lines.append(f"{key} = {_strings(value)}")
        else:
            lines.append(f"{key} = {_string(value)}")
    return lines


def dumps(data):
    main_repo = data["main_repo"]
    lines = [
        f"schema_version = {data['schema_version']}",
        f"system = {_string(data['system'])}",
        "",
        "[main_repo]",
        f"url = {_string(main_repo['url'])}",
        f"production = {_string(main_repo['production'])}",
        f"candidate = {_string(main_repo['candidate'])}",
    ]
    for part in data.get("system_part", []):
        lines.append("")
        lines.extend(_part_lines(part))
    return "\n".join(lines) + "\n"
