#!/usr/bin/env python3
"""Capture exact text originals; verify or materialize recovery copies. No live edits."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
import unicodedata
from datetime import datetime, timezone


TEXT_SUFFIXES = {".md", ".markdown", ".txt"}
RESERVED = {".git", ".codex", ".agents"}


class ArchiveError(Exception):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative(value):
    path = PurePosixPath(value)
    if (not value or "\\" in value or ":" in value or path.is_absolute() or
            any(ord(c) < 32 for c in value) or
            any(p in {"", ".", ".."} for p in value.split("/")) or
            any(unicodedata.normalize("NFKC", p).casefold() in RESERVED for p in path.parts)):
        raise ArchiveError(f"Unsafe project-relative path: {value!r}")
    return path


def scoped(root, value):
    rel = relative(value)
    path = root
    for part in rel.parts:
        parent = path
        path = path / part
        try:
            entry = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(entry.st_mode):
            raise ArchiveError(f"Symlinks are not supported: {value}")
        # The mounted filesystem may recognize aliases that Unicode folding misses.
        for name in RESERVED:
            try:
                protected = (parent / name).lstat()
            except FileNotFoundError:
                continue
            if os.path.samestat(entry, protected):
                raise ArchiveError(f"Path refers to protected project metadata: {value!r}")
    if not path.resolve().is_relative_to(root):
        raise ArchiveError(f"Path escapes project: {value}")
    return path


def read_regular(path):
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ArchiveError(f"Not a regular file: {path.name}")
    data = path.read_bytes()
    after = path.lstat()
    fields = ("st_ino", "st_size", "st_mtime_ns", "st_mode")
    if any(getattr(before, f) != getattr(after, f) for f in fields):
        raise ArchiveError(f"File changed while reading: {path.name}")
    return data, stat.S_IMODE(before.st_mode)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def make_batch(destination, writer):
    if destination.exists() or destination.is_symlink():
        raise ArchiveError("Destination already exists; choose an unused directory")
    if not destination.parent.is_dir():
        raise ArchiveError("Destination parent must exist")
    temporary = Path(tempfile.mkdtemp(prefix=".doc-retidy-", dir=destination.parent))
    try:
        result = writer(temporary)
        # Refuse a destination created during preparation. No overwrite is intended.
        if destination.exists() or destination.is_symlink():
            raise ArchiveError("Destination appeared during preparation")
        temporary.rename(destination)
        return result
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)


def capture(root, archive, files, allow_empty=False):
    destination = scoped(root, archive)
    if (not files and not allow_empty) or len(set(files)) != len(files):
        raise ArchiveError("Provide a nonempty list of distinct files")
    entries = []
    objects = {}
    for name in files:
        source = scoped(root, name)
        if source.is_relative_to(destination):
            raise ArchiveError("Cannot capture a file inside the destination archive")
        if source.suffix.lower() not in TEXT_SUFFIXES:
            raise ArchiveError(f"Unsupported text document: {name}")
        data, mode = read_regular(source)
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ArchiveError(f"Not UTF-8: {name}") from exc
        if b"\x00" in data:
            raise ArchiveError(f"Binary content: {name}")
        sha = digest(data)
        obj = f"originals/{sha}.txt"
        objects[obj] = data
        entries.append({"path": name, "object": obj, "sha256": sha,
                        "bytes": len(data), "mode": mode})

    def write(folder):
        (folder / "originals").mkdir()
        for obj, data in objects.items():
            target = folder / obj
            target.write_bytes(data)
            target.chmod(0o600)
        manifest = {"version": 1 if entries else 2, "captured_at": datetime.now(timezone.utc).isoformat(),
                    "entries": entries}
        write_json(folder / "manifest.json", manifest)
        lines = ["# Historical originals", "",
                 "Exact snapshots, not current instructions. Paths in manifest.json",
                 "give the original project-relative base for historical links.", "",
                 "Add topic, status and successor pointers to the project's archive navigation.", ""]
        for entry in entries:
            label = entry["path"].replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")
            lines.append(f"- [{label}]({entry['object']})")
        (folder / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        # Verify the batch before publishing its directory and detect changed sources.
        check_manifest(folder)
        for entry in entries:
            if digest(read_regular(scoped(root, entry["path"]))[0]) != entry["sha256"]:
                raise ArchiveError(f"Source changed before capture completed: {entry['path']}")
        return {"status": "captured", "files": len(entries), "objects": len(objects),
                "archive": archive}

    return make_batch(destination, write)


def check_manifest(folder):
    manifest_path = scoped(folder, "manifest.json")
    try:
        manifest = json.loads(read_regular(manifest_path)[0])
    except (ValueError, UnicodeDecodeError) as exc:
        raise ArchiveError("Invalid manifest JSON") from exc
    if not isinstance(manifest, dict) or manifest.get("version") not in (1, 2):
        raise ArchiveError("Unsupported manifest version")
    entries = manifest.get("entries")
    if not isinstance(entries, list) or (not entries and manifest["version"] == 1):
        raise ArchiveError("Manifest must contain entries")
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ArchiveError("Invalid manifest entry")
        name, sha = entry.get("path"), entry.get("sha256")
        if not isinstance(name, str):
            raise ArchiveError("Invalid source path")
        relative(name)
        if name in seen or PurePosixPath(name).suffix.lower() not in TEXT_SUFFIXES:
            raise ArchiveError("Duplicate or unsupported source path")
        seen.add(name)
        if not isinstance(sha, str) or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            raise ArchiveError("Invalid SHA-256")
        if entry.get("object") != f"originals/{sha}.txt":
            raise ArchiveError("Invalid archive object path")
        if type(entry.get("bytes")) is not int or entry["bytes"] < 0:
            raise ArchiveError("Invalid byte count")
        if type(entry.get("mode")) is not int or not 0 <= entry["mode"] <= 0o777:
            raise ArchiveError("Unsupported file mode")
        data, _ = read_regular(scoped(folder, entry["object"]))
        if len(data) != entry["bytes"] or digest(data) != sha:
            raise ArchiveError(f"Archive integrity failed: {name}")
    return entries


def verify(root, archive):
    entries = check_manifest(scoped(root, archive))
    return {"status": "verified", "files": len(entries), "archive": archive}


def compare(root, archive):
    entries = check_manifest(scoped(root, archive))
    drift = []
    for entry in entries:
        path = scoped(root, entry["path"])
        if not path.exists():
            drift.append({"path": entry["path"], "status": "missing"})
        else:
            data, mode = read_regular(path)
            if digest(data) != entry["sha256"] or mode != entry["mode"]:
                drift.append({"path": entry["path"], "status": "changed"})
    return {"status": "drift" if drift else "unchanged", "drift": drift,
            "files": len(entries)}


def restore_copy(root, archive, output):
    folder = scoped(root, archive)
    entries = check_manifest(folder)
    destination = Path(output).absolute()
    if destination.is_symlink() or destination.exists():
        raise ArchiveError("Recovery output must be a new directory")
    # An external recovery directory is supported, with the same metadata guard.
    base = root if destination.is_relative_to(root) else Path(destination.anchor)
    destination = scoped(base, destination.relative_to(base).as_posix())
    if any(parent.samefile(folder) for parent in destination.parents if parent.exists()):
        raise ArchiveError("Recovery output cannot be inside the archive")

    def write(target):
        for entry in entries:
            path = scoped(target, entry["path"])
            path.parent.mkdir(parents=True, exist_ok=True)
            data = read_regular(scoped(folder, entry["object"]))[0]
            if digest(data) != entry["sha256"]:
                raise ArchiveError("Archive changed during recovery")
            path.write_bytes(data)
            path.chmod(entry["mode"])
        # Keep the marker outside all original paths; do not overwrite an original.
        marker = target / ".doc-retidy-recovery.json"
        write_json(marker, {"status": "recovery evidence, not an active project",
                            "archive": archive, "files": len(entries)})
        return {"status": "recovery_copy_created", "files": len(entries)}

    return make_batch(destination, write)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("capture", "verify", "compare", "restore-copy"))
    parser.add_argument("--root", required=True)
    parser.add_argument("--archive", required=True)
    parser.add_argument("--files", nargs="+")
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        root = Path(args.root).resolve(strict=True)
        if not root.is_dir():
            raise ArchiveError("Project root must be a directory")
        if args.command == "capture":
            result = capture(root, args.archive, args.files)
        elif args.command == "verify":
            result = verify(root, args.archive)
        elif args.command == "compare":
            result = compare(root, args.archive)
        else:
            if not args.output:
                raise ArchiveError("restore-copy requires --output")
            result = restore_copy(root, args.archive, args.output)
        print(json.dumps(result, ensure_ascii=False))
        return 2 if result["status"] == "drift" else 0
    except (ArchiveError, OSError, TypeError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
