# docs/summary/ — notes (format and maintenance)

Built by lane sumtier (2026-12-15, owner: "a new summary doc format ... tight and referential ... a lint that
checks that the summary references are older than the summary. Not all detail needs reference in summary.
Summary to source files is n:m"; ruling summary-tier: yes, plus a fresh-knowledge file). The lint's header
(scripts/summary_lint.py) is the contract; this file is the working summary of it.

## A summary

- One TOPIC per file (never one per source file). Line 1 `# title`; line 2 `verified: <full sha> <YYYY-MM-DD>`:
  the commit whose sources you checked it against (usually the HEAD you read; never a guess).
- Written FROM THE SOURCES, tight: state, rulings, the one-line why, and where to dive. No history (the journal
  has it), no restated specs (point at the § instead).
- References name ANCHORS: a plan `[TAG]`, a decision `D123` / `D123 add. 2`, a path, `path §N` (a numbered
  heading), a review `r231`. A judgement line may stand alone. Cite another summary by bare file name (unchecked).
- Cite the part your claim rests on (`D186 add. 2`, `path §N`): drift then compares only that part; a plain `D186`
  or `path` drifts on any change to the whole. A part that cannot be located is reported as `(not located ...)`.
- Caps: 4 KB per summary; all summaries + INDEX.md 40 KB (the wake read); FRESH.md 16 KB on its own.

## Drift and the update rule

- `summary_lint.py --drift` lists each summary whose references moved after its `verified:` commit. Anchors in
  trackers compare the anchor's own TEXT (a plan row, a D entry with its addenda, a § section), so churn
  elsewhere in plan.md or decisions.md does not stale a summary; a plain path drifts on any later commit (or an
  uncommitted change) touching it.
- Clearing drift: re-read the drifted sources, update the summary if its claims moved, and bump `verified:` to
  the commit you checked against. Bumping without re-reading defeats the tier.
- A change that trips drift on a summary updates that summary in the same change (lanes included).

## FRESH.md

- `- YYYY-MM-DD HH:MM — text (refs)`, appended at the bottom, short. Current issues with detail a summary would
  not carry. After 21 days the lint names the entry: promote what still matters into a summary, delete the rest.
