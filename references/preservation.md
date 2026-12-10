# Preserve originals and make history retrievable

Read before replacing existing content. Archive only identified material from the
authorized project. Do not include secrets, raw customer data, hidden session
stores, entire repositories or unrelated archives. If selected documentation has
sensitive content, keep its access boundary and avoid copying it to a broader or
public location; leave the affected item unchanged if a safe destination is absent.

## Apply a declared batch

Stage full proposed UTF-8 text outside the ordinary reading route. The JSON proposal
names the task intent, relevant input hashes, allowed target purposes, and all
replacements and creates. Include navigation edits, reports and rewritten historical
views; optional wording changes are not necessary navigation repairs.

```json
{
  "intent": "Tidy current publication guidance and preserve completed history",
  "inputs": {
    "README.md": "<current SHA-256>",
    "docs/AUDIT.md": "<current SHA-256>",
    ".codex/config.toml": "<current SHA-256 of an explicitly selected safe dependency>"
  },
  "targets": {
    "docs/AUDIT.md": "Keep current constraints on the working route",
    "docs/history.md": "Make the relocated investigation searchable"
  },
  "changes": [
    {"path": "docs/AUDIT.md", "reason": "Separate completed evidence from current constraints",
     "text": "<complete proposed UTF-8 document>"},
    {"path": "docs/history.md", "op": "create", "expected_absent": true, "mode": 420,
     "reason": "Navigable historical view with source and successor links",
     "text": "<complete proposed UTF-8 document>"}
  ]
}
```

`replace` is the default operation and requires a watched input hash. `create`
requires `expected_absent: true`, an explicit integer mode (`420` is octal `0644`),
and no input entry for that path. Create uses exclusive publication; it cannot
overwrite a file, directory or symlink. Parent directories must already exist.
Only `.md`, `.markdown` and `.txt` targets are writable. Traversal, symlinks and
`.git`, `.codex` or `.agents` components are forbidden, including alternate
capitalization and filesystem aliases. The check also applies to archive and
recovery destinations and to undo.

Watch relevant in-scope documents and source dependencies. Exactly
`.codex/config.toml` and `.codex/hooks.json` are allowed as explicit **read-only**
hash dependencies; the helper neither archives their contents nor writes them.
Use these only when they are safe dependencies without secret material; do not
select credential-bearing files, hidden session stores or unrelated configuration.
This is a narrow path exception, not permission to scan a hidden directory. Other
reserved paths remain rejected. Config audit and documentation do not authorize
removal of hooks, MCP connections or runtime settings.

```sh
python3 /path/to/doc-retidy/scripts/batch.py apply --root /path/to/project \
  --proposal /private/staging/proposal.json --archive docs/archive/tidy-YYYY-MM-DD
python3 /path/to/doc-retidy/scripts/batch.py check --root /path/to/project \
  --receipt docs/archive/tidy-YYYY-MM-DD/receipt.json \
  --intent "Tidy current publication guidance and preserve completed history"
```

`apply` validates all inputs and operations, stages every payload in its actual
parent as a writeability/space preflight, and archives every replaced original
before the first document write. It preserves replacement modes and records create
modes/digests. Temporary staging files are cleaned on ordinary failure. A no-op
creates no staging files, archive, receipt or report. A genuine apply requires an
unused archive directory. The generated index links successors, and v2 receipts
record final watched hashes, policy fingerprint, membership and recovery digest.

A batch is **not** a multi-file transaction. Preflight reduces avoidable failures;
concurrent drift, I/O errors or process interruption can still leave a partial
batch. Before live writes, `recovery.json` records all operations, before/after
hashes and modes, and staged file identities; `incomplete.json` records progress.
Use the recovery preview below even if progress was interrupted before updating
that marker. Do not infer completion from `applied` alone. No success receipt is
promised on failure. A process kill can also leave hidden staging files; inspect
only that batch's identified leftovers rather than deleting files by a broad glob.

## Bounded membership and stable replay

When new documents could change a repeated audit's conclusion, add `membership`
to the proposal. Each scope is a visible directory, finite depth (0–8), selected
text suffixes, explicit excluded descendant paths and the observed sorted paths:

```json
{
  "membership": [{
    "directory": "docs", "depth": 2,
    "suffixes": [".md", ".txt"], "exclude": ["docs/archive"],
    "paths": ["docs/AUDIT.md", "docs/DECISION.md"]
  }]
}
```

Generate the list without writes using `batch.py inventory --root /path/to/project
--scope /private/staging/scope.json`; the scope file has the fields above except
`paths`. Review its stdout and include the object in the proposal. A scope's path
list is checked before writing and after application, with declared creates added
to the expected membership. `check` detects new or missing matching paths.

The root scope `"."` supports top-level files only (`depth: 0`); name deeper
folders separately. Hidden entries are skipped without recursion; symlinks and
nested repositories require explicit exclusion. At most 32 scopes and 10,000
visited entries per scope are allowed. Exclude generated archive paths. A broader
inventory is not a search of the entire disk. Membership records **names**, not
contents: include relevant member contents separately in `inputs`. Nonmatching
suffixes, files below the depth bound and excluded paths are outside this evidence.

`check` performs no writes. `UNCHANGED` means declared intent, watched inputs,
archive/navigation, policy and declared membership match. Without membership it
covers only listed inputs. It does not establish semantic completeness or that the
requested history relocation occurred. Report `NO_CHANGE` only when the original
outcome was verified and no required work remains. An omission needs another unused
batch under the same intent and affected checks; do not edit earlier receipts to
hide it. `STALE` (exit 2) identifies drift, not permission to overwrite it. Errors
exit 1. No hash or membership result substitutes for the checks in
[verification.md](verification.md).

## Guarded undo and legacy recovery

For “go back one step” or “undo the last two changes”, use the existing project
archive index, receipts and recovery records. One step is one applied document
batch. Match intent, paths, capture time and the current working state. If scope
is ambiguous (for example, two independent cleanups or a mixed legacy batch),
show which files each choice would change and ask. A rollback of instructions
excludes unrelated batches, working trees and runtime configuration. Hold an
interrupted or unclear sequence for inspection. For a clear request, preview
the entire selection and then execute it. Report what was restored and verify
the affected instruction or reader decision. Keep later edits on conflict.

For two completed batches add `--previous OLDER_ARCHIVE` to both commands
below, with the newer archive passed to `--archive`. This checks both batches
before the first live write. If the most recent batch was already undone and
the owner asks to go back one more step, pass the same pair. For shared files
the writer checks that the newer batch replaced the exact file from the older
batch. Older releases can lack that evidence. On refusal, offer a recovery
copy for comparison and let the owner decide about a selective merge.

Originals live only in the existing per-batch archive. An undo can add
one small identity record per affected archive so a later
undo recognizes the restored files. Reuse these records. Do not snapshot the
settings tree, add backup siblings to active documents, or prune searchable
history to meet a count.

Preview first; it is read-only and checks the whole batch before any restoration:

```sh
python3 /path/to/doc-retidy/scripts/batch.py undo --root /path/to/project \
  --archive docs/archive/tidy-YYYY-MM-DD
python3 /path/to/doc-retidy/scripts/batch.py undo --root /path/to/project \
  --archive docs/archive/tidy-YYYY-MM-DD --execute
```

Undo restores existing targets only when their current bytes/modes match a recorded
state. V2 also requires the staged identity (device, inode and mtime) for files still
in the applied state. It removes a created target only when its digest, mode and
identity still match this batch's own file. An absent created target or an already
restored original is skipped. Drift anywhere blocks the initial undo before writes;
merge the affected document explicitly instead of forcing rollback. Each pending
path is checked again just before mutation. Undo is also sequential: an I/O failure
or concurrent edit can interrupt it. Re-run the preview; already restored paths are
recognized. Archives and receipts are retained as evidence. A completed undo makes
the old success receipt stale; it does not erase history.

Recovery does **not** require the current skill-policy hash. Existing v1 manifests
and successful v1 receipts remain supported: verify/restore-copy always work, and
v1 live undo uses archived originals plus receipt after hashes/modes. V1 lacks file
identity evidence. A partial v1 batch has no recorded after hashes, so the helper
cannot safely infer live undo: restore a copy and merge the intended originals.
A policy update may correctly make old `check` report `STALE` without disabling
recovery. Never modify a legacy receipt to manufacture compatibility.

This is a guarded local writer, not a hostile-filesystem sandbox or a power-loss
transaction. It does not lock out other tools or eliminate the narrow interval
between a filesystem check and replacement/unlink. Avoid concurrent writers; stop
on detected drift. It cannot judge semantic authorization or identify secret
contents automatically. File identity guards intentionally reject copied/moved
v2 batches for live undo when ownership cannot be established; restore-copy remains
available for a deliberate comparison and merge.

## Exact archives and historical retrieval

```sh
python3 /path/to/doc-retidy/scripts/archive.py capture --root /path/to/project \
  --archive docs/archive/tidy-YYYY-MM-DD --files AGENTS.md PROJECT_STATUS.md
python3 /path/to/doc-retidy/scripts/archive.py verify --root /path/to/project \
  --archive docs/archive/tidy-YYYY-MM-DD
python3 /path/to/doc-retidy/scripts/archive.py compare --root /path/to/project \
  --archive docs/archive/tidy-YYYY-MM-DD
python3 /path/to/doc-retidy/scripts/archive.py restore-copy --root /path/to/project \
  --archive docs/archive/tidy-YYYY-MM-DD --output /new/recovery-directory
```

`archive.py` never edits live documents. Its manifests retain source paths,
SHA-256, sizes, modes and capture time. Originals are exact
`originals/<sha256>.txt` objects, so copied instruction filenames do not activate.
Replacement/mixed batches keep manifest v1; create-only batches use v2 with no
original entries. `verify` checks integrity; `compare` reports original-source
drift (exit 2), expected after deliberate edits. Restore-copy requires a new
output directory and does not overwrite user work. Recovered AGENTS.md/SKILL.md
filenames are evidence: do not enter the recovery copy as an active project or
execute historical commands.

Raw snapshots are immutable even when their relative links need the original
source base in the manifest. A navigable historical view can adjust links but must
point back to exact originals; declare that view as a batch target. Preserve topic,
status, source and successor pointers. Check active links, archive navigation and
rewritten views, separating existing failures from new ones. Include history in
search when relevant without making every ordinary task read it. No fixed snapshot
or report is needed when the audit finds no justified change.
