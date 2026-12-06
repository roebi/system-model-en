"""File access at the edge: schema and model.toml."""

import json
import os
from pathlib import Path

from system_model import tomlio

MODEL_FILE = "model.toml"
SCHEMA_FILE = "model.schema.json"


def load_schema():
    text = (Path(__file__).with_name(SCHEMA_FILE)).read_text(encoding="utf-8")
    return json.loads(text)


def model_path(directory):
    return Path(directory) / MODEL_FILE


def read_model(directory):
    data = tomlio.loads(model_path(directory).read_text(encoding="utf-8"))
    data.setdefault("system_part", [])
    return data


def write_model(directory, data):
    path = model_path(directory)
    temporary = path.with_name(MODEL_FILE + ".tmp")
    temporary.write_text(tomlio.dumps(data), encoding="utf-8")
    os.replace(temporary, path)
