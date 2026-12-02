# predfold1202d report

## STATE AT HANDOFF
STATE: stopped. The brief's PREMISE TEST failed at the lane base 195549592 (branch lane/predfold1202d), so by its STOP RULE
nothing was folded and no predicate document was edited. Rulings file docs/dev/lanes/predfold1202d_rulings.md was
empty at the stop: last R-n applied: none.

Premise as briefed: pred_doc_lint "failed 0" and predfold1202c_model's last line "5 checks, 0 failed" at the base.
Found at 195549592:
- `python3 -I scripts/pred_doc_lint.py`: "checks passed 12577, failed 1"; the one failure is
  `L5 docs/design/plan_row_bodies/COND-FAMILY.md:15049: record tags: core/principles/source-terms-diagnostics names no piece, section or previous tag`
  (the new RULING entry's tag names the piece this lane is to create; item 1 would clear it).
- `python3 -I docs/dev/lanes/predfold1202c_evidence/predfold1202c_model.py`: "predfold1202c_model: 5 checks, 2 failed
  (SUCC1202C, DOMAIN1202C)". FAIL lines:
  `FAIL SUCC1202C: 37 differing, 11 undeclared, 7 declared but not seen (its reds: SUCC142, DOMAIN142, BLOCKS142)`;
  `FAIL DOMAIN1202C: ['extractor: add_rulings: 2 items (dry run); RULING entries with no words: 2']`.

Cause, bisected: with docs/design/plan_row_bodies/COND-FAMILY.md alone checked out at 41c4fe113 (the predfold1202c
merge record; the rest of the tree at 195549592) the same model prints "predfold1202c_model: 5 checks, 0 failed"; the
file was restored to 195549592 afterwards (worktree clean). So both reds come only from the seven record entries
appended after 41c4fe113 (d9b9568ac .. 195549592): the two new RULING entries (zero-count-accept via M-6, and
source-terms-diagnostics) are not yet cited, and the extractor reports "no words" for both (their quoted words read
"His words to main, verbatim (docs/dev/pred/from_main.md M-6): ..." and "His words, verbatim: ..." — whether the
no-words reading is the extractor's form or the record's form was not settled). At 41c4fe113 lint is "failed 0" too.

Reading: these are the reds this fold is meant to clear, so the premise as written (green at the base) is wrong for
this base rather than signalling a broken tree. Proposed restart: either re-word the premise as "the reds are exactly
L5@source-terms-diagnostics, SUCC1202C, DOMAIN1202C (no-words 2), declared by the successor" or rebase the lane brief
on 41c4fe113's green and let the successor declare these three by their FAIL-line text. Also wanted: a ruling on
whether the extractor's "RULING entries with no words: 2" is a record-format defect (fix the record) or an extractor
gap (declare it).

## RULINGS FOLDED
None (stopped on the premise test before any fold). Owed to the restart: source-terms-diagnostics (principle piece
core/principles/source-terms-diagnostics; links from core/diagnostics/errors and core/diagnostics/warnings; diagnostic
pieces checked against it); `eval` into `pcrec` (manager-settled); the history line for zero-count-accept on
core/holes/count.

## MANAGER READINGS TESTED
(R1) can-never-match as emptiness of the joined automaton: untestable here, not run (stopped before the item work).
(R2) `eval` moving changes no printed answer: untestable here, not run (no move made).

## ANSWERS CHANGED
None. No predicate document was edited; no printed answer moved.

## WHAT MOVED
Nothing in docs/design/predicates/. Only this report is committed on lane/predfold1202d.

## DRAFT READINGS ADDED
None.

## OWNER QUESTIONS LEFT
Unchanged from the brief, none touched: sequence-mark; tuple-parts; zero-bound-alone; restriction-limit-spelling; the
explicit-default spelling inside a computed value.

## EVIDENCE AND COMMANDS
All from the worktree root /home/pcrec/projects/pcrec/worktrees/predfold1202d:
- `timeout 120 python3 -I scripts/pred_doc_lint.py` -> "pred_doc_lint: checks passed 12577, failed 1" (the L5 line above).
- `timeout 230 python3 -I docs/dev/lanes/predfold1202c_evidence/predfold1202c_model.py` -> "predfold1202c_model: 5 checks, 2 failed (SUCC1202C, DOMAIN1202C)".
- Bisect: `git checkout 41c4fe113 -- docs/design/plan_row_bodies/COND-FAMILY.md`, the same model -> "predfold1202c_model: 5 checks, 0 failed"; then `git checkout 195549592 -- docs/design/plan_row_bodies/COND-FAMILY.md` (status clean).
- A `git archive 41c4fe113` copy under /var/tmp/pcrec-pcrec/scratch/predfold1202d/base41c: pred_doc_lint "failed 0" (the model needs git history there, so it was not run in that copy).
