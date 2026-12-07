#!/usr/bin/env python3
"""Compare two separate directory payloads before cleaning up a project copy."""

import argparse
import os
from pathlib import Path
import stat
import subprocess
import sys


class ComparisonError(Exception):
    pass


def checkout_root(path):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(path), "rev-parse", "--show-toplevel"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    marker = path / ".git"
    return (result.returncode == 0 and result.stdout == os.fsencode(path) + b"\n"
            and not marker.is_symlink() and (marker.is_file() or marker.is_dir()))


def identity(st):
    return st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_ctime_ns, st.st_mtime_ns


def same_contents(a, b, left_stat, right_stat):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(a, flags), "rb") as left, os.fdopen(os.open(b, flags), "rb") as right:
        for stream, original in ((left, left_stat), (right, right_stat)):
            if identity(os.fstat(stream.fileno())) != identity(original):
                raise ComparisonError("File changed before comparison")
        while True:
            block = left.read(1024 * 1024)
            if block != right.read(1024 * 1024):
                return False
            if not block:
                return True


def compare(candidate, restored, worktree_files=False):
    if candidate.is_symlink() or restored.is_symlink():
        raise ComparisonError("Expected directory roots, found a symbolic link")
    candidate, restored = candidate.resolve(strict=True), restored.resolve(strict=True)
    if (not candidate.is_dir() or not restored.is_dir() or candidate.is_relative_to(restored)
            or restored.is_relative_to(candidate) or candidate.samefile(restored)):
        raise ComparisonError("Expected two separate, non-overlapping directory roots")
    if worktree_files and not all(checkout_root(p) for p in (candidate, restored)):
        raise ComparisonError("--worktree-files needs two verified checkout roots")
    devices = candidate.stat().st_dev, restored.stat().st_dev

    def visit(relative):
        a, b = candidate / relative, restored / relative
        sa, sb = a.lstat(), b.lstat()
        if (sa.st_dev, sb.st_dev) != devices or (relative.parts and (a.is_mount() or b.is_mount())):
            raise ComparisonError(f"Mounted path requires separate review: {str(relative)!r}")
        if os.path.samestat(sa, sb):
            raise ComparisonError(f"Shared filesystem object: {str(relative)!r}")
        if sa.st_mode != sb.st_mode:
            raise ComparisonError(f"Different type or permissions: {str(relative)!r}")
        if stat.S_ISDIR(sa.st_mode):
            names, other_names = {p.name for p in a.iterdir()}, {p.name for p in b.iterdir()}
            if ".git" in names | other_names:
                if relative.parts or not worktree_files:
                    raise ComparisonError(f"Git metadata needs separate review: {str(relative)!r}")
                names.discard(".git")
                other_names.discard(".git")
            if names != other_names:
                raise ComparisonError(f"Different directory entries: {str(relative)!r}")
            for name in sorted(names):
                visit(relative / name)
        elif stat.S_ISLNK(sa.st_mode):
            if os.readlink(a) != os.readlink(b):
                raise ComparisonError(f"Different symlink targets: {str(relative)!r}")
        elif stat.S_ISREG(sa.st_mode):
            if sa.st_size != sb.st_size or not same_contents(a, b, sa, sb):
                raise ComparisonError(f"Different file contents: {str(relative)!r}")
        else:
            raise ComparisonError(f"Special file needs separate review: {str(relative)!r}")
        if identity(sa) != identity(a.lstat()) or identity(sb) != identity(b.lstat()):
            raise ComparisonError(f"Path changed during comparison: {str(relative)!r}")

    visit(Path())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("restored", type=Path)
    parser.add_argument("--worktree-files", action="store_true",
                        help="Compare checkout payloads, omitting only the root .git entries")
    args = parser.parse_args()
    try:
        compare(args.candidate, args.restored, args.worktree_files)
    except (ComparisonError, OSError, RuntimeError) as exc:
        print(f"Comparison incomplete or different: {exc}", file=sys.stderr)
        return 1
    print("Payload matches (entries, modes, regular file bytes, symlink targets).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
