# doc-retidy

A Codex skill for cleaning up project documentation. It helps separate current
instructions from completed work, resolve conflicting guidance, and keep an exact
copy of each document it replaces.

Consider a runbook that says the service was restored but the guest sign-in check
is still pending. After cleanup, an operator should be able to find both facts in
the runbook. The sequence of repair attempts can move to the archive.

## Install

You need Codex and Python 3.10 or later. The Python tools use the standard library.
They have been tested on macOS and Linux.

```sh
git clone https://github.com/Mushkrot/doc-retidy.git
cd doc-retidy
python3 scripts/install.py
```

You can also download and extract the ZIP from GitHub, then run the installer from
the extracted directory. It copies seven runtime files into
`$CODEX_HOME/skills/doc-retidy`, defaulting to `~/.codex/skills/doc-retidy`.
Use `--skills-dir DIRECTORY` to select another skills directory. The installer
checks the copied files and stops if the destination already exists.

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
before applying changes. Its report points to the working documents, unresolved
questions and the archive. Follow a changed instruction from the usual entry
point and check that you can still tell who acts, when they may act, and which
checks remain open.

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
