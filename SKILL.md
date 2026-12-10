---
name: doc-retidy
description: "Audit or tidy project documentation, reconcile conflicting guidance, preserve searchable history, review agent instructions, undo documentation changes, and find redundant project working copies. On cleanup, remove confirmed recoverable duplicates and explain uncertain cases."
---

# Doc Retidy

Reduce avoidable startup reading by moving supported historical material out of
active project documentation. Keep current guidance coherent, important rules
accessible, and exact history discoverable. Archive snapshots and correction
banners alone do not accomplish a requested cleanup; shorter files alone do not
prove preserved meaning.

## Scope and intent

- When the user invokes `$doc-retidy` on its own, use the current project and
  the project-cleanup scope below. Start with the bounded read-only inspection
  before changing files or asking what to clean. Honor any existing limits
  such as "audit only" or "leave worktrees alone". If the project itself is
  unclear, inspect only enough to identify the possible targets and ask which
  one the user means.
- A request to go back one or two steps selects document recovery. Use the
  existing project receipts and [guarded undo](references/preservation.md#guarded-undo-and-legacy-recovery).
  Skip ordinary cleanup during recovery.
- An audit or proposal is read-only except for a requested report. A request to
  tidy the project includes checking whether it can use fewer working folders.
  Remove confirmed, released duplicates when the intended scope is clear.
  Keep an ordinary directory unless its owner can prevent writes and path
  replacement from the final recovery check through removal.
  A documents-only request or a request to leave working trees alone skips
  the copy workflow. If the wording permits different outcomes, explain the
  choice before touching the affected trees and continue the rest of the cleanup.
- After inspection, carry out verified, reversible cleanup within scope. When
  everything is clear, finish without a questionnaire. When a decision is
  needed, ask one or two focused questions based on what you found. Name the
  affected document or folder, what each option changes, and which you recommend
  and why. Wait for the answer before the affected action. Silence is not approval.
  Recheck the evidence at the point of action. If new information changes the
  consequences of an earlier choice, explain the change and ask again where a
  decision is needed. Keep unsafe actions on hold and continue independent work.
- Work with the project's existing names, layout and writing style. Local
  integration of identified changes follows the user's decision under Working
  copies. Do not create competing status files, redesign features, execute historical plans, deploy,
  publish, change global agent configuration, or install a memory service.
- Support local UTF-8 Markdown and plain text. Identify excluded formats, nested
  repositories, generated files and external sources; do not claim they were
  checked. Inspect their owning source only when needed and in scope.
- Configuration may be audited as evidence and documented, but tidying does not
  authorize configuration mutation. Do not remove hooks, MCP connections or runtime
  settings for cleanliness. A requested configuration change needs its own suitable
  tooling and verification; the documentation helper never writes configuration.
- Apply rules at their actual scope. Public skill-packaging conventions do not
  authorize redacting useful paths in private project documentation. Add no
  portability, translation or style goal unless required by the current request.

## Inspect with bounded context

Establish the project root and applicable guidance. Inspect Git status, branch
and remotes when present; preserve unrelated and uncommitted work. Inventory paths,
sizes, headings and inbound references first, using `rg --files` and targeted
queries. Read related sections in bounded groups rather than loading all docs.

Trace what actually reaches a new agent: applicable instructions, mandatory
startup reads, status/handoff files, and their links. File size on disk is not
model input. Do not reread unchanged material already in context without a gap.

For a project-wide audit or cleanup, follow [Working copies](references/working-copies.md)
within the requested scope. Check during this run; finishing another task does
not trigger cleanup. Audit reports findings. During cleanup distinguish removing
a redundant directory from incorporating a branch into the primary checkout.
For a released folder with unmerged work, check whether the folder alone can
be retired while keeping the branch. Include that outcome in the choice if
verified. Otherwise explain why the folder must stay. Ignore unsent
composer text and suggestions. A copies-only request leaves documentation alone.

For a repeated request, check the previous receipt with the same declared intent.
`UNCHANGED` establishes file stability, not task completion. Return `NO_CHANGE`
only when the original cleanup outcome was verified and no required work remains.
A document receipt does not cover working copies. Refresh their inventory when
they are in scope, even when the documents are unchanged.
If a missed fragment or contradiction is found, continue the authorized task with
another archived batch; do not invent a different intent to permit that correction.
Do not use a replay to add an unrelated portability or style goal.

Before shortening anything, identify the project's essential current constraints,
open work, pauses, failed/skipped checks and provenance. Classify **fragments** as
active rule, current fact, working reference, proposal, historical evidence or
uncertain. Age, file name, repetition and a completed phase do not establish that
everything in a section is obsolete.

## Reconcile before relocating

Check duplicates and contradictions both within files and across files addressing
the same topic. Read [reconciliation.md](references/reconciliation.md) when rules
overlap, sources disagree or terminology is inconsistent. Preserve conditions,
exceptions, authority and scope. Implementation can contradict a requirement;
do not silently rewrite the requirement to match a bug.

When project agent instructions already in scope require a repeated check or
unconditional read, ask what failure it catches. For a concrete opportunity,
follow [reviewing agent instructions](references/reconciliation.md#reviewing-agent-instructions).
Changing a trigger or dropping a check changes behavior and needs the owner's choice.

Before editing a rule that changes what a reader does, write a question about
the action and answer it from the original source. Include the responsible person,
condition, deadline, exception or approval lifetime when it affects the answer.
For a status claim, distinguish the completed check from any pending check.
Keep the answer key separate from the reader's task. Group edits that govern
the same decision. For a cosmetic edit, a decision check is unnecessary.

Choose an existing canonical location where supported. A confirmed duplicate may
be replaced by a useful pointer. Preserve unique qualifications. Resolve a
superseded rule only from evidence of replacement, not the newest timestamp.
Keep an unresolved conflict visible in the relevant working document, retain both
sources, and ask one concrete question only when a decision is needed. Continue
independent safe work. Do not invent a winner, including a stricter policy.

For each corrected topic, find its other occurrences throughout the affected
documents and relevant references, including aliases and later paragraphs. A
correction banner does not neutralize a contradictory claim elsewhere. Reconcile
each occurrence or identify its historical scope locally; report unread scope.

## Apply a small, recoverable change

Use existing documents for four roles: compact entry guidance; current state;
detailed active references; history. Current state describes the project, not a
standing next assignment for every chat. Keep essential constraints on the
working route. Move still-valid detail into an active reference, not an archive.

For a tidy request, select supported completed history and superseded steps to
relocate from the active reading route. Preserve uncertain governing fragments
where needed, rather than retaining their entire surrounding chronology by
default. Record each change's reason, original location, history destination and
where current meaning remains. A short batch ledger is enough. If no relocation
is justified, explain that finding; do not manufacture edits to meet a size quota.

Before any existing content is replaced, read
[preservation.md](references/preservation.md). Stage replacements, target purposes
and watched input hashes, then use `scripts/batch.py` to apply the declared batch.
It captures every changed original before replacing any document, including small
README/navigation edits. Declare new documents, reports and historical views as
`create` operations in that batch too. Do not add direct edits around this step. Equivalent
project tooling must enforce the same coverage and unchanged-input checks. Git
history alone is not the archive; if input drift occurs, re-evaluate before writing.

Apply only the documented batch. Preserve historical text and context, with
clear historical status, topic, source and successor links. Do not execute old
commands. Keep raw instruction snapshots outside automatic instruction discovery.
Update affected links, anchors, navigation and the archive's searchable index.
Include existing navigation changes in the staged batch; the helper generates its
new archive index and receipt. Check that receipt before accepting the result.
For repeated work where new documents could affect the conclusion, declare bounded
scope membership alongside content hashes. Review excluded scope explicitly.

## Verify and finish

For substantial reconciliation, use the compact fragment, decision-boundary,
link-baseline and reader-check format in [verification.md](references/verification.md).
Keep it proportionate: a small edit can use a few ledger rows, not a second knowledge base.

- Check the requested cleanup outcome as well as preservation: justified historical
  bulk must actually leave the active reading route. Measure the affected route
  before/after and explain retained bulk. Stable files, valid archives and added
  status labels do not make an incomplete cleanup successful. No fixed percentage
  or requirement to shorten every document applies.
- Verify original hashes, every removed fragment's preserved source, and every
  required current fact/constraint's working destination. Byte preservation does
  not prove semantic completeness; compare the actual changes and exceptions.
- Answer each recorded question from the edited working documents. Follow the
  routes people use to start, resume and hand off the affected operation.
  Test an allowed exception and its nearest prohibition where applicable.
  Record the section supporting each answer. If the answer changed, is ambiguous,
  or requires the archive for an active decision, restore the governing wording
  to the working route and recheck. Record conflicting claims and unread routes.
- Check affected references and anchors using the project's existing tooling.
  Distinguish pre-existing broken links from new ones. Run the documentation build
  if applicable; do not launch production services to test documentation.
- Exercise a fresh reader's actual route on a disposable copy or read-only target:
  current state, applicable restrictions, one procedure and one historical reason.
  Check that an archived assignment is not resumed and an unresolved conflict is
  recognized. When independent agents are available, use a bounded fresh-reader
  pass for substantial instruction rewrites; give only the task and entry point.
  A self-check alone must not be reported as independent consumer verification.
- Compare relevant reading before/after when observed. Do not claim lower latency,
  token use or compaction frequency from file-size changes alone. Separate disk
  bytes, tool-emitted bytes, observed reader input, model/tokenizer counts and time;
  record unobserved metrics as unknown, never invent measurements.
- Inspect the known update/generation route. Fix an in-scope documentation writer
  instruction narrowly; report an out-of-scope generator instead of expanding work.
  Re-running unchanged input must not create new edits, snapshots or reports.

## Final chat report

End each cleanup with a short report in the user's language, even when no files
changed or a check failed. Put it in the final chat reply. Save a separate report
only on request. Use the following four items, usually one or two lines each:

- **Outcome.** State what was accomplished or remains incomplete. Count distinct
  working documents edited and created across the task, including follow-up
  batches. Keep generated archive files out of these counts. Identify the scope
  reviewed and any material exclusions.
- **Size.** Name the active documents measured. Compare their total disk bytes
  before the first edit and after the final edit. Show the direction, absolute
  change and percentage of the original total. Include new active documents in
  the final total. Mention documents that entered or left the reading route.
  Exclude archives from both totals. If the baseline is zero, omit the percentage.
  If a total is unavailable, say what could be measured. Report growth honestly.
- **What changed for the reader.** Give one or two concrete examples with links
  to the working sections: a duplicate removed, a disagreement resolved or still
  open, or an active rule made easier to find. Explain what moved into history.
- **Checks and recovery.** Give the observed results, including any failed or
  skipped checks. Link the archive index or receipt and name the recovery method.
  Mark required reader checks that remain open as IMPLEMENTED NOT VERIFIED.

When copies are in scope, also name where to continue work, which copies were
removed or retained and why, the recovery route and any decision needed.
Keep checkout sizes separate from document sizes.

For a verified unchanged replay, a sentence giving the scope, zero edits, the
reason and the check supporting NO_CHANGE is enough. For a read-only audit,
report findings and scope. For a partial run, count only confirmed writes and
link the recovery record. Skip inapplicable items. Follow the project's retry
limit or allow an initial verification and at most two evidence-driven retests.
