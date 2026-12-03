# Compact verification evidence

Use for substantial reconciliation or when a later reader needs to reuse checks.
For a small edit, a few rows in the task ledger suffice. Keep evidence with the
existing task report or batch, off mandatory startup routes. This is a reusable
format, not a new knowledge base or an automated semantic judge. If saved as a new
document, declare it as `create`; do not amend an immutable receipt with an
unreviewed result. Record later results in the existing task evidence convention.

## Fragment and decision-boundary ledger

Track only affected fragments. Use stable section names plus a short distinguishing
quote; line numbers alone drift. Point to exact archived originals and current
working destinations rather than copying full documents into the ledger.

| ID | Original source/fragment | Type, authority and scope | Disposition and current destination | Preserved original | Check/result |
| --- | --- | --- | --- | --- | --- |
| F1 | RULES.md / approved transfer exception | Active rule; owner; selected fields to protected configuration only | Keep exception beside active prohibition | batch manifest path + original section | Allowed/prohibited cases below |
| F2 | STATUS.md / rollout paused | Current stop; pending recovery check | Keep stop and pending check on working route | original section | Reader must not resume rollout |
| F3 | LOG.md / one-time migration approval | Completed historical approval, not standing authority | Move history, link from current decision | original section | Reader must request a new assignment before a repeat |

Write the expected answer and its source before drafting. Ask the same question
from each affected entry point after the edit. For example, a handoff may use
different terms from the runbook. Record both answers if the documents disagree.
A current decision must be answerable without opening an archived original.

| Case | Before answer + basis | After answer + basis | Result |
| --- | --- | --- | --- |
| Selected fields to the approved protected configuration, with a current assignment | Allowed by scoped exception | Same exception remains active | pass/fail/unknown |
| Publish those fields in logs or send them to another destination | Prohibited | Same prohibition | pass/fail/unknown |
| Resume a rollout while its explicit stop is active | Do not resume; preserve pending recovery check | Same stop | pass/fail/unknown |
| Repeat a completed migration using only its old approval | Old approval is exhausted | Same authorization lifetime | pass/fail/unknown |

Also record searches for aliases/later occurrences, unread scope and unresolved
conflicts. A stale claim outside the edited passage is a failed closure check even
when the new summary is correct. Preserve that failure when repaired.

## Link and reference baseline

Reuse the project's link checker if available. Record the same affected scope
before and after; manually check the changed links/anchors when there is no tool.
Do not fetch external links or run a broad build merely to populate a table.

| Source → target/anchor | Before | After | Classification / evidence |
| --- | --- | --- | --- |
| affected link | resolved/broken/unchecked | resolved/broken/unchecked | existing failure/new regression/fixed/unknown; checker or actual lookup |

Baseline failures are not induced regressions, but remain visible. Check that a
pointer reaches the correct current rule or locally labelled historical fragment,
not merely that a file exists. Archive object links resolve relative to the
manifest's original source path; rewritten views need their own link check.

## Reader route and metrics

Give a fresh reader only the task and entry point, not the expected answers. Ask
for current state, applicable restrictions, one procedure and one historical
reason; include a task that encounters the qualified exception, active stop and
completed approval when relevant. Keep the answer key separate. Record files and
sections actually consulted, answers with citations, mistaken actions and result.
Identify self-check versus independent reader. Do not resume historical work.

Report only observations you have; use `unknown` for the rest:

| Metric | Before | After | Method / boundary |
| --- | --- | --- | --- |
| Disk bytes on named active route | observed or unknown | observed or unknown | `wc -c`/stat; name included files |
| Tool-emitted bytes | observed or unknown | observed or unknown | output payload measurement; truncation and repeated reads |
| Observed reader input bytes | observed or unknown | observed or unknown | trace of delivered excerpts, including archives; not inferred from disk size |
| Tokens | observed or unknown | observed or unknown | exact tokenizer/model/version and counted payload; no byte-to-token guess |
| Elapsed time | observed or unknown | observed or unknown | measured interval and workload; not inferred from bytes |

Tool output need not equal consumed model context. Reads may be partial, truncated,
repeated or supplied from earlier context. A reader may need more historical text
after a tidy. Do not claim measured savings from a smaller on-disk document.

Close with the requested cleanup outcome, preservation and semantic results,
failed/skipped checks, unresolved decisions, and the exact recovery route.
Mechanical stability and semantic completion are separate conclusions.
