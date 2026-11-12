"""Capture reproducibility metadata for the mid-semester evidence package."""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def version(command: list[str]) -> dict[str, str]:
    executable = shutil.which(command[0])
    if not executable:
        return {"status": "NOT_FOUND", "command": " ".join(command), "output": ""}
    completed = subprocess.run(command, text=True, capture_output=True, check=False)
    return {
        "status": "FOUND" if completed.returncode == 0 else "ERROR",
        "command": " ".join(command),
        "output": (completed.stdout or completed.stderr).strip(),
    }


def git_revision(path: Path) -> str | None:
    if not (path / ".git").exists():
        return None
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=path, text=True, capture_output=True, check=False
    )
    return completed.stdout.strip() if completed.returncode == 0 else None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    project = args.project.resolve()
    packages = {}
    for package in ("pandas", "scikit-learn", "matplotlib", "joblib", "pytest"):
        try:
            packages[package] = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            packages[package] = "NOT_INSTALLED"
    opentitan = project / "external/opentitan"
    payload = {
        "captured_at_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "python": sys.version,
        "python_executable": sys.executable,
        "tools": {
            "verilator": version(["verilator", "--version"]),
            "verilator_coverage": version(["verilator_coverage", "--version"]),
            "yosys": version(["yosys", "-V"]),
        },
        "python_packages": packages,
        "project_root": str(project),
        "project_git_revision": git_revision(project),
        "opentitan_path": str(opentitan),
        "opentitan_git_revision": git_revision(opentitan),
        "scope": "Local controlled research prototype; not a production verification or certification environment.",
    }
    out = project / "rtl_cad/results/midsem/environment.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
