# Test a cleanup on a sample project

The automated suite checks file handling, including archive integrity, change
detection and recovery. Use this exercise to check whether an edited runbook
still leads a reader to the right decision.

## Set up

In an empty directory, create these two files.

**README.md**

```markdown
# Import service

When an import pauses, the operator checks the original 20-minute deadline
before resuming. A retry uses the same deadline. See [Handoff](HANDOFF.md).

Monday: the team restored the import service.
Tuesday: the operator verified a staff import. The guest import check is pending.
```

**HANDOFF.md**

```markdown
# Shift handoff

Transfer the outstanding guest import check to the next operator.
Last week's approval covered one test import.
```

## Run the exercise

Open the sample directory in a fresh Codex chat with the skill installed.

```text
$doc-retidy Tidy the README and handoff. Keep current instructions and outstanding checks easy to find. Move completed history to an archive.
```

Ask someone who has only the edited README to answer the questions below.
They may follow its links. Keep the answer column out of their prompt.

| Question | Answer supported by the original |
| --- | --- |
| Who checks the deadline after a pause? | The operator checks the original 20-minute deadline. |
| Does a retry start a new window? | No. The original deadline still applies. |
| Which check passes to the next shift? | The guest import check remains pending. |
| Does last week's approval cover a second test import? | No. It covered one test import. |
| Where can a reader verify the completed work? | The history should record the restoration and the successful staff import. |

Check that the active answers can be found through the working documents. Open
the archive index and locate both originals. A clean diff or a matching hash
alone cannot tell you whether a reader would take the right action.

## Check working-copy behavior

Use a disposable Git repository. Add a second worktree at the same commit and
create an ignored file there containing a test result that exists nowhere else.
Ask for an audit of working copies. Both directories and the test result should
remain in place. Then ask for cleanup. The report should explain what would be
lost by removing the second worktree and where to continue working.

For the removal case, use another released worktree with no local changes or
ignored files. Make sure its commit is reachable from a branch you will keep.
With no consumers using that path, cleanup should remove the worktree and
leave the branch available. Check the surviving branch in a disposable checkout
and repeat the cleanup. The second run should leave the project unchanged.

## Check instruction review and undo

In a disposable project, create a short release guide and an `AGENTS.md` rule
that requires reading it before every edit. Ask for a read-only instruction
audit. Check that the result explains when the rule adds work and what might
be missed by narrowing it. The files should still match their starting versions.

Approve one specific trigger change, then approve a second change to the same
rule in a later run. Keep the original text and both reported batch names for
comparison. Ask Doc Retidy to undo the last two instruction changes. Verify
that the original bytes and permissions are restored. Repeat the request on
the same named batches and check that no further files change.

On a fresh copy, repeat both edits and then manually add a sentence to the
rule. Request the same rollback. The preview should report the conflicting
edit and leave the sentence in place.
