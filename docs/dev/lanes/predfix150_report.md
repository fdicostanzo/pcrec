# predfix150 — review r150's ruled dispositions applied; point-scope (confined) folded; the review filed

## STATE AT HANDOFF

STATE: done. Branch lane/predfix150, cut from lane/pred-rev28 at 93715b1c4; one record-only merge of 5da0f81f9 (the
point-scope ruling entry, so it can be cited). Rulings file: R-1 (point-scope RULED: confined) and R-2 (the manager's
reading: a `|` operand confines a point too; the skip-fail idiom not expressible with a confined `::`); last R-n
applied: R-2. Premise verified at the cut: pred_doc_lint "failed 0"; predfold1202g_model "11 checks, 0 failed".
OWED: none

## RULINGS FOLDED

- point-scope (record "2026-12-02 OWNER RULING — point-scope: confined (a `::` acts only within the operand it is
  written in)"), his words verbatim: "Point scope: confined How would it be affected: (A :: B) & C". R-1 extends the
  brief's pinned END to this entry. Folded:
  - core/patterns/no-go-back: statement ("acting only within the operand it is written in"); a ruled bullet (a
    binding's or argument's own pattern, a lookaround, `atomic(…)`, one pass of a loop; directly in a sequence, on that
    sequence; every composition confines, as PCRE confines a point in a called subroutine; a fired point fails its
    operand at this start, no skip); `&` and `|` operands confine (the manager's readings). The bullet "OPEN
    (point-scope, asked)" and the attempt-wide "What it cuts" bullet replaced. Lines "A binding" (the record's
    `p | /abc/`) and "A later alternative" (confined) printed; "In a loop" and "Inside atomic" (global answers)
    moved to `rejected:`; "Two points" kept (both points in one sequence, unchanged).
  - core/filters/and: the symmetry sentence unqualified (as at the cut); a bullet: a point inside an operand is
    confined, so a rejection by the other operand fails that start with no skip (the manager's reading); the
    `(A :: B) & C` table (confined, swapped, no point, global splice).
  - core/patterns/lookaround, core/patterns/atomic: a confined-point bullet/clause and a line "A point inside" each.
  - core/operators/bindings, core/holes/pattern: one bullet each (the hole: a value with a point is matched as a called
    subroutine, not `(?:X)`, the manager's reading of the group form).
  - details: the entry cited at all six tags; slug point-scope on core/patterns/no-go-back; this lane's first-fold
    readings (attempt-wide cut, `&` crossing, the qualified symmetry, global placements) moved to `rejected:` "by owner
    ruling — point-scope", their global answers kept.
- R-2 (the manager's reading): applied as proposed; parked/ideas/skip-fail says the idiom is not expressible with a
  confined `::` and needs a stronger, unconfined verb, a candidate for the reserved colon run.
- r150 dispositions (scratch r150_dispositions.md), each:
  - RULING-1: the three ellipsis-sequence rulings items marked `[REVERSED 2026-12-02 by sequence-mark …]`; slug
    sequence-mark listed at core/spellings/syntax-summary (added to the `shared:` line).
  - RULING-2: "(a reading)" at core/diagnostics/errors row 1, core/spellings/placeholders (SEQUENCE, ATOMIC rows), the
    syntax summary's Patterns bullet, core/patterns/atomic bullet 3, parked/ideas/atomic.
  - RULING-3 + GENFORM-8: core/operators/precedence and the errors index state `A?::B` = `A ?: : B`, the compile error
    naming `(A?) :: B` (a reading; colon-lexing open). The precedence piece is at the 40-line cap: its tokens bullet
    was shortened (old text verbatim in its history).
  - RULING-4: the literals strict-subset reading marked SUPERSEDED IN PART by no-go-back.
  - RULING-5: parked/ideas/atomic: "Atomic itself is in the language; the other verbs stay here"; status date
    2026-12-02.
  - EXAMPLES-1 + GENFORM-1: folded first as asked (the attempt-wide cut, the `| "ab"` line), then SUPERSEDED by
    point-scope (R-1, R-2): the line is printed with its confined answers and the global ones as the rejected form.
    The skip-fail idiom PLANNED as the new parked piece parked/ideas/skip-fail (trigger: a program asking for "not
    inside quotes/comments").
  - EXAMPLES-2 + GENFORM-3: folded first (the qualified symmetry, the `&` pair), then superseded by point-scope as
    R-1 says: no qualification, the confined reading and the table.
  - RULING-6 + GENFORM-2/4/5: the OPEN marks were folded, then replaced by the ruling (R-1).
  - GENFORM-6: optional-general's domain-pattern bullet: "The pattern's own control stays (the point `::`, atomic,
    possessive): only its conditions are removed" (a reading); the line "A point in the domain pattern".
  - GENFORM-7, RULING-7: DOC: "a match is a path (core/model/match)" (a reading) in optional-general; the VM bullet
    states both halves (restart, and cutting paths by order).
  - EXAMPLES-3: "Without it" prints `..`. EXAMPLES-4: enumerate's displays use `…`.
  - GENFORM-9: the cut-scope ladder table in parked/ideas/atomic, the Raku difference SUSPECTED, the trigger.
  - EVIDENCE-1: done by predfold1202g (PLAN); this model's range is pinned at its END entry.
- Record entries cited (details only): the DISCUSSION at core/patterns/no-go-back and lib/structural/sort; the
  OBSERVATION at lib/structural/sort and core/modules/map/access; the r150 MANAGER entry at core/patterns/no-go-back,
  core/filters/and, core/operators/precedence; point-scope at its six tags.

## MANAGER READINGS TESTED

- The OBSERVATION's readings (lib/structural/sort, a marked bullet): only the top level counts — SUPPORTED
  (SORT150: `/a|ab/` two parts; `/(?:a|ab)/`, `/x(?:a|ab)/` one; the parts' alternation answers as the whole over a
  pool); reordering rx-text alternatives renumbers numbered groups — SUPPORTED (`(a)x|(b)y` reordered: group 1 on
  `by` from unset to `b`; named groups keep their names).
- A program's own binding hides a `{*}` name by the shadow rule (core/modules/default-set, brief item 4) — SUPPORTED
  as consistent (SHADOW150: 3 pieces bind a family name or take it as a parameter; none uses that family's member
  through it). `pcrec.label.hidden` stated as applying only where a label is hidden.
- `&` stays symmetric with a confined point (the point-scope entry's reading) — SUPPORTED (AND150).
- A `|` operand confines (R-2) — SUPPORTED as run of the reading ("A later alternative").
- A point in a lookaround cuts only the lookaround's choices; in `atomic(…)` it fails the atomic part — SUPPORTED
  (LOOK150).
- The domain pattern keeps control — SUPPORTED (DOMAIN150: domain of h empty with the point, `q` with `..`).
- `A?::B` lexing — SUPPORTED as consistent with the stated token rule (LEX150).
- Option sets (R-1's note): every printed `::` line re-run under no-auto-possess/no-start-optimize AND default
  options: 0 differences. One difference exists in the `&` CALLOUT EMULATION only: under default options PCRE
  auto-possessifies `c?` before a callout, so `\w\wc?(?C)` (no point) gives SEARCHED `abbc` FAILS where the
  answer is `bb`@1; the table is run with no-auto-possess (as the record's run was), an emulation artefact, not an
  answer.

## ANSWERS CHANGED

- core/patterns/no-go-back "A later alternative" (`"a" :: "c" | "ab"`): printed in this lane's first fold as WHOLE `ab`
  FAILS / SEARCHED `xab` FAILS / FIND-ALL `ab ac` [`ac`@3] (global, the dispositions' FIX-NOW); now, under point-scope
  + R-2, WHOLE `ab` HOLDS / SEARCHED `xab` `ab`@1 / FIND-ALL [`ab`@0, `ac`@3]. Neither form was in the documents at
  the cut.
- Every other new line is an addition (A binding, Two points, the `&` table, two "A point inside", "A point in the
  domain pattern"); "Without it" respelled `&` -> `..`, its answers equal (re-run). No answer at the cut changed.

## WHAT MOVED

- core.md: core/patterns/no-go-back (statement, ruled bullet, rx-text clause, `&` grouping clause, VM bullet, three
  lines added, "Without it" respelled); core/filters/and (bullet, table); core/patterns/lookaround, core/patterns/atomic
  (bullet/clause, a line each); core/conditions/form/optional-general (two clauses, a line); core/modules/default-set
  (a bullet); core/operators/bindings, core/holes/pattern (a bullet each); core/operators/precedence (tokens bullet);
  core/diagnostics/errors row 1; core/spellings/placeholders (two rows); core/spellings/syntax-summary (Patterns).
- library.md: lib/builtin/enumerate (three displays `…`); lib/structural/sort (a bullet).
- parked.md: parked/ideas/atomic (status date, text, the ladder); NEW parked/ideas/skip-fail.
- Details: citations, readings, rejected, history for every piece above; `shared:` line gains sequence-mark.
- docs/dev/reviews/: the review filed (+ its directory of critic files and the coordinator's process note), INDEX line.
- No tag moved or renamed; one new tag (parked/ideas/skip-fail).

## DRAFT READINGS ADDED

All marked in the documents: a `|` operand confines a point (R-2, the manager's); a bare `(*SKIP)` in rx text acts
within its literal; a hole's value with a point is matched as a called subroutine, not `(?:X)`; the later of two
points in one sequence decides where the search resumes; a negative lookahead tries every inner path its points
leave; the domain pattern keeps control; a match is a path; `A?::B` lexes `?:` then `:`; the OBSERVATION's two sort
readings; a program's own binding hides a `{*}` name; the colon-run reservation and `...` as the manager's readings.

## OWNER QUESTIONS LEFT

colon-lexing (`x?::y`, the doubled-colon slip `month::"12"` inside a condition, whether `::` may begin an operand);
bare-label-pattern, namespace-construction, tuple-parts, zero-bound-alone, restriction-limit-spelling, the explicit-
default spelling inside a computed value; `(*COMMIT)`/`(*PRUNE)`/`(*THEN)` parked (HELD150: counts unchanged). New
for the owner's eye (the manager tells him, R-2): the skip-fail idiom is not expressible with a confined `::`.
Not in the dispositions, not applied: review r150 RULING-8 (NOTED, a drift map for the next fold) and RULING-9 (a DOC
nit, "the label's domain" at first use).

## EVIDENCE AND COMMANDS

Run from the worktree root /home/pcrec/projects/pcrec/worktrees/predfix150:
- `timeout 900 python3 -I -B docs/dev/lanes/predfix150_evidence/predfix150_model.py` -> last line
  `predfix150_model: 14 checks, 0 failed` (exit 0); output committed as predfix150_model.out.
- Sabotage: `PREDFIX150_SABOTAGE=sN` for s1..s14: each run fails exactly its own check, exit 1
  (predfix150_sabotage.out).
- predfold1202g_model re-run inside SUCC150: as committed it crashes in NOGOBACK1202G (its parser reads one program
  at the line end; this lane's lines carry controls), last line `AttributeError: 'NoneType' object has no attribute
  'group'`, one FAIL (SUCC1202G) before it; with NOGOBACK1202G removed from its run list: `predfold1202g_model: 10
  checks, 2 failed (SUCC1202G, R1_1202G)`; every line declared by its text in predfix150_succ_decl.tsv.
- `python3 -I scripts/pred_doc_lint.py` -> `pred_doc_lint: checks passed 12962, failed 0`.
- `make -s test-plan-lint`, `make -s test-doc-lint`: green (run before lanecheck).
- The fold scripts, each run once: fold.py, details_fold.py (r150), fold2.py, details_fold2.py (R-1), fold3.py (R-2).
- The review: docs/dev/reviews/2026-12-02-r150-predfold1202f.md (+ directory), INDEX line.
- Evidence directory: docs/dev/lanes/predfix150_evidence/ (its CLAUDE.md lists the files and known limits).
