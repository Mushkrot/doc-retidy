#!/usr/bin/env python3
"""Install a new doc-retidy copy; refuse to replace an existing installation."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import sys


FILES = ("SKILL.md", "agents/openai.yaml", "references/reconciliation.md",
         "references/preservation.md", "references/verification.md",
         "references/working-copies.md", "scripts/compare_copy.py",
         "scripts/archive.py", "scripts/batch.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-dir", type=Path, help="Explicit active skills directory")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent.parent
    base = args.skills_dir or (Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")) / "skills")
    destination = base.expanduser().resolve() / "doc-retidy"
    base = destination.parent
    base.mkdir(parents=True, exist_ok=True)
    if destination.exists() or destination.is_symlink():
        print("Existing installation preserved; review and update it explicitly.", file=sys.stderr)
        return 1
    for name in FILES:
        if not (source / name).is_file():
            print(f"Missing source: {name}", file=sys.stderr)
            return 1
    destination.mkdir(mode=0o700)
    for name in FILES:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, target)
        if hashlib.sha256(target.read_bytes()).digest() != hashlib.sha256((source / name).read_bytes()).digest():
            raise RuntimeError(f"Installation verification failed: {name}")
    print(f"Installed and byte-verified {len(FILES)} files: {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
