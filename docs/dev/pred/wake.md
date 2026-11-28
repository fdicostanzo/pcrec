# Predicate-language manager: wake-up brief

Rewritten 2026-11-28 (late), in the eleventh predicate-manager session, WHILE QUESTIONS CONTINUE. Nothing is in
flight: no lane, no round, no cron, nothing in the box queue. Committed docs win on any disagreement.

## State

- Branch `lane/pred-rev28` (worktree `worktrees/pred`); pred_doc_lint failed 0; plan-lint and doc-lint green.
- ON MAIN (merged by main at 0e9b4366c, P-37, pushed): the fold of eleven rulings of 2026-11-28 (lane
  predfold1129), review r114 (28 findings, all accepted), its fix lane predfix114. Main merged back into the
  branch. Worktrees predfold1129 and predfix114 are main's to prune. Next free review number: ask main (r115 was
  next after r114).
- RULED 2026-11-28 and IN THE DOCUMENTS: reference-example-checked (stands), named-list-body-read,
  label-names-gate, argument-is-gate (ENDS the strong lean no-path-through-argument; its 40 marks are gone),
  part-of-argument (lines 1-4; a placed path has no implicit label), last-placement, same-path-last, his
  correction on stacked labels (ordered, not equal), `[p = [(=) = rx]]` as `[p = rx]`, list-opens-one-step, a list
  that passes nothing is a compile error, branch-in-loop (error for now; last-pass reading parked).
- RULED 2026-11-28 and NOT FOLDED: **group-over-hole** ("agree with lean": a group exactly around a hole is the
  gate's name, as `[g = A]`). A direct fold was tried and taken back: the in-force model predfix114_model.py has
  the printed reading in its engine (SWEEP114, ERRSWEEP114 red on the moved lines), so it needs a successor
  model. It goes into the NEXT FOLD LANE (opus) with whatever he answers next. The record entry lists what to
  fold and two manager's readings to test.

## What paths are now (the documents win)

- Every crossing into another definition (a binding used, a macro called, a parameter placed) is a GATE: one
  step, never skipped; its name is the label written directly on it, else the thing's own name (an implicit
  LOCAL label; only for a binding or argument, not for a placed path). Only a label over text written right
  there may be skipped. Stacked labels are ordered steps. An export list is no step and flattens on purpose; a
  label under a list cannot be reached from above the list.
- A plain read reaches the last placement written before it; one-path counts distinct FULL PATHS (the same path
  twice reads the last; two different paths are an error naming both); group questions read every placement.

## The question queue (one per turn; each carries its DFA category)

1. **gate-beside-direct-branch** (r114 F7), ASKED 2026-11-28 late, unanswered when this was written:
   `[n = (P | /a(?<d>\d)/)] & (n.d: <5)` is printed legal and reads P's `d` behind its gate. My lean: an error
   naming `n.P.d`; the writer opens the gate with `[(=) = P]`. Both readings are run (model switch BRANCH114).
2. TO TELL him (r114): F8 a reference argument placed twice now reads the last by last-placement while
   reference-call still says an error at the call; F14 a label the caller writes in an argument (`B([a = A])`)
   makes the body's `rx.g` an error (`rx.a.g`); F10 the caller's shorthand `isodate.year` when the body places
   only a path (undecided).
3. Later: a call mark for a reference; `!A` on a consuming pattern as `(?!A)`; a lookbehind spelling; a warning
   where a read after two placements reaches only the last; F9 (a parameter named like the `rx` module); the
   parked "declared label interface" and r114 F25-F27 (one stated gate rule, one definition of "inside", one
   node-by-name table).
4. Older, from the documents (`scripts/entry -g . -p predicates --state open`): the map's open edges;
   export-choice; any-case-body; numbers in a loop; optional-edges; quantified group; default-set members;
   positional.

## Lessons (mine to keep; rules went to main in P-37 as proposed skill edits)

- A "single ruling, direct fold" that MOVES A PRINTED LINE is not direct: the in-force model's sweeps go red and
  it needs a successor model. Before choosing a direct fold, run the newest model after the edit (2 s); if a
  sweep reddens, record only and batch the fold into a lane.
- Tellings: a derived answer I told him was wrong three times today (stacked labels equal; `Y.c.a.h` legal; a
  label and a list in either order). Derived answers are shown as examples with paths, and I grep the record
  for a later refinement of any older sentence I lean on.
- He supplies the deciding premise; state the rule my lean rests on in the question.
- The hook blocks every `cd X && ...` chain, scratch included: `(cd X && ...)` or absolute paths.
- Lanes are told to reply to `main` (the launching session's name), not to a lane name.
- Three pre-delivery checks: `python3 -I scripts/pred_doc_lint.py`, `make -s test-plan-lint`,
  `make -s test-doc-lint`.

## READ, IN THIS ORDER, next session

1. The skill; the memory index to its END.
2. This file; `from_main.md`; `to_main.md` from P-37.
3. The record from "2026-11-28 OWNER RULING — reference-example-checked" to the end.
4. core.md pieces core/labels/rule (gates, paths, one-path, group-node, list-over-label, kinds),
   core/labels/paths/placed-part; parked branch-last-pass.
5. `journal.md` from "2026-11-28 — eleventh session".
