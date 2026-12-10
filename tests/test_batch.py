import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "batch.py"
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("tidy_batch", SCRIPT)
batch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch)


class BatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "docs").mkdir()
        (self.root / "archives").mkdir()
        (self.root / "README.md").write_bytes(b"# Start\r\nRead the audit.\r\n")
        (self.root / "docs/AUDIT.md").write_text("# Audit\nOld proposal.\n")
        (self.root / "docs/DECISION.md").write_text("The proposal is withdrawn.\n")
        self.original = {n: (self.root / n).read_bytes() for n in
                         ("README.md", "docs/AUDIT.md", "docs/DECISION.md")}
        self.proposal = {
            "intent": "Reconcile the current route decision",
            "inputs": {n: batch.archive.digest(data) for n, data in self.original.items()},
            "targets": {"docs/AUDIT.md": "Correct the stale route claim"},
            "changes": [{"path": "docs/AUDIT.md", "reason": "Conflicts with the governing decision",
                         "text": "# Audit\nThe old proposal is withdrawn.\n"}],
        }
        self.receipt = "archives/batch/receipt.json"

    def tearDown(self):
        self.temp.cleanup()

    def apply(self):
        return batch.apply(self.root, self.proposal, "archives/batch")

    def test_protected_document_names_and_exact_config_watch(self):
        for name in (".Git/notes.md", "nested/.CODEX/notes.md", ".aGeNtS/notes.md"):
            with self.subTest(name=name), self.assertRaises(batch.archive.ArchiveError):
                batch.document(self.root, name)
        config = self.root / ".codex/config.toml"
        config.parent.mkdir()
        config.write_text("# Sample configuration\n")
        self.proposal["inputs"][".codex/config.toml"] = batch.archive.digest(config.read_bytes())
        self.assertEqual(self.apply()["status"], "APPLIED")
        self.assertEqual(config.read_text(), "# Sample configuration\n")

    def snapshot(self):
        return {str(p.relative_to(self.root)): (p.read_bytes(), p.stat().st_mode & 0o777)
                for p in self.root.rglob('*') if p.is_file()}

    def check(self, intent=None):
        return batch.check(self.root, self.receipt, intent or self.proposal["intent"])

    def add_history_document(self):
        path = "docs/history.md"
        self.proposal["targets"][path] = "Record the withdrawn proposal"
        self.proposal["changes"].append({
            "path": path, "op": "create", "expected_absent": True, "mode": 0o640,
            "reason": "Preserve the decision history", "text": "The proposal was withdrawn.\n",
        })
        return self.root / path

    def test_undo_restores_original_and_removes_created_history(self):
        history = self.add_history_document()
        self.apply()
        preview = batch.undo(self.root, "archives/batch")
        self.assertEqual(preview["restore"], ["docs/AUDIT.md"])
        self.assertEqual(preview["remove"], ["docs/history.md"])
        self.assertTrue(history.is_file())
        batch.undo(self.root, "archives/batch", execute=True)
        self.assertFalse(history.exists())
        self.assertEqual((self.root / "docs/AUDIT.md").read_bytes(), self.original["docs/AUDIT.md"])

    def test_undo_preserves_entire_batch_after_reader_edits_history(self):
        history = self.add_history_document()
        self.apply()
        history.write_text("A later correction.\n")
        before = self.snapshot()
        with self.assertRaises(batch.archive.ArchiveError):
            batch.undo(self.root, "archives/batch", execute=True)
        self.assertEqual(self.snapshot(), before)

    def apply_second(self, name='docs/AUDIT.md'):
        batch.apply(self.root, {
            'intent': 'Narrow the reading rule',
            'inputs': {name: batch.fingerprint(self.root, name)['sha256']},
            'targets': {name: 'Read deployment docs only for a release'},
            'changes': [{'path': name, 'reason': 'Approved trigger change', 'text': 'Release only.'}],
        }, 'archives/newer')

    def test_two_step_undo_overlapping_create_and_replace(self):
        history = self.add_history_document()
        self.apply()
        self.apply_second('docs/history.md')
        before = self.snapshot()
        args = {'previous': 'archives/batch'}
        preview = batch.undo(self.root, 'archives/newer', **args)
        self.assertEqual(preview['remove'], ['docs/history.md'])
        self.assertEqual(self.snapshot(), before)
        batch.undo(self.root, 'archives/newer', execute=True, **args)
        self.assertFalse(history.exists())
        self.assertEqual((self.root/'docs/AUDIT.md').read_bytes(), self.original['docs/AUDIT.md'])

    def test_two_separate_requests_restore_same_document(self):
        self.apply()
        self.apply_second()
        batch.undo(self.root, 'archives/newer', execute=True)
        batch.undo(self.root, 'archives/newer', execute=True, previous='archives/batch')
        self.assertEqual((self.root/'docs/AUDIT.md').read_bytes(), self.original['docs/AUDIT.md'])

    def test_earlier_drift_blocks_both_steps_before_live_edit(self):
        self.apply()
        self.apply_second('README.md')
        (self.root/'docs/AUDIT.md').write_text('Later user work')
        before = self.snapshot()
        with self.assertRaises(batch.archive.ArchiveError):
            batch.undo(self.root, 'archives/newer', execute=True, previous='archives/batch')
        self.assertEqual(self.snapshot(), before)

    def test_recreated_intermediate_blocks_combined_recovery(self):
        self.apply()
        path = self.root/'docs/AUDIT.md'
        sibling = path.with_suffix('.new')
        sibling.write_bytes(path.read_bytes())
        sibling.replace(path)
        self.apply_second()
        before = self.snapshot()
        with self.assertRaises(batch.archive.ArchiveError):
            batch.undo(self.root, 'archives/newer', execute=True, previous='archives/batch')
        self.assertEqual(self.snapshot(), before)

    def test_every_changed_file_is_archived_including_navigation(self):
        self.proposal["targets"]["README.md"] = "Repair navigation affected by this batch"
        self.proposal["changes"].append({"path": "README.md", "reason": "Fix affected pointer",
                                         "text": "# Start\nRead docs/AUDIT.md.\n"})
        self.apply()
        entries = batch.archive.check_manifest(self.root / "archives/batch")
        self.assertEqual({e['path'] for e in entries}, {"README.md", "docs/AUDIT.md"})
        for entry in entries:
            self.assertEqual((self.root / "archives/batch" / entry['object']).read_bytes(),
                             self.original[entry['path']])

    def test_undeclared_readme_edit_is_rejected_before_any_write(self):
        self.proposal["changes"].append({"path": "README.md", "reason": "Optional rewrite", "text": "new"})
        before = self.snapshot()
        with self.assertRaises(batch.archive.ArchiveError):
            self.apply()
        self.assertEqual(self.snapshot(), before)

    def test_stale_watched_input_preserves_user_change_and_makes_no_archive(self):
        (self.root / "docs/DECISION.md").write_text("New owner decision")
        before = self.snapshot()
        with self.assertRaises(batch.archive.ArchiveError):
            self.apply()
        self.assertEqual(self.snapshot(), before)

    def test_capture_failure_cannot_replace_any_document(self):
        before = self.snapshot()
        with patch.object(batch.archive, "capture", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                self.apply()
        self.assertEqual(self.snapshot(), before)

    def test_noop_apply_creates_no_archive_or_receipt(self):
        self.proposal['changes'][0]['text'] = self.original['docs/AUDIT.md'].decode()
        before = self.snapshot()
        self.assertEqual(self.apply()['status'], 'NO_CHANGE')
        self.assertEqual(self.snapshot(), before)

    def test_unchanged_check_is_read_only_and_retains_modes(self):
        (self.root / "docs/AUDIT.md").chmod(0o640)
        self.apply()
        before = self.snapshot()
        self.assertEqual(self.check()['status'], 'UNCHANGED')
        self.assertEqual(self.snapshot(), before)
        self.assertEqual((self.root / 'docs/AUDIT.md').stat().st_mode & 0o777, 0o640)

    def test_new_portability_goal_cannot_reuse_semantic_completion(self):
        self.apply()
        before = self.snapshot()
        self.assertEqual(self.check('Remove local paths for publication'),
                         {'status': 'STALE', 'reason': 'intent_changed'})
        self.assertEqual(self.snapshot(), before)

    def test_unplanned_edit_to_watched_readme_is_detected(self):
        self.apply()
        (self.root / 'README.md').write_text('Unexpected optional edit')
        self.assertEqual(self.check()['paths'], ['README.md'])

    def test_changed_or_missing_dependency_invalidates_receipt(self):
        self.apply()
        (self.root / 'docs/DECISION.md').unlink()
        self.assertEqual(self.check()['reason'], 'inputs_changed')

    def test_changed_skill_policy_invalidates_receipt(self):
        self.apply()
        with patch.object(batch, 'policy_hash', return_value='new policy'):
            self.assertEqual(self.check()['reason'], 'policy_changed')

    def test_code_can_be_a_watched_dependency_but_not_a_target(self):
        code = self.root / 'source.py'
        code.write_text('VALUE = 1\n')
        self.proposal['inputs']['source.py'] = batch.archive.digest(code.read_bytes())
        self.apply()
        code.write_text('VALUE = 2\n')
        self.assertEqual(self.check()['paths'], ['source.py'])

    def test_path_escape_and_code_targets_are_rejected_without_writes(self):
        for name in ['../outside.md', 'source.py']:
            with self.subTest(name=name):
                self.proposal['targets'][name] = 'Invalid target'
                before = self.snapshot()
                with self.assertRaises(batch.archive.ArchiveError):
                    self.apply()
                self.assertEqual(self.snapshot(), before)
                self.proposal['targets'].pop(name)

    def test_archive_corruption_or_symlinked_index_cannot_pass_check(self):
        self.apply()
        index = self.root / 'archives/batch/INDEX.md'
        index.unlink()
        index.symlink_to(self.root / 'README.md')
        with self.assertRaises(batch.archive.ArchiveError):
            self.check()

    def test_partial_write_failure_has_no_success_receipt_and_keeps_originals(self):
        self.proposal['targets']['README.md'] = 'Repair affected navigation'
        self.proposal['changes'].append({'path': 'README.md', 'reason': 'Affected link', 'text': 'new'})
        original_writer = batch.atomic_text
        calls = []

        def fail_second(path, data, mode):
            calls.append(path)
            if len(calls) == 2:
                raise OSError('replacement failed')
            original_writer(path, data, mode)

        with patch.object(batch, 'atomic_text', side_effect=fail_second):
            with self.assertRaises(batch.archive.ArchiveError):
                self.apply()
        self.assertFalse((self.root / self.receipt).exists())
        self.assertEqual(json.loads((self.root / 'archives/batch/incomplete.json').read_text())['applied'],
                         ['docs/AUDIT.md'])
        self.assertEqual(batch.archive.verify(self.root, 'archives/batch')['files'], 2)
        self.assertEqual((self.root / 'README.md').read_bytes(), self.original['README.md'])

    def test_cli_apply_and_check_report_no_contents_and_stale_exit_code(self):
        proposal = self.root / 'proposal.json'
        proposal.write_text(json.dumps(self.proposal))
        prefix = [sys.executable, str(SCRIPT)]
        first = subprocess.run(prefix + ['apply', '--root', str(self.root), '--proposal', str(proposal),
                                        '--archive', 'archives/batch'], capture_output=True, text=True)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertEqual(json.loads(first.stdout)['status'], 'APPLIED')
        second = subprocess.run(prefix + ['check', '--root', str(self.root), '--receipt', self.receipt,
                                         '--intent', self.proposal['intent']], capture_output=True, text=True)
        self.assertEqual(json.loads(second.stdout)['status'], 'UNCHANGED')
        self.assertNotIn('old proposal', second.stdout.lower())
        stale = subprocess.run(prefix + ['check', '--root', str(self.root), '--receipt', self.receipt,
                                        '--intent', 'New task'], capture_output=True, text=True)
        self.assertEqual(stale.returncode, 2)


if __name__ == '__main__':
    unittest.main()
