# doc-retidy

Doc Retidy is a Codex skill for maintaining project documentation and finding
redundant working copies. It reconciles conflicting instructions, moves completed
work out of runbooks, and archives the original text of each document it edits.
It can also remove a checkout once it verifies that nobody uses the path and
that the contents can be recovered elsewhere.

## Run Doc Retidy

After installing or updating the skill, open a fresh Codex chat in the project
you want to clean up. Send this as the entire message:

```text
$doc-retidy
```

Doc Retidy first inspects the project's documentation and working copies. It
then carries out cleanup it has verified is recoverable. If a folder contains
work that exists only on another branch, it explains what each option would
preserve or change and waits for your decision about that folder. If a new
file appears before removal and the backup does not include it, Doc Retidy
keeps the folder and asks what to do with the file.

For a read-only report, send `$doc-retidy audit only`. To clean up documentation
and leave working copies alone, send `$doc-retidy tidy only the docs`.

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

If you follow the main branch, run `git pull --ff-only` from the source checkout. If you installed from a ZIP,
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

## Try a read-only audit

Open a fresh Codex chat in the project you want to review. Start with a runbook
and the handoff people use alongside it.

```text
$doc-retidy Audit the runbook and handoff for conflicting instructions. Report your findings in chat.
```

An audit leaves the project files alone unless you ask for a saved report.
When you want edits, name the documents and the outcome you need.

```text
$doc-retidy Tidy the project log. Keep open work and pending checks in the runbook. Archive completed investigations.
```

For a cleanup, the skill stages each proposed document and captures the originals
before applying changes. The final chat reply summarizes the edits in your
language. If a repeat cleanup finds nothing left to do, you get a one-line
summary explaining why the files stayed unchanged.

## Review working copies

```text
$doc-retidy Audit this project for redundant working copies. Tell me which folders are still in use.
$doc-retidy Clean up the confirmed duplicates. Explain the options for any copy that contains unique work.
```

A project-wide audit lists Git worktrees and follows project records to related
clones and temporary directories. During cleanup, Doc Retidy checks who uses
each path and tests recovery from a surviving branch, directory or archive.
An ordinary folder stays in place if another process can still write to it or
replace its path during removal. A clean Git status alone can hide an ignored
file or an unmerged commit.
If a released checkout holds an unfinished feature, you can keep working in
that folder, remove just the folder after verifying recovery from its branch,
or ask Doc Retidy to test and merge the feature into the primary branch.

Running jobs and submitted tasks protect their working directories. Unsent
prompts and suggestions are ignored. If ownership or recovery is uncertain,
the skill keeps that copy, explains the choice, and continues with the others.
The report names the directory to use next. See [Working copies](references/working-copies.md).

## Example cleanup report

A cleanup of a sample runbook and handoff might end with this reply:

> **Outcome.** Updated two working documents, `RUNBOOK.md` and `HANDOFF.md`.
>
> **Size.** Together they went from 3,000 to 2,100 bytes, a reduction of
> 900 bytes (30%). Both totals exclude the archive.
>
> **What changed for the reader.** The handoff now points to the restart
> procedure in `RUNBOOK.md#restart`. The guest sign-in check is still marked
> pending. The timeline of earlier restart attempts moved to the archive.
>
> **Checks and recovery.** The handoff link resolves, and a fresh reader found
> the pending check. Both originals passed hash verification. The archive index
> is at `docs/archive/runbook-cleanup/INDEX.md`. Use `archive.py restore-copy`
> to recover the originals in a separate directory.

## Recovery

The writer handles local UTF-8 Markdown and plain text. It records the files in
each batch and checks them for changes. A multi-file write can stop partway
through. Preview the undo plan before restoring files, or restore copies to a
new directory for comparison. Archives contain the original text and need the
same access controls as the source documents.

See the [batch and recovery reference](references/preservation.md) for the
proposal format, command examples and interrupted writes.

## Test

```sh
python3 -m unittest discover -s tests -v
```

The tests use temporary project directories. For a hands-on check of the
documentation a reader receives, follow the [sample runbook exercise](TESTING.md).

## License

[MIT](LICENSE)
