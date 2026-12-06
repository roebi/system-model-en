"""Pure core of system-model-en: no file, process or interface access."""

import copy
import re

from jsonschema import Draft202012Validator

BUSINESS_KEY_PATTERN = r"^[A-Za-z][A-Za-z0-9._-]*$"
MODEL_DIR_PATTERN = r"^([A-Za-z][A-Za-z0-9_-]*)-model$"
DEFAULT_PRODUCTION = "main"
DEFAULT_CANDIDATE = "feature/candidate-*"
LIBRARY = "library"
URL_USERINFO = re.compile(r"^([A-Za-z][A-Za-z0-9+.-]*)://([^/?#]*)@")
WEB_SCHEMES = ("http", "https", "ftp", "ftps")


class ModelError(Exception):
    """A request the model cannot satisfy. Carries the individual errors."""

    def __init__(self, message, errors=None):
        super().__init__(message)
        self.errors = errors or [{"code": "error", "message": message}]


def _error(code, message, where=""):
    return {"code": code, "message": message, "where": where}


def _parts(data):
    return data.get("system_part", [])


def system_name_from_dir(dirname):
    match = re.fullmatch(MODEL_DIR_PATTERN, dirname)
    if not match:
        raise ModelError(f"directory name '{dirname}' does not follow the template <systemname>-model")
    return match.group(1)


def new_model(system, main_repo_url, production=DEFAULT_PRODUCTION, candidate=DEFAULT_CANDIDATE):
    return {
        "schema_version": 1,
        "system": system,
        "main_repo": {"url": main_repo_url, "production": production, "candidate": candidate},
        "system_part": [],
    }


def _schema_errors(data, schema):
    found = Draft202012Validator(schema).iter_errors(data)
    errors = [
        _error("schema", error.message, "/".join(str(p) for p in error.absolute_path)) for error in found
    ]
    return sorted(errors, key=lambda e: (e["where"], e["message"]))


def _duplicates(items):
    seen, duplicates = set(), []
    for item in items:
        if item in seen and item not in duplicates:
            duplicates.append(item)
        seen.add(item)
    return duplicates


def _has_credentials(url):
    match = URL_USERINFO.match(url)
    if not match:
        return False
    scheme, userinfo = match.group(1).lower(), match.group(2)
    return scheme in WEB_SCHEMES or ":" in userinfo


def _is_unsafe_path(path):
    segments = re.split(r"[/\\]", path)
    absolute = path.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", path)
    return bool(absolute) or ".." in segments


def _value_errors(data):
    urls = [("main_repo", data["main_repo"]["url"])]
    urls += [(p["name"], p["repo"]) for p in _parts(data) if "repo" in p]
    errors = [
        _error("credentials_in_url", f"the URL of '{where}' contains credentials", where)
        for where, url in urls
        if _has_credentials(url)
    ]
    for p in _parts(data):
        for path in p.get("configuration", []):
            if _is_unsafe_path(path):
                message = f"configuration path '{path}' of '{p['name']}' leaves the Main-Repo"
                errors.append(_error("unsafe_path", message, p["name"]))
    return errors


def _local_rule_errors(data):
    parts = _parts(data)
    errors = _value_errors(data)
    for name in _duplicates(p["name"] for p in parts):
        errors.append(_error("duplicate_name", f"business key '{name}' is used twice", name))
    own = [p for p in parts if p["origin"] == "own"]
    for p in own:
        if "repo" not in p:
            errors.append(_error("own_part_without_repo", f"own part '{p['name']}' has no repo", p["name"]))
    for repo in _duplicates(p["repo"] for p in own if "repo" in p):
        errors.append(_error("duplicate_repo", f"repo '{repo}' belongs to more than one own part", repo))
    for p in parts:
        for kind in _duplicates(p.get("provides", [])):
            errors.append(
                _error("duplicate_interface_kind", f"'{p['name']}' provides '{kind}' twice", p["name"])
            )
    return errors


def _unresolved_errors(data):
    provided = {p["name"]: set(p.get("provides", [])) for p in _parts(data)}
    errors = []
    for p in _parts(data):
        for entry in p.get("consumes", []):
            if entry["kind"] not in provided.get(entry["part"], set()):
                message = (
                    f"'{p['name']}' consumes '{entry['kind']}' from '{entry['part']}', "
                    "which does not provide it"
                )
                errors.append(_error("unresolved_consumes", message, p["name"]))
    return errors


def validate(data, schema):
    """Return the list of errors. An empty list means the model is valid."""
    errors = _schema_errors(data, schema)
    if errors:
        return errors
    return _local_rule_errors(data) + _unresolved_errors(data)


def derive_dependencies(data):
    """Derive dependsOn and dependencyOf by matching provides and consumes."""
    names = [p["name"] for p in _parts(data)]
    provided = {p["name"]: set(p.get("provides", [])) for p in _parts(data)}
    result = {name: {"depends_on": set(), "dependency_of": set()} for name in names}
    for p in _parts(data):
        for entry in p.get("consumes", []):
            if entry["kind"] in provided.get(entry["part"], set()):
                result[p["name"]]["depends_on"].add(entry["part"])
                result[entry["part"]]["dependency_of"].add(p["name"])
    return {name: {key: sorted(values) for key, values in views.items()} for name, views in result.items()}


def rename(data, old, new):
    """Rename a business key and every reference to it, or fail."""
    if not re.fullmatch(BUSINESS_KEY_PATTERN, new):
        raise ModelError(f"'{new}' is not a valid business key")
    names = [p["name"] for p in _parts(data)]
    if old not in names:
        raise ModelError(f"unknown System-Part '{old}'")
    if new in names and new != old:
        raise ModelError(f"business key '{new}' already exists")
    result = copy.deepcopy(data)
    for p in _parts(result):
        if p["name"] == old:
            p["name"] = new
        for entry in p.get("consumes", []):
            if entry["part"] == old:
                entry["part"] = new
    return result


def add_part(data, new_part, schema):
    """Add a System-Part after checking the rules that concern the part itself."""
    result = copy.deepcopy(data)
    result.setdefault("system_part", []).append({"provides": [], "consumes": [], **copy.deepcopy(new_part)})
    errors = _schema_errors(result, schema)
    if not errors:
        errors = _local_rule_errors(result)
    if errors:
        raise ModelError("the System-Part is not valid", errors)
    return result


def _split_candidate(text):
    name, separator, version = text.partition("=")
    return name, (version if separator else None)


def _branch_name(pattern, names):
    suffix = "+".join(names)
    return pattern.replace("*", suffix) if "*" in pattern else f"{pattern}-{suffix}"


def _combinations(names):
    if len(names) == 1:
        return [list(names)]
    return [[names[0]], [names[1]], list(names)]


def _retest(data, combo, dependencies):
    types = {p["name"]: p["type"] for p in _parts(data)}
    found = {}
    for candidate in combo:
        for consumer in dependencies[candidate]["dependency_of"]:
            if consumer in combo:
                continue
            entry = found.setdefault(consumer, {"part": consumer, "action": "retest", "because": []})
            entry["because"].append(candidate)
            if types[candidate] == LIBRARY:
                entry["action"] = "rebuild_and_retest"
    return [found[name] for name in sorted(found)]


def impact(data, candidates):
    """List the combinations to test for one or two candidate System-Parts."""
    if not 1 <= len(candidates) <= 2:
        raise ModelError("give one or two candidates")
    split = [_split_candidate(text) for text in candidates]
    names = [name for name, _ in split]
    known = {p["name"] for p in _parts(data)}
    for name in names:
        if name not in known:
            raise ModelError(f"unknown System-Part '{name}'")
    if len(set(names)) != len(names):
        raise ModelError("the candidates must be different System-Parts")
    dependencies = derive_dependencies(data)
    main_repo = data["main_repo"]
    combinations = [
        {
            "branch": _branch_name(main_repo["candidate"], combo),
            "candidate_parts": combo,
            "productive_change_on_success": list(combo),
            "merge_into": main_repo["production"],
            "retest": _retest(data, combo, dependencies),
        }
        for combo in _combinations(names)
    ]
    return {"candidates": names, "versions": dict(split), "combinations": combinations}
