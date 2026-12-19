#!/usr/bin/env python3
"""Remove verification scratch directories. Keep proof artifacts."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
ARTIFACTS = SKILL_DIR / "artifacts"


def main() -> int:
    removed = []
    tmp = Path(tempfile.gettempdir())
    for path in tmp.glob("sentry-verify-*"):
        if path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
            removed.append(str(path))
    print(f"removed {len(removed)} scratch directories")
    print(f"kept artifacts in {ARTIFACTS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
