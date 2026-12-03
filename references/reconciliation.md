# Reconcile statements without changing project policy

Use this for overlaps, duplicates, conflicting rules/facts or inconsistent terms.
Compare within each document as well as between documents. Quoted historical
instructions and unaccepted proposals are evidence, not current assignments.

For an affected statement record only what matters: source path and section,
exact assertion, type (rule/fact/decision/proposal/history), subject, action,
modality (must/may/must not), component/environment/version, conditions and
exceptions, authority, status and evidence. Keep this working ledger out of
mandatory startup reading. Do not extract every sentence of the repository into
a second knowledge base.

| Relationship | Appropriate treatment |
| --- | --- |
| Same assertion and same scope/conditions | Keep one supported canonical version; replace redundant active copies with pointers, retaining originals |
| Partial overlap with extra conditions | Preserve all supported unique conditions; do not treat similarity as equivalence |
| General rule and scoped exception | Keep both, make their scopes and relationship explicit |
| Explicitly replaced decision | Keep the current decision active and link its predecessor as superseded history |
| Contradictory current claims in the same scope | Establish governing evidence or leave a visible unresolved conflict |
| Description of implementation differs from code | Verify the named behavior/config/version; correct the descriptive claim if proven |
| Accepted requirement differs from implementation | Preserve the requirement and report possible implementation drift; no product fix is implied |

Do not establish authority from modification time, paragraph order, filename,
document length, confident wording, or a search ranking. Respect the actual
instruction hierarchy and the owner's current scope. Among project sources,
look for an explicit adoption, replacement, restriction or exception. A newer
status report is not automatically entitled to change policy.

Example: staging auto-deployment and production approval can coexist. Two
different production approval rules cannot be reconciled by assuming staging was
intended. Similarly, "implemented", "deployed" and "verified" are distinct states.

## Preserve the rule's decision boundary

For a rule being shortened, compare actor, action, object, destination, conditions,
exceptions and authorization lifetime against the proposed wording. Test both an
action the source permits and a nearby action it prohibits. A shorter rule that
changes either answer changes policy, even if it sounds safer. Keep qualifications
next to the rule a normal reader will use; an archived exception alone is not enough.

For example, banning disclosure in logs can coexist with approval to transfer
selected fields into protected service configuration. Summarizing both as "never
copy credentials" loses the permitted exception. Conversely, a completed transfer's
approval is not standing authorization to repeat it. Preserve the allowed scope and
the completed state, and distinguish any requirement for a new assignment.

If those distinctions cannot be expressed confidently, retain the source wording
as active guidance with a short contextual clarification. Prefer this to inventing
a universal rule or weakening an exception until it becomes unusable.

## Close the corrected topic across the reading route

Search the affected documents for the corrected subject, its aliases, former names,
and related assertions such as proposed route, current plan, readiness or permission.
Read each hit in context and follow the relevant governing references in bounded
sections. Include paragraphs after a correction banner and summaries in other files.
Keyword matching finds candidates; it does not prove semantic agreement.

For each relevant occurrence, either make its current claim consistent with the
governing evidence, mark it locally as historical/withdrawn, or retain a visible
unresolved conflict. A broad historical label at the top of a mixed document does
not repair a later paragraph that still asserts the rejected option is current.
Do not rewrite immutable historical evidence to make the record appear consistent.

Before accepting the batch, reread the occurrences outside the modified passage.
Record the searched files/terms and any unread or excluded scope in the short change
ledger. A coverage statement is bounded evidence, not a claim that every possible
contradiction has been found. If a later pass finds a missed occurrence, record it
as a failed closure check before correcting it; preserve the original failure.

If evidence remains insufficient, keep both original statements, add a short
conflict pointer at the relevant active location, and list the specific evidence
or owner decision needed. Do not label a disputed requirement obsolete, mark
unfinished work complete, or choose a more restrictive policy as a shortcut.
Complete unaffected authorized changes. In an unattended run, report the unresolved
item without applying the dependent change.

For terminology, follow the existing glossary or demonstrated domain usage. Use
aliases or a small clarification where it resolves ambiguity; do not impose a
new taxonomy or reformat all documents. Two names may represent distinct concepts.

Before accepting a merge, read the original and resulting rule in context. Check
actors, exceptions, scope, required approvals, negative requirements, pause state,
and failed or outstanding verification. Record evidence for the judgment, not a
made-up confidence percentage. A mechanically matching hash says nothing about
which rule should govern.
