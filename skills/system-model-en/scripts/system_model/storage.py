"""File access at the edge: schema and model.toml."""

import json
import os
import tempfile
import tomllib
from pathlib import Path

from system_model import tomlio
from system_model.core import ModelError

MODEL_FILE = "model.toml"
SCHEMA_FILE = "model.schema.json"


def load_schema():
    text = (Path(__file__).with_name(SCHEMA_FILE)).read_text(encoding="utf-8")
    return json.loads(text)


def model_path(directory):
    return Path(directory) / MODEL_FILE


def read_model(directory):
    try:
        data = tomlio.loads(model_path(directory).read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ModelError(f"{MODEL_FILE} cannot be read: {error}") from error
    data.setdefault("system_part", [])
    return data


def write_model(directory, data):
    """Write through a random temp file and replace the target, never write through a link."""
    path = model_path(directory)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".model-", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(tomlio.dumps(data))
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
