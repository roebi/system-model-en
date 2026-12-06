"""Thin command line adapter over the core. Prints JSON, takes no prompts."""

import argparse
import json
from pathlib import Path

from system_model import core, repos, storage


def _directory(args):
    return Path(args.dir).resolve()


def _model_repo(args):
    """The directory for a write command. Only a <systemname>-model directory is accepted."""
    directory = _directory(args)
    core.system_name_from_dir(directory.name)
    return directory


def _load(args):
    return storage.read_model(_directory(args))


def _system_name(args):
    return {"system": core.system_name_from_dir(_directory(args).name)}


def _init(args):
    directory = _model_repo(args)
    system = core.system_name_from_dir(directory.name)
    if storage.model_path(directory).exists():
        raise core.ModelError(f"{storage.MODEL_FILE} already exists and is not overwritten")
    model = core.new_model(system, args.main_repo, args.production, args.candidate)
    errors = core.validate(model, storage.load_schema())
    if errors:
        raise core.ModelError("the model is not valid", errors)
    storage.write_model(directory, model)
    return {"created": storage.MODEL_FILE, "system": system}


def _list_repos(args):
    return {"parent": str(Path(args.parent).resolve()), "repos": repos.list_repos(args.parent)}


def _parse_consumes(text):
    part, separator, kind = text.rpartition(":")
    if not separator or not part or not kind:
        raise core.ModelError(f"'{text}' is not PART:KIND")
    return {"part": part, "kind": kind}


def _add_part(args):
    new_part = {"name": args.name, "type": args.type, "origin": args.origin}
    if args.repo:
        new_part["repo"] = args.repo
    if args.update_bot:
        new_part["update_bot"] = args.update_bot
    new_part["provides"] = list(args.provides)
    new_part["consumes"] = [_parse_consumes(text) for text in args.consumes]
    if args.configuration:
        new_part["configuration"] = list(args.configuration)
    directory = _model_repo(args)
    updated = core.add_part(storage.read_model(directory), new_part, storage.load_schema())
    storage.write_model(directory, updated)
    return {"added": args.name}


def _validate(args):
    errors = core.validate(_load(args), storage.load_schema())
    if errors:
        raise core.ModelError("the model is not valid", errors)
    return {"valid": True}


def _deps(args):
    return {"dependencies": core.derive_dependencies(_load(args))}


def _rename(args):
    directory = _model_repo(args)
    updated = core.rename(storage.read_model(directory), args.old, args.new)
    storage.write_model(directory, updated)
    return {"renamed": {"from": args.old, "to": args.new}}


def _impact(args):
    return core.impact(_load(args), args.candidate)


def _build_parser():
    parser = argparse.ArgumentParser(prog="system_model_cli.py", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name, handler, directory=True):
        sub = commands.add_parser(name)
        sub.set_defaults(handler=handler)
        if directory:
            sub.add_argument("--dir", default=".", help="the Model-Repo directory")
        return sub

    command("system-name", _system_name)
    sub = command("init", _init)
    sub.add_argument("--main-repo", required=True)
    sub.add_argument("--production", default=core.DEFAULT_PRODUCTION)
    sub.add_argument("--candidate", default=core.DEFAULT_CANDIDATE)
    sub = command("list-repos", _list_repos, directory=False)
    sub.add_argument("--parent", required=True)
    sub = command("add-part", _add_part)
    sub.add_argument("--name", required=True)
    sub.add_argument("--type", required=True)
    sub.add_argument("--origin", required=True)
    sub.add_argument("--repo")
    sub.add_argument("--update-bot")
    sub.add_argument("--provides", action="append", default=[])
    sub.add_argument("--consumes", action="append", default=[], help="PART:KIND")
    sub.add_argument("--configuration", action="append", default=[])
    command("validate", _validate)
    command("deps", _deps)
    sub = command("rename", _rename)
    sub.add_argument("--old", required=True)
    sub.add_argument("--new", required=True)
    sub = command("impact", _impact)
    sub.add_argument("--candidate", action="append", default=[], help="NAME or NAME=VERSION")
    return parser


def _print(payload):
    print(json.dumps(payload, indent=2))


def main(argv):
    try:
        args = _build_parser().parse_args(argv)
    except SystemExit as exit_request:
        return int(exit_request.code or 0)
    try:
        _print({"ok": True, **args.handler(args)})
    except core.ModelError as error:
        _print({"ok": False, "errors": error.errors})
        return 1
    except OSError as error:
        _print({"ok": False, "errors": [{"code": "io", "message": str(error)}]})
        return 1
    return 0
