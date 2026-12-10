#!/usr/bin/env python3
"""Apply, check or undo a declared documentation batch; inventory bounded scope."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import quote

import archive


RUNTIME = ("SKILL.md", "references/preservation.md", "references/reconciliation.md",
           "references/verification.md", "scripts/archive.py", "scripts/batch.py")
READONLY_CONFIGS = {".codex/config.toml", ".codex/hooks.json"}


def policy_hash():
    root = Path(__file__).resolve().parent.parent
    h = hashlib.sha256()
    for name in RUNTIME:
        h.update(name.encode() + b"\0" + (root / name).read_bytes() + b"\0")
    return h.hexdigest()


def required_text(value):
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        raise archive.ArchiveError("Expected nonempty text")
    return value


def document(root, name):
    path = archive.scoped(root, name)
    if path.suffix.lower() not in archive.TEXT_SUFFIXES:
        raise archive.ArchiveError("Only Markdown and text documents are supported")
    return path


def watched_path(root, name):
    # Exact read-only exceptions. Never pass these through document()/write guards.
    if name in READONLY_CONFIGS:
        path = root / name
        if path.parent.is_symlink() or path.is_symlink():
            raise archive.ArchiveError("Readonly config must not traverse symlinks")
        return path
    return archive.scoped(root, name)


def fingerprint(root, name):
    data, mode = archive.read_regular(watched_path(root, name))
    return {"sha256": archive.digest(data), "mode": mode}


def state(root, name):
    try:
        return fingerprint(root, name)
    except FileNotFoundError:
        return None


def identity(path):
    value = path.lstat()
    return {"device": value.st_dev, "inode": value.st_ino, "mtime_ns": value.st_mtime_ns}


def stage_text(path, data, mode):
    if not path.parent.is_dir() or not os.access(path.parent, os.W_OK | os.X_OK):
        raise archive.ArchiveError(f"Target parent is not writable: {path.parent.name}")
    fd, temporary = tempfile.mkstemp(prefix=".doc-retidy-edit-", dir=path.parent)
    temporary = Path(temporary)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(mode)
        return temporary
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise


def atomic_text(path, data, mode):
    # Accept an already staged file so all payloads can be preflighted together.
    temporary = data if isinstance(data, Path) else stage_text(path, data, mode)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def atomic_json(path, data):
    temporary = stage_text(path, (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode(), 0o600)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def inventory(root, spec):
    """List only visible text paths in a declared directory, with finite traversal."""
    directory = spec.get("directory")
    depth = spec.get("depth", 0)
    suffixes = spec.get("suffixes", [".md", ".markdown", ".txt"])
    excludes = spec.get("exclude", [])
    if (type(depth) is not int or not 0 <= depth <= 8 or
            not isinstance(suffixes, list) or not suffixes or
            any(s not in archive.TEXT_SUFFIXES for s in suffixes) or
            not isinstance(excludes, list)):
        raise archive.ArchiveError("Invalid bounded membership scope")
    if directory == ".":
        if depth != 0:
            raise archive.ArchiveError("Root membership is top-level only; name deeper directories")
        base = root
    else:
        base = archive.scoped(root, directory)
        if any(p.startswith('.') for p in Path(directory).parts):
            raise archive.ArchiveError("Membership must not scan hidden directories")
    excluded = [archive.scoped(root, name) for name in excludes]
    if any(not p.is_relative_to(base) or p == base for p in excluded):
        raise archive.ArchiveError("Exclusions must be descendants of the scope")
    if not base.is_dir():
        raise archive.ArchiveError("Membership directory must exist")
    found, visited = [], 0

    def walk(folder, remaining):
        nonlocal visited
        # A nested repository is a separate scope, not an implicit recursion target.
        if folder != root and (folder / '.git').exists():
            raise archive.ArchiveError("Exclude nested repositories from membership")
        with os.scandir(folder) as entries:
            for entry in entries:
                visited += 1
                if visited > 10000:
                    raise archive.ArchiveError("Membership exceeds 10000 entries; narrow the scope")
                path = Path(entry.path)
                if entry.name.startswith('.') or any(path == p or path.is_relative_to(p) for p in excluded):
                    continue
                if entry.is_symlink():
                    raise archive.ArchiveError("Exclude symlinks from membership")
                if entry.is_dir(follow_symlinks=False):
                    if remaining:
                        walk(path, remaining - 1)
                elif path.suffix.lower() in suffixes:
                    if not entry.is_file(follow_symlinks=False):
                        raise archive.ArchiveError("Membership contains a non-regular document")
                    found.append(path.relative_to(root).as_posix())
    walk(base, depth)
    return sorted(found)


def memberships(root, scopes):
    if not isinstance(scopes, list) or len(scopes) > 32:
        raise archive.ArchiveError("Declare at most 32 bounded membership scopes")
    result = []
    for scope in scopes:
        paths = scope.get("paths")
        if not isinstance(paths, list) or paths != sorted(set(paths)):
            raise archive.ArchiveError("Membership paths must be a sorted distinct list")
        current = inventory(root, scope)
        if current != paths:
            raise archive.ArchiveError("Scope membership changed; re-evaluate the batch")
        result.append(dict(scope))
    return result


def scope_contains(scope, name):
    path = Path(name)
    base = Path(scope['directory'])
    if not path.is_relative_to(base) or any(p.startswith('.') for p in path.parts):
        return False
    if any(path == Path(e) or path.is_relative_to(e) for e in scope.get('exclude', [])):
        return False
    return (len(path.relative_to(base).parts) - 1 <= scope.get('depth', 0) and
            path.suffix.lower() in scope.get('suffixes', ['.md', '.markdown', '.txt']))


def apply(root, proposal, destination):
    intent = required_text(proposal.get("intent"))
    inputs, targets, changes = (proposal.get(k) for k in ("inputs", "targets", "changes"))
    if not isinstance(inputs, dict) or not isinstance(targets, dict) or not targets:
        raise archive.ArchiveError("Declare input hashes and target purposes")
    if not isinstance(changes, list):
        raise archive.ArchiveError("Declare a changes list")
    folder = archive.scoped(root, destination)
    initial = {}
    for name, expected in inputs.items():
        path = watched_path(root, name)
        if path.is_relative_to(folder):
            raise archive.ArchiveError("Inputs cannot be inside the new archive")
        initial[name] = fingerprint(root, name)
        if initial[name]["sha256"] != expected:
            raise archive.ArchiveError(f"Input changed before preparation: {name}")
    scopes = memberships(root, proposal.get('membership', []))
    for name, purpose in targets.items():
        required_text(purpose)
        path = document(root, name)
        if path == folder or path.is_relative_to(folder) or folder.is_relative_to(path):
            raise archive.ArchiveError("Targets cannot overlap the generated archive")
    prepared, seen = [], set()
    for change in changes:
        name = change.get("path")
        if name not in targets or name in seen:
            raise archive.ArchiveError("Change is undeclared or duplicated")
        seen.add(name)
        op = change.get('op', 'replace')
        reason = required_text(change.get("reason"))
        text = change.get("text")
        if not isinstance(text, str) or "\0" in text:
            raise archive.ArchiveError("Replacement must be UTF-8 text without NUL")
        data = text.encode("utf-8")
        if op == 'create':
            if change.get('expected_absent') is not True or name in initial or state(root, name) is not None:
                raise archive.ArchiveError(f"Create requires an absent, unwatched target: {name}")
            mode = change.get('mode')
            if type(mode) is not int or not 0 <= mode <= 0o777:
                raise archive.ArchiveError("Create requires a mode from 0 to 511")
            before = None
        elif op == 'replace' and name in initial:
            before = initial[name]
            mode = before['mode']
            if archive.digest(data) == before['sha256']:
                continue
        else:
            raise archive.ArchiveError("Replace requires a watched input; unknown operation")
        prepared.append({'path': name, 'op': op, 'before': before,
                         'after': {'sha256': archive.digest(data), 'mode': mode},
                         'purpose': targets[name], 'reason': reason, 'data': data})
    if any(name not in initial and name not in seen for name in targets):
        raise archive.ArchiveError("Every target needs an input hash or a create operation")
    if not prepared:
        return {"status": "NO_CHANGE", "changed": []}
    expected = dict(initial)
    after_scopes = [dict(s, paths=list(s['paths'])) for s in scopes]
    for item in prepared:
        expected[item['path']] = item['after']
        if item['op'] == 'create':
            for scope in after_scopes:
                if scope_contains(scope, item['path']):
                    scope['paths'] = sorted(set(scope['paths']) | {item['path']})
    # Archive files must be outside membership; do not hide them with implicit exclusions.
    for scope in scopes:
        if any(scope_contains(scope, (Path(destination) / ('archive' + suffix)).as_posix())
               for suffix in scope.get('suffixes', ['.md', '.markdown', '.txt'])):
            raise archive.ArchiveError("Exclude the new archive from membership")
    staged, applied = {}, []
    try:
        # Preflight every payload in its actual parent before capture or live replacement.
        for item in prepared:
            path = document(root, item['path'])
            if item['op'] == 'replace':
                item['before_identity'] = identity(path)
            staged[item['path']] = stage_text(path, item.pop('data'), item['after']['mode'])
            item['identity'] = identity(staged[item['path']])
        names = [i['path'] for i in prepared if i['op'] == 'replace']
        if names:
            archive.capture(root, destination, names)
        else:
            archive.capture(root, destination, [], allow_empty=True)
        index = folder / "INDEX.md"
        navigation = index.read_text() + "\n## Current successors and purposes\n\n"
        for item in prepared:
            name = item['path']
            successor = quote(os.path.relpath(root / name, folder), safe="/.-_")
            label = name.replace("[", "\\[").replace("]", "\\]")
            navigation += f"- [{label}]({successor}): {targets[name]}\n"
        navigation += "\n[Batch receipt](receipt.json) records the declared intent and watched inputs.\n"
        index.write_text(navigation, encoding='utf-8')
        plan = {'version': 2, 'archive': destination, 'intent': intent, 'operations': prepared}
        # Durable recovery intent and staged identities exist before the first live write.
        atomic_json(folder / 'recovery.json', plan)
        atomic_json(folder / 'incomplete.json', {'status': 'INCOMPLETE', 'applied': applied})
        try:
            if any(fingerprint(root, name) != value for name, value in initial.items()):
                raise archive.ArchiveError("Input changed after capture; re-evaluate the batch")
            memberships(root, scopes)
            if any(state(root, i['path']) != i['before'] for i in prepared):
                raise archive.ArchiveError("Target changed after preparation")
            for item in prepared:
                name = item['path']
                path = document(root, name)
                if (state(root, name) != item['before'] or
                        ('before_identity' in item and identity(path) != item['before_identity'])):
                    raise archive.ArchiveError(f"Target changed before writing: {name}")
                if item['op'] == 'create':
                    # Hard-link publication is atomic and refuses any existing destination.
                    os.link(staged[name], path)
                else:
                    atomic_text(path, staged[name], item['after']['mode'])
                applied.append(name)
                atomic_json(folder / 'incomplete.json', {'status': 'INCOMPLETE', 'applied': list(applied)})
            if any(fingerprint(root, name) != value for name, value in expected.items()):
                raise archive.ArchiveError("Watched input differs from the declared result")
            memberships(root, after_scopes)
            archive.verify(root, destination)
            receipt = {"version": 2, "intent": intent, "policy_sha256": policy_hash(),
                       "archive": destination, "inputs": expected, "membership": after_scopes,
                       "index_sha256": archive.digest(index.read_bytes()),
                       'recovery_sha256': archive.digest((folder / 'recovery.json').read_bytes()),
                       "changes": [{k: i[k] for k in ('path', 'op', 'purpose', 'reason')} for i in prepared]}
            atomic_json(folder / "receipt.json", receipt)
            (folder / 'incomplete.json').unlink()
        except (archive.ArchiveError, OSError) as exc:
            raise archive.ArchiveError("Batch incomplete; preview undo or restore-copy from the archive") from exc
    finally:
        for path in staged.values():
            path.unlink(missing_ok=True)
    return {"status": "APPLIED", "changed": applied,
            "receipt": str(Path(destination) / "receipt.json")}


def check(root, receipt_name, intent):
    path = archive.scoped(root, receipt_name)
    data = json.loads(archive.read_regular(path)[0])
    if data.get("version") not in (1, 2):
        raise archive.ArchiveError("Unsupported receipt version")
    if data.get("intent") != required_text(intent):
        return {"status": "STALE", "reason": "intent_changed"}
    if data.get("policy_sha256") != policy_hash():
        return {"status": "STALE", "reason": "policy_changed"}
    destination = data.get("archive")
    folder = archive.scoped(root, destination)
    if path != folder / "receipt.json":
        raise archive.ArchiveError("Receipt does not belong to its archive")
    if archive.scoped(folder, "incomplete.json").exists():
        raise archive.ArchiveError("Batch is incomplete; inspect it before continuing")
    archive.verify(root, destination)
    index, _ = archive.read_regular(archive.scoped(folder, "INDEX.md"))
    if archive.digest(index) != data.get("index_sha256"):
        return {"status": "STALE", "reason": "navigation_changed"}
    if data['version'] == 2:
        recovery, _ = archive.read_regular(archive.scoped(folder, 'recovery.json'))
        if archive.digest(recovery) != data.get('recovery_sha256'):
            raise archive.ArchiveError('Recovery record changed')
    inputs = data.get("inputs")
    if not isinstance(inputs, dict) or not inputs:
        raise archive.ArchiveError("Receipt must declare watched inputs")
    drift = [name for name, value in inputs.items() if state(root, name) != value]
    if drift:
        return {"status": "STALE", "reason": "inputs_changed", "paths": drift}
    for scope in data.get('membership', []):
        if inventory(root, scope) != scope['paths']:
            return {'status': 'STALE', 'reason': 'membership_changed', 'directory': scope['directory']}
    return {"status": "UNCHANGED", "watched": len(inputs)}


def validate_fingerprint(value):
    sha = value.get('sha256') if isinstance(value, dict) else None
    if (not isinstance(sha, str) or len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha)
            or type(value.get('mode')) is not int or not 0 <= value['mode'] <= 0o777):
        raise archive.ArchiveError('Invalid recovery fingerprint')


def recovery_plan(root, destination):
    folder = archive.scoped(root, destination)
    entries = {e['path']: e for e in archive.check_manifest(folder)}
    plan_path = archive.scoped(folder, 'recovery.json')
    if plan_path.exists():
        plan_bytes = archive.read_regular(plan_path)[0]
        plan = json.loads(plan_bytes)
        if plan.get('version') != 2 or plan.get('archive') != destination:
            raise archive.ArchiveError('Invalid recovery record')
        receipt_path = archive.scoped(folder, 'receipt.json')
        if receipt_path.exists():
            receipt = json.loads(archive.read_regular(receipt_path)[0])
            if receipt.get('recovery_sha256') != archive.digest(plan_bytes):
                raise archive.ArchiveError('Recovery record changed')
        operations = plan.get('operations')
    else:
        # v1 has no creates/ownership journal. A successful receipt supplies after hashes.
        receipt = json.loads(archive.read_regular(archive.scoped(folder, 'receipt.json'))[0])
        if receipt.get('version') != 1 or receipt.get('archive') != destination:
            raise archive.ArchiveError('Legacy recovery requires a v1 receipt; otherwise use restore-copy')
        operations = [{'path': c['path'], 'op': 'replace', 'after': receipt['inputs'][c['path']],
                       'before': {k: entries[c['path']][k] for k in ('sha256', 'mode')}}
                      for c in receipt['changes']]
    if not isinstance(operations, list) or not operations:
        raise archive.ArchiveError('Recovery record must contain operations')
    seen, replaced = set(), set()
    for item in operations:
        name = item['path']
        document(root, name)
        if name in seen or (root / name).is_relative_to(folder):
            raise archive.ArchiveError('Duplicate or overlapping recovery target')
        seen.add(name)
        validate_fingerprint(item['after'])
        if item['op'] == 'replace':
            replaced.add(name)
            if name not in entries or item['before'] != {k: entries[name][k] for k in ('sha256', 'mode')}:
                raise archive.ArchiveError('Recovery original does not match manifest')
        elif item['op'] != 'create' or item.get('before') is not None or name in entries:
            raise archive.ArchiveError('Invalid recovery operation')
        if plan_path.exists():
            ident = item.get('identity', {})
            if set(ident) != {'device', 'inode', 'mtime_ns'} or any(type(v) is not int for v in ident.values()):
                raise archive.ArchiveError('Missing staged file identity')
    if replaced != set(entries):
        raise archive.ArchiveError('Recovery must cover every archived target')
    return folder, entries, operations


def undo_identities(folder):
    path = archive.scoped(folder, 'undo-identities.json')
    if not path.exists():
        return {}
    journal = json.loads(archive.read_regular(path)[0])
    if journal.get('version') != 1 or not isinstance(journal.get('restored'), dict):
        raise archive.ArchiveError('Invalid undo identity record')
    return journal['restored']


def undo(root, destination, execute=False, previous=None):
    folder, entries, operations = recovery_plan(root, destination)
    sources = {name: (folder, entry) for name, entry in entries.items()}
    journals = {folder: undo_identities(folder)}
    owners = {item['path']: folder for item in operations}
    if previous is not None:
        older, older_entries, earlier = recovery_plan(root, previous)
        if older.samefile(folder):
            raise archive.ArchiveError('Choose two distinct batches')
        for batch_dir in (older, folder):
            if (not archive.scoped(batch_dir, 'receipt.json').is_file() or
                    archive.scoped(batch_dir, 'incomplete.json').exists()):
                raise archive.ArchiveError('Two-step undo requires two completed batches')
        restored = journals[folder]
        journals[older] = undo_identities(older)
        latest = {item['path']: item for item in operations}
        for item in earlier:
            name = item['path']
            owners[name] = older
            newer = latest.get(name)
            if newer is None:
                latest[name] = item
                continue
            if (not item.get('identity') or newer.get('before_identity') != item['identity']
                    or newer['before'] != item['after']):
                raise archive.ArchiveError(f'Cannot verify the handoff between batches: {name}')
            # A prior one-step undo may have restored this intermediate version.
            if (name in restored and state(root, name) == newer['before']
                    and identity(document(root, name)) == restored[name]):
                latest[name] = dict(item, identity=restored[name])
            else:
                latest[name] = dict(item, after=newer['after'], identity=newer['identity'])
        operations = list(latest.values())
        sources.update({name: (older, entry) for name, entry in older_entries.items()})
        existing = set()
        for item in operations:
            path = document(root, item['path'])
            if any(parent.samefile(batch_dir) for parent in path.parents if parent.exists()
                   for batch_dir in (older, folder)):
                raise archive.ArchiveError('Undo would modify a recovery archive')
            if path.exists():
                info = path.lstat()
                key = (info.st_dev, info.st_ino)
                if key in existing:
                    raise archive.ArchiveError('Two recovery targets refer to the same file')
                existing.add(key)
    pending = []
    for item in operations:
        current = state(root, item['path'])
        if current == item['before']:
            continue
        if current != item['after']:
            raise archive.ArchiveError(f"Recovery blocked by drift: {item['path']}")
        if 'identity' in item and identity(document(root, item['path'])) != item['identity']:
            raise archive.ArchiveError(f"Recovery blocked by changed ownership: {item['path']}")
        pending.append(item)
    if not execute:
        return {'status': 'UNDO_READY', 'restore': [i['path'] for i in pending if i['op'] == 'replace'],
                'remove': [i['path'] for i in pending if i['op'] == 'create']}
    staged, changed = {}, []
    track_restoration = {item['path'] for item in pending if 'before_identity' in item}
    try:
        for item in pending:
            path = document(root, item['path'])
            if not path.parent.is_dir() or not os.access(path.parent, os.W_OK | os.X_OK):
                raise archive.ArchiveError(f"Recovery parent is not writable: {path.parent.name}")
            if item['op'] == 'replace':
                source, entry = sources[item['path']]
                data = archive.read_regular(archive.scoped(source, entry['object']))[0]
                if archive.digest(data) != entry['sha256']:
                    raise archive.ArchiveError('Original changed during recovery')
                staged[item['path']] = stage_text(document(root, item['path']), data, entry['mode'])
        # Recheck the entire batch after preflight, then again at each write.
        def guarded(item):
            name = item['path']
            if state(root, name) != item['after'] or ('identity' in item and identity(document(root, name)) != item['identity']):
                raise archive.ArchiveError(f'Recovery blocked by drift: {name}')
        for item in pending:
            guarded(item)
        # Journal only the identities that a later undo needs, before publication.
        for batch_dir, prior in journals.items():
            records = {name: identity(staged[name]) for name in staged
                       if name in track_restoration and owners[name] == batch_dir}
            if records:
                atomic_json(archive.scoped(batch_dir, 'undo-identities.json'),
                            {'version': 1, 'restored': {**prior, **records}})
        for item in pending:
            guarded(item)
            name = item['path']
            if item['op'] == 'create':
                document(root, name).unlink()
            else:
                atomic_text(document(root, name), staged[name], item['before']['mode'])
            changed.append(name)
        if any(state(root, i['path']) != i['before'] for i in operations):
            raise archive.ArchiveError('Recovery incomplete; inspect and retry preview')
    finally:
        for path in staged.values():
            path.unlink(missing_ok=True)
    return {'status': 'UNDONE', 'changed': changed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('apply', 'check', 'undo', 'inventory'))
    parser.add_argument('--root', required=True)
    parser.add_argument('--proposal')
    parser.add_argument('--archive')
    parser.add_argument('--previous', help='Also undo this preceding completed batch')
    parser.add_argument('--receipt')
    parser.add_argument('--intent')
    parser.add_argument('--scope', help='JSON membership scope file; inventory prints it with paths')
    parser.add_argument('--execute', action='store_true', help='Apply undo; default is a read-only preview')
    args = parser.parse_args()
    try:
        if args.previous and args.command != 'undo':
            raise archive.ArchiveError('--previous applies only to undo')
        root = Path(args.root).resolve(strict=True)
        if not root.is_dir():
            raise archive.ArchiveError('Project root must be a directory')
        if args.command == 'apply':
            if not args.proposal or not args.archive:
                raise archive.ArchiveError('apply requires --proposal and --archive')
            result = apply(root, json.loads(Path(args.proposal).read_text()), args.archive)
        elif args.command == 'check':
            if not args.receipt or not args.intent:
                raise archive.ArchiveError('check requires --receipt and --intent')
            result = check(root, args.receipt, args.intent)
        elif args.command == 'undo':
            if not args.archive:
                raise archive.ArchiveError('undo requires --archive')
            result = undo(root, args.archive, args.execute, args.previous)
        else:
            if not args.scope:
                raise archive.ArchiveError('inventory requires --scope')
            spec = json.loads(Path(args.scope).read_text())
            result = dict(spec, paths=inventory(root, spec))
        print(json.dumps(result))
        return 2 if result.get('status') == 'STALE' else 0
    except (archive.ArchiveError, OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        print(json.dumps({'status': 'ERROR', 'message': str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
