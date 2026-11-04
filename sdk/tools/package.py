#!/usr/bin/env python3
"""Build the standalone Playground source ZIP using only Python's standard library."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
METADATA = json.loads((ROOT / "sdk.json").read_text(encoding="utf-8"))
DEFAULT_NAME = "pwks2-playground-v%s.zip" % METADATA["sdk_version"]
DIRECTORIES = ("docs", "api", "examples", "sdcard", "lib", "tools", "tests")
ROOT_FILES = ("README.md", ".gitignore", "sdk.json")
OPTIONAL_ROOT_FILES = ("README.en.md",)
EXCLUDED = {".git", ".venv", "venv", "__pycache__", "dist", ".pytest_cache"}


def sources(root):
    """Allow only the independent project; do not follow symlinks or pack build output."""
    paths = []
    for name in ROOT_FILES + OPTIONAL_ROOT_FILES + DIRECTORIES:
        source = root / name
        if source.is_symlink():
            raise ValueError("Package source must not contain symlinks: " + name)
        if not source.exists():
            if name in OPTIONAL_ROOT_FILES:
                continue
            raise ValueError("Missing package source: " + name)
        candidates = source.rglob("*") if source.is_dir() else (source,)
        for path in candidates:
            relative = path.relative_to(root)
            if any(part in EXCLUDED for part in relative.parts):
                continue
            if path.is_symlink():
                raise ValueError("Package source must not contain symlinks: " + str(relative))
            if path.is_file() and path.suffix.lower() not in {".pyc", ".mpy", ".zip", ".bak"}:
                paths.append(path)
    return sorted(paths, key=lambda path: path.relative_to(root).as_posix())


def package(output, *, root=ROOT):
    root = Path(root).resolve()
    output = Path(output).absolute()
    if output.is_symlink():
        raise ValueError("ZIP output must not be a symlink")
    output = output.resolve()
    if output.suffix.lower() != ".zip":
        raise ValueError("Output must have a .zip extension")
    for name in DIRECTORIES:
        source = root / name
        if output == source or source in output.parents:
            raise ValueError("Output must be outside packaged source directories")
    checksum = output.with_suffix(output.suffix + ".sha256")
    if checksum.is_symlink():
        raise ValueError("Checksum output must not be a symlink")
    paths = sources(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in paths:
            # Fixed timestamps, permissions and ordering make identical sources reproducible.
            entry = zipfile.ZipInfo("playground/" + path.relative_to(root).as_posix())
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, path.read_bytes(), compresslevel=9)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    checksum.write_text(digest + "  " + output.name + "\n", encoding="utf-8")
    return len(paths), digest


def check(output, *, root=ROOT):
    """Read-only verification of an existing release against current sources."""
    root, output = Path(root).resolve(), Path(output).resolve()
    paths = sources(root)
    expected = {"playground/" + path.relative_to(root).as_posix(): path for path in paths}
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError("Archive file list differs from current sources")
        if archive.testzip() is not None:
            raise ValueError("Archive CRC check failed")
        for name, path in expected.items():
            if archive.read(name) != path.read_bytes():
                raise ValueError("Archive differs from current source: " + name)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    recorded = output.with_suffix(output.suffix + ".sha256").read_text(encoding="utf-8").split()
    if recorded != [digest, output.name]:
        raise ValueError("Archive checksum differs")
    return len(paths), digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / DEFAULT_NAME)
    parser.add_argument("--check", action="store_true", help="Verify an existing ZIP and checksum against current sources without writes")
    args = parser.parse_args()
    try:
        count, digest = check(args.output) if args.check else package(args.output)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.exit(1, str(exc) + "\n")
    print("ZIP: %s (%d files)" % (args.output, count))
    print("SHA256: " + digest)


if __name__ == "__main__":
    main()
