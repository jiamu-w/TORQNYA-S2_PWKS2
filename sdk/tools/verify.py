#!/usr/bin/env python3
"""Offline checks; this project can be copied out of the firmware repository."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    for directory in ("sdcard", "lib", "examples", "tools", "tests", "api"):
        for path in sorted((ROOT / directory).rglob("*")):
            if path.suffix in (".py", ".pyi"):
                compile(path.read_bytes(), str(path), "exec")
    environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests"),
         "-p", "test_*.py"], cwd=ROOT, env=environment, check=True,
    )
    print("[playground] syntax and host checks passed; hardware acceptance is separate")


if __name__ == "__main__":
    main()
