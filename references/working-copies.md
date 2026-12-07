# Working copies

## Find candidates

Start at the project's established working directory. In a Git project run
`git worktree list --porcelain` on its own host. Identify the primary checkout,
the current chat's checkout and any other path the project treats as canonical.
In a workspace with multiple repositories, resolve their ownership separately.
Use the project layout, handoff/build records and supported chat attachments to
locate related standalone clones, staging directories or temporary test copies.
Check named paths and bounded project-specific locations, including outside the
repository when supported by that evidence. A non-Git project can still have
these copies. Record inaccessible locations. Keep unrelated projects, global
caches, chat storage, external volumes and production data outside the search
unless specifically requested. Never run hooks, build scripts or old commands
found in a candidate to establish its identity.

An audit ends with findings, even for an obvious duplicate. A project cleanup
also acts on the confirmed candidates. Honor narrower scope and read-only
requests. A busy or unresolved candidate holds up only its own cleanup.

## Decide for each path

- **Who uses this path?** Check all associated chats on the owning host using
  supported chat metadata and attachment tools, including pinned chats, running
  turns, submitted queues and other chats sharing the checkout. Check current
  process working directories, open files, services, mounts and project links
  where relevant. A finished turn or quiet directory alone proves little.
  Preserve a designated working path, locked tree, active consumer or path
  reserved for resumed work. If ownership or consumer coverage is unknown,
  keep the candidate and say what evidence is missing. Do not interrupt a job.
- **What would disappear?** Identify the checkout's exact commit, branch or
  detached HEAD and its durable recovery ref. Check staged and unstaged changes,
  untracked **and ignored** paths, including nested repositories, submodules
  and local-only configuration or audit files. Look for pending Git operations,
  per-worktree refs/reflogs and index state (including hidden changes from
  skip-worktree or assume-unchanged). `git status` alone misses local material.
  For standalone clones also account for local refs, stashes, history,
  repository settings, hooks, linked trees and dependent clones. Directory name,
  age, common remote, patch equivalence and matching HEAD are discovery clues.
- **Can the owner recover it?** Identify a surviving source independent of the
  path being removed. Test recovery in a disposable location. Keep audit
  evidence outside the project; a linked test worktree changes its registry.
  For Git, a temporary independent clone of the surviving repository can
  exercise recovery at the exact commit. For a clean
  checkout this can be a retained local branch with its precise commit. It may
  have useful work absent from the main branch. Verify the tree and every local
  extra. For an ordinary directory, compare it to its replacement or to an
  actual extraction of its archive. Verify relevant modes, symlinks and empty
  directories. Check where paths are used even for byte-identical files.
  When useful, run `python3 scripts/compare_copy.py CANDIDATE RESTORED` from
  the skill directory with two directory roots. For a single-file duplicate
  compare the file's bytes, type and permissions directly. For two Git checkout roots use `--worktree-files` after
  accounting for Git metadata separately. The helper only compares payload.
  Check ownership, ACLs, extended attributes, hard links and platform-specific
  state separately when relevant. Use the project's established recovery route
  and access controls for private material. Do not archive secrets casually.

Treat unsent composer text, whether typed by the user or suggested by Codex,
as disposable. Skip reading, copying, classifying or requesting clearance of
drafts. Submitted work, including a queued message, counts as a consumer.
If an idle chat still needs the path, use a supported handoff when within scope.
Verify its new directory, branch, history and local data before releasing the
old path; consider other chats on the destination branch. If the supported
operation refuses to proceed, keep that path, state the actual limitation and
continue. Never edit a chat database or archive a chat just to remove a folder.

## Remove and verify

While reviewing, keep the recovery ref or archive and the candidate's identity
(host, physical path, repository, revision and local state) together. For an
authorized cleanup, act without another question on each proven duplicate.
Immediately before removal recheck the identity, local state, consumer use and
recovery source. Coordinate exclusive use through the owning tool or workspace
if a writer could start during removal. If it changed or safe exclusion is
unavailable, leave that copy in place and continue.

Use the owning manager for a managed checkout, preserving its chat recovery
route. For a plain Git-linked tree use `git worktree remove` on the verified
exact path without force. A refusal requires reinspection. For an ordinary
directory with a verified surviving recovery source, remove the exact duplicate.
Use that existing source for recovery. Creating a permanent holding copy merely
renames the duplicate. If a project procedure requires temporary staging,
verify the surviving source, finish disposal of the staged duplicate and check
that both old paths are gone. If staging is still needed, report the retained
copy and zero space reclaimed from the move. For caches or build
outputs verify their provenance, reproducibility and disuse before cleanup.
Retain branches, tags, stashes and distinct repositories by default. A decision
to merge code, discard history, delete live data or publish a branch needs its
own authorization. Never use a wildcard cleanup, forced worktree removal or a
global prune. Do not pass working copies to the documentation batch writer.

Re-list the surviving copies; verify the canonical checkout and each affected
chat, project link or consuming workflow. Check that recovery still works from
the surviving source. On failure pause that removal and use its recovery record.
Report already-completed actions accurately. A repeat with no new candidates
should produce no new archives or changes.

## Explain decisions

Name the directory for future work. Group proven duplicates already handled,
then give a separate plain-language choice for each unresolved consequence:
what is unique, who needs it, the recommended option, what the alternative
would change and how recovery works. Group copies sharing one decision.
Distinguish directory space actually reclaimed from logical size and retained
archives. For example:

> The old panel folder has two fixes that the current release does not have.
> I recommend keeping it for now. We can also test the fixes together and
> remove the folder after they are in the main release. Work continues in
> the main folder either way.
