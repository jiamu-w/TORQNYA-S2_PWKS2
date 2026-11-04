#!/usr/bin/env python3
"""Copy the packaged SD tree to a mounted card; never delete existing files."""
import argparse
import filecmp
import os
from pathlib import Path
import shutil
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / "sdcard"


def deploy(destination, *, overwrite=False, dry_run=False):
    destination = Path(destination).resolve(strict=True)
    if not destination.is_dir():
        raise ValueError("Destination must be the mounted SD root directory")
    if destination == SOURCE or SOURCE in destination.parents or destination in SOURCE.parents:
        raise ValueError("Destination must be outside the project SD source tree")
    pending = []
    # Preflight every path before copying. Reject symlinks into protected or
    # unrelated folders; the caller supplies the already mounted card root.
    for source in sorted(SOURCE.rglob("*")):
        if source.is_symlink():
            raise ValueError("SD source must not contain symlinks: " + str(source))
        relative = source.relative_to(SOURCE)
        if relative.parts[0] not in ("playground", "playground_data"):
            raise ValueError("Only application directories may be deployed: " + str(relative))
        if source.name == ".gitkeep" or "__pycache__" in relative.parts or source.suffix == ".pyc":
            continue
        target = destination / relative
        for part in (target, *target.parents):
            if part == destination:
                break
            if part.is_symlink():
                raise ValueError("Destination path contains a symlink: " + str(part))
        if source.is_dir():
            if target.exists() and not target.is_dir():
                raise FileExistsError("Expected directory: " + str(target))
            continue
        if target.exists():
            if not target.is_file():
                raise FileExistsError("Expected file: " + str(target))
            if filecmp.cmp(source, target, shallow=False):
                continue
            if not overwrite:
                raise FileExistsError("Existing file differs; back up before --overwrite: " + str(target))
        pending.append((source, target))
    for source, target in pending:
        print(("Would copy " if dry_run else "Copy ") + str(source.relative_to(SOURCE)))
        if dry_run:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".playground-", delete=False) as handle:
                temporary = Path(handle.name)
                with source.open("rb") as stream:
                    shutil.copyfileobj(stream, handle)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, target)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()
    return len(pending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="Mounted TF card root, e.g. /run/media/user/CARD")
    parser.add_argument("--dry-run", action="store_true", help="Inspect the copy plan without writes")
    parser.add_argument("--overwrite", action="store_true", help="Replace differing files after backing them up")
    args = parser.parse_args()
    try:
        count = deploy(args.destination, overwrite=args.overwrite, dry_run=args.dry_run)
    except (OSError, ValueError) as exc:
        parser.exit(1, str(exc) + "\n")
    print("%d file(s) %s" % (count, "planned" if args.dry_run else "copied"))


if __name__ == "__main__":
    main()
