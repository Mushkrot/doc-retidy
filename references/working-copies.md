# Working copies

## Choose the scope

Use this procedure during the requested audit or cleanup. Establish what the
user wants from the request and the project's working conventions:

| Request | Action |
| --- | --- |
| Tidy named documents, tidy only documentation, or leave worktrees alone | Skip copy discovery and consolidation. Do the requested document work. |
| Audit the project or assess whether fewer folders would suffice | Inventory and explain the options. Leave checkouts, branches and chat bindings in place. |
| Invoke `$doc-retidy` alone in a project, or ask to clean up the project | Find which folders still have a purpose. Retire a proven, released duplicate already covered by the primary working version. Keep active trees. Explain the choice for work present only on another branch. |
| Remove released folders but keep their branches | A retained branch may be the recovery source for a released folder. Verify recovery and local extras before removal. |
| Bring specified completed work into the local primary branch | Follow the integration procedure below for those changes. Further folder cleanup requires cleanup scope and the usual disuse and recovery checks. |

There is no target number of folders. A request for one working directory can
mean putting old checkouts away while keeping their branches, or incorporating
their changes into the main product. If the difference matters, describe the
actual changes and ask which outcome the user wants. A plain cleanup, a quiet
chat or a conflict-free Git merge gives no permission to change product behavior.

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

## Integrate selected work when authorized

Identify the destination from the request or project guidance. Confirm the
source revisions and describe what is unique compared with the destination.
The user's explicit instruction to integrate the identified work is sufficient;
ask only if the destination, intended behavior or scope remains unclear. Keep
active work, experiments and unrelated branches separate.

Test the proposed combined result in an isolated checkout before changing the
working destination. Preserve both starting commits under surviving refs and
keep uncommitted or ignored local material safe. Resolve only conflicts whose
intended behavior is established. If the alternatives change what users would
see, explain both and wait for a decision. Run the project's relevant tests and
affected consumer scenario on the combined result. A clean textual merge alone
does not establish compatibility.

Coordinate exclusive use of the destination and recheck both revisions, its
working files and consumers immediately before applying the tested result.
Use the project's normal local integration route to advance to that exact
commit with its checkout in sync. If a ref moves, another writer appears or
required checks fail, preserve both original trees and reassess. Verify the
destination, behavior and recovery refs before retiring any released folder.
Keep pushes, deployments, history rewrites and branch deletion outside this
operation unless separately requested.

## Remove and verify

While reviewing, keep the recovery ref or archive and the candidate's identity
(host, physical path, repository, revision and local state) together. For an
authorized cleanup, act without another question on each proven duplicate.
Immediately before removal recheck the identity, local state, consumer use and
recovery source. Missing evidence about a consumer or irreplaceable local data
keeps the path on hold, even if the user chose a desired folder count.
Coordinate exclusive use through the owning tool or workspace before removal.
If the path changes or another writer can still start, leave it in place and
continue with the other candidates.

Use the owning manager for a managed checkout, preserving its chat recovery
route. For a plain Git-linked tree use `git worktree remove` on the verified
exact path without force. A refusal requires reinspection.

For an ordinary directory, use the owning system's removal procedure only if
it prevents writes anywhere in the tree, including through open handles, and
prevents replacement of the directory or its parent path. Hold that protection
from the final identity and recovery check until removal finishes. A matching
comparison, a quiet process list, user approval or a rename into staging leaves
the same opportunity for a later write. Without enforceable protection, keep
the directory, explain who or what could still write to it, and continue.
This applies to staged copies too. Count reclaimed space only after removal.
For caches or build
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
then give a plain-language choice before any uncertain action. Name the folder,
what work exists only there, who needs it and the consequence for the primary
version. When a released checkout has a verified surviving branch, include
the option to retire just its folder, keep the branch for later, and explain
how to reopen it. Before asking, try that recovery in a disposable location
when the current scope allows it. Distinguish these outcomes in the question:
keeping the folder ready to resume, removing only the folder while preserving
the experiment, and applying the change to the primary branch. If one is
unsafe, give its concrete blocker. Recommend an option with a
reason and say which folders would remain. Group copies sharing one
decision and let the user answer in their own words. Until they choose, keep
the affected folder, refs and chat binding intact.
Distinguish directory space actually reclaimed from logical size and retained
archives. For example:

> The export folder has a new CSV format that the main project doesn't use.
> The last task called it a trial. I recommend keeping it separate. If the
> trial is finished, I can remove just the folder and keep the format on its
> branch so you can reopen it. If you want CSV to use the new format now,
> I can test it with the main project and bring it in. Which outcome do you want?
