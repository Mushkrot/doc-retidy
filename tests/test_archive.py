import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "archive.py"
spec = importlib.util.spec_from_file_location("archive", SCRIPT)
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "docs").mkdir()
        (self.root / "archives").mkdir()
        self.original = "# Current\r\nRequired rule: retain audit records — preserve the original text.\r\n".encode()
        (self.root / "AGENTS.md").write_bytes(self.original)
        (self.root / "docs" / "Notes [old].md").write_bytes(self.original)

    def tearDown(self):
        self.temp.cleanup()

    def capture(self, files=None):
        return archive.capture(self.root, "archives/batch", files or ["AGENTS.md"])

    def manifest(self):
        return self.root / "archives/batch/manifest.json"

    def test_roundtrip_exact_bytes_and_permissions_without_live_overwrite(self):
        (self.root / "AGENTS.md").chmod(0o640)
        self.capture()
        (self.root / "AGENTS.md").write_text("new user work")
        out = self.root / "recovery"
        archive.restore_copy(self.root, "archives/batch", out)
        self.assertEqual((out / "AGENTS.md").read_bytes(), self.original)
        self.assertEqual((out / "AGENTS.md").stat().st_mode & 0o777, 0o640)
        self.assertEqual((self.root / "AGENTS.md").read_text(), "new user work")

    def test_deduplicates_bytes_but_retains_each_source(self):
        result = self.capture(["AGENTS.md", "docs/Notes [old].md"])
        self.assertEqual(result["files"], 2)
        self.assertEqual(result["objects"], 1)
        self.assertEqual(archive.verify(self.root, "archives/batch")["files"], 2)

    def test_compare_detects_uncommitted_change_and_missing_file(self):
        self.capture(["AGENTS.md", "docs/Notes [old].md"])
        self.assertEqual(archive.compare(self.root, "archives/batch")["status"], "unchanged")
        (self.root / "AGENTS.md").write_text("another agent changed this")
        (self.root / "docs/Notes [old].md").unlink()
        self.assertEqual([x["status"] for x in archive.compare(self.root, "archives/batch")["drift"]],
                         ["changed", "missing"])

    def test_archive_integrity_independent_of_current_document(self):
        self.capture()
        (self.root / "AGENTS.md").write_text("intentional tidy edit")
        self.assertEqual(archive.verify(self.root, "archives/batch")["status"], "verified")

    def test_repeated_capture_cannot_overwrite_archive(self):
        self.capture()
        before = self.manifest().read_bytes()
        with self.assertRaises(archive.ArchiveError):
            self.capture()
        self.assertEqual(before, self.manifest().read_bytes())

    def test_does_not_overwrite_existing_recovery_directory(self):
        self.capture()
        out = self.root / "recovery"
        out.mkdir()
        (out / "valuable.txt").write_text("keep")
        with self.assertRaises(archive.ArchiveError):
            archive.restore_copy(self.root, "archives/batch", out)
        self.assertEqual((out / "valuable.txt").read_text(), "keep")

    def test_rejects_escape_absolute_and_reserved_paths(self):
        for path in ("../outside.md", "/tmp/outside.md", ".git/config.txt", "docs/../AGENTS.md", "docs\\a.md"):
            with self.subTest(path=path), self.assertRaises(archive.ArchiveError):
                self.capture([path])
        self.assertFalse((self.root / "archives/batch").exists())

    def test_rejects_symlink_sources(self):
        (self.root / "link.md").symlink_to(self.root / "AGENTS.md")
        with self.assertRaises(archive.ArchiveError):
            self.capture(["link.md"])

    def test_protected_components_in_archive_destinations(self):
        for name in (".Git", ".CODEX", ".aGeNtS", "．git"):
            with self.subTest(name=name), self.assertRaises(archive.ArchiveError):
                archive.capture(self.root, f"docs/{name}", ["AGENTS.md"])
        self.assertEqual([p.name for p in (self.root / "docs").iterdir()], ["Notes [old].md"])

    def test_filesystem_identity_of_protected_entry(self):
        protected = self.root / "docs/.git"
        protected.touch()
        os.link(protected, self.root / "docs/alias.txt")
        with self.assertRaisesRegex(archive.ArchiveError, "protected"):
            archive.scoped(self.root, "docs/alias.txt")
        self.assertEqual(archive.scoped(self.root, "docs/Git notes.md"), self.root / "docs/Git notes.md")

    def test_restore_protects_destinations_inside_and_outside_project(self):
        self.capture()
        with tempfile.TemporaryDirectory() as other:
            external = Path(other).resolve()
            for parent in (self.root, external):
                with self.subTest(parent=parent), self.assertRaises(archive.ArchiveError):
                    archive.restore_copy(self.root, "archives/batch", parent / ".AgEnTs")
                self.assertFalse((parent / ".AgEnTs").exists())
            archive.restore_copy(self.root, "archives/batch", external / "Recovery")
            self.assertEqual((external / "Recovery/AGENTS.md").read_bytes(), self.original)

    def test_rejects_symlink_archive_parent(self):
        (self.root / "linked").symlink_to(self.root / "archives", target_is_directory=True)
        with self.assertRaises(archive.ArchiveError):
            archive.capture(self.root, "linked/batch", ["AGENTS.md"])

    def test_tampered_original_is_detected(self):
        self.capture()
        obj = next((self.root / "archives/batch/originals").iterdir())
        obj.write_text("corrupt")
        with self.assertRaises(archive.ArchiveError):
            archive.verify(self.root, "archives/batch")

    def test_tampered_manifest_cannot_escape_restore_directory(self):
        self.capture()
        manifest = json.loads(self.manifest().read_text())
        manifest["entries"][0]["path"] = "../outside.md"
        self.manifest().write_text(json.dumps(manifest))
        with self.assertRaises(archive.ArchiveError):
            archive.restore_copy(self.root, "archives/batch", self.root / "recovery")
        self.assertFalse((self.root / "recovery").exists())

    def test_symlink_archive_object_is_rejected(self):
        self.capture()
        obj = next((self.root / "archives/batch/originals").iterdir())
        obj.unlink()
        obj.symlink_to(self.root / "AGENTS.md")
        with self.assertRaises(archive.ArchiveError):
            archive.verify(self.root, "archives/batch")

    def test_non_utf8_and_binary_input_cannot_create_archive(self):
        for data in (b"\xff", b"title\x00payload"):
            (self.root / "bad.md").write_bytes(data)
            with self.assertRaises(archive.ArchiveError):
                self.capture(["AGENTS.md", "bad.md"])
            self.assertFalse((self.root / "archives/batch").exists())

    def test_read_failure_keeps_original_and_leaves_no_published_batch(self):
        with self.assertRaises(FileNotFoundError):
            self.capture(["AGENTS.md", "missing.md"])
        self.assertEqual((self.root / "AGENTS.md").read_bytes(), self.original)
        self.assertFalse((self.root / "archives/batch").exists())

    def test_failed_write_cleans_staging_and_keeps_sources(self):
        with patch.object(archive, "write_json", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.capture()
        self.assertEqual(list((self.root / "archives").iterdir()), [])
        self.assertEqual((self.root / "AGENTS.md").read_bytes(), self.original)

    def test_capture_never_places_instruction_filename_in_archive(self):
        self.capture()
        files = [x.name for x in (self.root / "archives/batch").rglob("*") if x.is_file()]
        self.assertNotIn("AGENTS.md", files)
        self.assertNotIn("SKILL.md", files)

    def test_cli_drift_exit_code_and_bounded_output(self):
        self.capture()
        changed = "A new user paragraph that must not be echoed as file contents"
        (self.root / "AGENTS.md").write_text(changed)
        result = subprocess.run([sys.executable, str(SCRIPT), "compare", "--root", str(self.root),
                                 "--archive", "archives/batch"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "drift")
        self.assertNotIn(changed, result.stdout)
        self.assertLess(len(result.stdout), 512)


class InstallationTests(unittest.TestCase):
    def test_install_is_exact_and_preserves_existing_installation(self):
        source = SCRIPT.parents[1]
        with tempfile.TemporaryDirectory() as temp:
            cmd = [sys.executable, str(source / "scripts/install.py"), "--skills-dir", temp]
            first = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            installed = Path(temp) / "doc-retidy"
            for relative in ("SKILL.md", "agents/openai.yaml", "scripts/archive.py",
                             "references/reconciliation.md", "references/preservation.md", "scripts/batch.py",
                             "references/working-copies.md", "scripts/compare_copy.py"):
                self.assertEqual((source / relative).read_bytes(), (installed / relative).read_bytes())
            (installed / "SKILL.md").write_text("user customization")
            second = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual((installed / "SKILL.md").read_text(), "user customization")


if __name__ == "__main__":
    unittest.main()
