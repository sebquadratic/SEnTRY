#!/usr/bin/env python3
"""Read-only check that this checkout can run SEnTRY verification."""

from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
REQUIRED_PATHS = (
    ROOT / "scripts" / "run_monitor.py",
    ROOT / "scripts" / "modules" / "prompt_injection.py",
    ROOT / "scripts" / "modules" / "money_laundering.py",
    ROOT / "scripts" / "modules" / "transaction_anomaly.py",
    ROOT / "scripts" / "utils" / "scoring.py",
    ROOT / "Frontend" / "public" / "data",
)
REQUIRED_MODULES = ("numpy", "torch", "sklearn", "pandas")


def main() -> int:
    checks = []

    def record(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail})

    record("python", sys.version_info >= (3, 11), sys.version.split()[0])
    for path in REQUIRED_PATHS:
        record(f"path:{path.relative_to(ROOT)}", path.exists(), str(path))

    sys.path.insert(0, str(ROOT))
    for module_name in REQUIRED_MODULES:
        try:
            importlib.import_module(module_name)
            record(f"import:{module_name}", True, "imported")
        except Exception as exc:
            record(f"import:{module_name}", False, str(exc))

    try:
        from scripts.modules.prompt_injection import PromptInjectionDetector
        from scripts.utils.scoring import score_to_label

        PromptInjectionDetector()
        record("import:pipeline", score_to_label(0) == "Clean", "pipeline imports succeeded")
    except Exception as exc:
        record("import:pipeline", False, str(exc))

    ok = all(item["ok"] for item in checks)
    report = {"ok": ok, "root": str(ROOT), "checks": checks}
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
