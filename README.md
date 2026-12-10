# Doc Retidy

Doc Retidy is a Codex skill for keeping project documentation current. It
reconciles conflicting guidance, moves completed work out of active runbooks,
and saves the original text before editing a document. A project-wide cleanup
also checks whether redundant working copies can be safely retired.

## Run Doc Retidy

Open a new Codex chat in the project after installing or updating the skill.
For a project cleanup, send just the skill name:

```text
$doc-retidy
```

The skill inspects the project before asking questions. A bare invocation
authorizes recoverable cleanup, including removal of verified, unused working
copies. You can narrow the scope in the same message:

| What you want | What to send |
| --- | --- |
| Inspect the project and report findings in chat | `$doc-retidy audit only` |
| Tidy documentation and leave working copies alone | `$doc-retidy tidy only the docs` |
| Limit edits to particular documents | `$doc-retidy tidy README.md and HANDOFF.md` |
| Restore earlier project instructions | `$doc-retidy undo the last two instruction changes` |

A completed cleanup reports which documents changed, where to find their
originals, and which decisions still need attention. For example, a runbook
can move last week’s import attempts into history while keeping a pending
verification on the active handoff.

## Review project instructions

Suppose `AGENTS.md` requires reading a release manual before every edit.
During an audit or cleanup, Doc Retidy can flag that rule, explain what a
narrower trigger would save, and identify which safeguards might be missed.
You can keep the rule, compare both versions on disposable copies, or approve
a specific change. A comparison leaves the live project alone. The skill asks
before applying a change that alters when an agent reads a manual or runs a check.

An approved instruction change and its necessary references form one batch,
separate from unrelated housekeeping. The final reply identifies the batch
and where to find its originals. Model selection, permissions, hooks and
runtime configuration remain under their own management tools.

## Review working copies

Doc Retidy checks Git worktrees and uses project records to find related
clones or temporary directories. Before retiring a copy it checks who uses
the path, accounts for local material (including ignored files), and tests
recovery from a surviving source. Running jobs and submitted tasks count as
active use. Unsent prompt drafts and suggestions are ignored.

An ordinary directory stays in place if another process could write to it or
replace its path during removal. If a checkout holds work missing from the
primary branch, Doc Retidy explains the choices, including keeping the branch
after releasing the folder when recovery is verified. Integrating changes into
the primary branch requires a separate decision. An unresolved copy can stay
in place while the rest of the cleanup proceeds. See [Working copies](references/working-copies.md).

## Recovery

In the same project, ask for the outcome you want:

```text
$doc-retidy undo the last instruction change
$doc-retidy undo the last two instruction changes
```

One step is one applied group of document edits. Doc Retidy locates the
relevant receipts, previews the affected paths, and checks both batches
before a two-step undo starts. You can also undo one step and later ask to
go back one more. If the receipts could refer to different changes, the skill
shows which files each choice would affect and asks you to choose.

Undo restores replaced documents and can remove a document created by the
selected batch. A conflicting later edit blocks automatic restoration. Older
archives may lack the file identity needed to verify two edits to the same
document. In either case, you can recover the originals into a separate folder
for comparison. If an operation is interrupted, run the preview again to see
what remains. See [Guarded undo and legacy recovery](references/preservation.md#guarded-undo-and-legacy-recovery).

The writer supports local UTF-8 Markdown and plain text. Only replaced files
need archived originals. Audits and unchanged runs create no backup, and undo
reuses the existing archives. Keep those archives under the same access
controls as the documents they contain. Document recovery covers project
instructions and other edited text. Restoring a retired checkout uses the
branch, directory or archive identified in its cleanup report.

## Install

You need Codex and Python 3.10 or later. The Python tools use the standard library.
They have been tested on macOS and Linux.

```sh
git clone https://github.com/Mushkrot/doc-retidy.git
cd doc-retidy
python3 scripts/install.py
```

To install a reviewed revision, run `git switch --detach COMMIT` before the
installer. Replace `COMMIT` with the full commit ID you reviewed. To update
a pinned checkout, run `git fetch origin`, select the next reviewed commit
the same way, and install from that checkout.

You can also download and extract the ZIP from GitHub, then run the installer from
the extracted directory. It installs the skill into
`$CODEX_HOME/skills/doc-retidy`, defaulting to `~/.codex/skills/doc-retidy`.
Use `--skills-dir DIRECTORY` to select another skills directory. The installer
checks the copied files and stops if the destination already exists.

## Update an existing installation

If you follow the main branch, run `git pull --ff-only` from the source checkout.
If you installed from a ZIP,
extract the latest ZIP into a new directory and run the commands below from
there. If your skills directory links directly to the source checkout, pulling
the changes and starting a fresh Codex chat is enough.

For a copy installed with `scripts/install.py`, run the following between
Codex tasks. If you used `--skills-dir`, set `skills_dir` to that same path.

```sh
(
  set -eu
  skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
  backup=$(mktemp -d "$skills_dir/../doc-retidy-backup.XXXXXX")
  python3 scripts/install.py --skills-dir "$backup/new"
  printf 'Previous installation: %s/doc-retidy\n' "$backup"
  mv "$skills_dir/doc-retidy" "$backup/doc-retidy"
  if ! mv "$backup/new/doc-retidy" "$skills_dir/doc-retidy"; then
    mv "$backup/doc-retidy" "$skills_dir/doc-retidy"
    exit 1
  fi
  rmdir "$backup/new"
)
```

Start a fresh Codex chat. The backup includes any local customizations. To roll
back, move the new installation out of the skills directory and return the
saved `doc-retidy` folder to its original location.

## Test

```sh
python3 -m unittest discover -s tests -v
```

The suite uses temporary directories. For a hands-on walkthrough, see
[Testing Doc Retidy](TESTING.md).

## License

[MIT](LICENSE)
