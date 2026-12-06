"""Entry point of the system-model-en command line helper."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from system_model.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
