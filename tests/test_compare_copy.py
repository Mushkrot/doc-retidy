import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / "scripts/compare_copy.py"


class CopyComparisonTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        self.candidate = self.base / "old copy"
        self.candidate.mkdir()
        (self.candidate / "empty").mkdir()
        (self.candidate / "payload").write_bytes(b"original")
        (self.candidate / "link").symlink_to("missing-target")
        self.restored = self.base / "restored"
        shutil.copytree(self.candidate, self.restored, symlinks=True)

    def result(self, *options):
        return subprocess.run([sys.executable, str(TOOL), str(self.candidate),
                               str(self.restored), *options], capture_output=True).returncode

    def test_matching_payload_and_dangling_link(self):
        self.assertEqual(self.result(), 0)
        (self.restored / "link").unlink()
        (self.restored / "link").symlink_to("other-target")
        self.assertNotEqual(self.result(), 0)

    def test_same_size_and_changed_mode(self):
        (self.restored / "payload").write_bytes(b"modified")
        self.assertNotEqual(self.result(), 0)
        (self.restored / "payload").write_bytes(b"original")
        (self.restored / "payload").chmod((self.candidate / "payload").stat().st_mode ^ 0o100)
        self.assertNotEqual(self.result(), 0)

    def test_empty_directory_is_unique(self):
        (self.restored / "empty").rmdir()
        self.assertNotEqual(self.result(), 0)

    def test_nested_and_aliased_recovery(self):
        self.restored = self.candidate / "empty"
        self.assertNotEqual(self.result(), 0)
        self.restored = self.base / "alias"
        self.restored.symlink_to(self.candidate)
        self.assertNotEqual(self.result(), 0)

    def test_shared_inode_or_special_file_requires_review(self):
        (self.restored / "payload").unlink()
        os.link(self.candidate / "payload", self.restored / "payload")
        self.assertNotEqual(self.result(), 0)
        for path in (self.candidate, self.restored):
            (path / "payload").unlink()
            os.mkfifo(path / "payload")
        self.assertNotEqual(self.result(), 0)

    def test_git_mode_includes_ignored_files_and_rejects_nested_repositories(self):
        for root in (self.candidate, self.restored):
            subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
            (root / ".gitignore").write_text("local-note\n")
        self.assertNotEqual(self.result(), 0)
        self.assertEqual(self.result("--worktree-files"), 0)
        (self.candidate / "local-note").write_text("fixture")
        self.assertNotEqual(self.result("--worktree-files"), 0)
        (self.candidate / "local-note").unlink()
        for root in (self.candidate, self.restored):
            (root / "empty" / ".git").mkdir()
        self.assertNotEqual(self.result("--worktree-files"), 0)

    def test_git_mode_only_accepts_checkout_roots(self):
        (self.candidate / ".git").write_text("synthetic")
        (self.restored / ".git").write_text("synthetic")
        self.assertNotEqual(self.result("--worktree-files"), 0)


if __name__ == "__main__":
    unittest.main()
