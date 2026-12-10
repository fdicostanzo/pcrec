# u3bdfix2 report: review r207's rulings applied to checkers.md (3d-B / 3d-D), REVISION 12.4

## Summary
Lane u3bdfix2 (opus), 2026-12-10, branch lane/u3bdplan (the existing worktree `worktrees/u3bdplan`). Brief: apply review r207's Manager rulings (`docs/dev/reviews/2026-12-10-r207-u3bd.md`) to `docs/design/checkers.md` REVISION 12.3, making 3d-B ready for a build-go request.

- MERGE: `git merge --no-ff main` (main 5c286f04c + a58fb237d: r207 filed, s3909tri merged) was clean, no conflicts.
- RESULT: `checkers.md` is REVISION 12.4 (status line, a new "REVISION 12.4" header paragraph, and inline fixes marked `[r207 U3BD-n]`). Every FIX-NOW and DOC item is applied (table below). 3d-B now carries its BUILD PLAN. 3d-D is marked DEFERRED at the top of its section, and its guard, fact, F-8 verdict and acceptance hooks are corrected so the deferred record is right.
- CONTROLS: every PASS that rested on a control that cannot fail on its population is now re-stated per control. F-7's pin/pinb legs were re-drilled at each row's own offset (F-7b, queue job `200-u3bdfix2-drill5`, green): 0 wrong on 21 moving fact-HOLDS rows; `pin:noreseed` red on 21 of 21; `pinb:noretest` red on 6 of 9 reachable rows (identical, and so counted out, on 12); gF red 4 of 4 on both models.
- `make -s test-plan-lint`: PASS (488 rows, 0 violations).
- Evidence: `docs/dev/lanes/u3bdfix2_evidence/` (README there).

## Fixes by finding
| id | ruling | where in checkers.md (3d-B / 3d-D) | what changed |
|---|---|---|---|
| U3BD-1 | FIX-NOW (deferred text) | 3d-D scope column, THE FIX, RS-3 census sentence, MOVERS, plants, F-8 (d) | The guard is now `cand_finish_of(cx) == CAND_ROUTE_DFA` (the finisher's route). 12.3's `cand_route_of` guard is shown true on a hybrid, with r207's repro. The in-scope bounds (38 default / 48 lever) are re-stated as the corrected guard's own bounds (they are by the RX_ENGINE stamp). "Twice over" is corrected to one conjunct. The text says which arm `lka-pos` is in scope in. S-NEW-14 is re-aimed, with D32/D33/D34/D01/D17 as its REACH candidates, and F-8's 25 hybrid rows are relabelled. |
| U3BD-2 | FIX-NOW | 3d-B scope column; BUILD PLAN B-6 / C-B1 | Cites compile.c:3315-3317 as the reason a hybrid is never primed. Adds the build assertion `pcrec_dfa_primed(d) && cand_finish_of(cx) == CAND_ROUTE_VM` -> internal error, with its control (a product-lowered hybrid plant) and a two-edit sabotage row. |
| U3BD-3 | FIX-NOW (deferred text) | 3d-D RS-3 (1)/(2), THE FACT, THE FIX, landing paragraph | The fact is now stated for every handoff position in [hit - K, hit] and for the UTF-8 round-up (`emit_req_move_open` 1137-1158). (1)/(2) are qualified "at h = hit - K". THE FIX gains the conjunct "RECOVER is not `landing`", so the precondition is vacuous by construction. |
| U3BD-4 | FIX-NOW | 3d-B predicate's four readers; BUILD PLAN B-4 / C-B2 | The widened agreement check walks `pcrec_dfa_seed_of` over `pcrec_dfa_seed_rows` (dfa.c:4310, 4181). It gets its own sabotage row with a primed witness, and a control that shows the widening is what reaches. Correction to r207: S4252 is not this check's row, it is anchored beside it on the edge fold. A grep finds 0 rows on the check today. |
| U3BD-5 | FIX-NOW | 3d-D F-8 verdict + new "F-8 RE-STATED" item | Re-stated on the FIX's population: 12 CT_CAND arm-rows (4 plain / 6 viewed-by-class / 2 edge-entry). SKIP is byte-identical on 15 rows. D15/D29 are dropped from the control count (8 -> 6), and the 6 real reds are CT_LOWER. KEEP 0-wrong on CT_CAND is declared to have NO reaching control. No re-drill, because 3d-D is deferred. |
| U3BD-6 | FIX-NOW | 3d-B F-7 verdicts re-stated + F-7b | (a) Re-drilled pin/pinb at the row's own signed offset (patch5.py). (b) Shapes reached: plain/by-class plus 1 viewed (F-7b) and r207's 3 viewed rows. Edge-entry and premise (m) are stated as hand-execution / argued. |
| U3BD-7 | FIX-NOW | 3d-B scope column, MOVERS verdicts, F-7 verdicts; C-B4 | (a) The scope claim now rests on `lever primed by engine` plus r207's UTF-8 sample. "Any `vm` moving is RED" is withdrawn as evidence and kept as BUILD rule C-B4, with a control. (b) `pinb:noretest` as 12.3 ran it is declared NO REACH. At the own offset it reaches 6 plain rows, but it does not isolate the fall-back, so kind (3) rests on Lemmas O1/O2. |
| U3BD-8 | FIX-NOW | 3d-B MOVERS anomaly (1); questions; BUILD PLAN B-5 | `census-unread` is CLOSED: length-fold machines, `fresh_fact3.py` HOLDS (vacuous), re-run by this lane (`out/fact3_lengthfold.tsv`). The mover list is 148. The fact-reader requirement (length-fold form) is in B-5. Q2's count is corrected (11 primed bench patterns, 13 artifacts). |
| U3BD-9 | FIX-NOW | 3d-B COST/BENEFIT table; B-8; question `unmeasured-movers` | All nine patterns are listed per regime, with the row, figure and covering outcome. Six FASTER cell-regimes move unmeasured. B-8 measures them before the acceptance. |
| U3BD-10 | DOC | (a) table row + five kinds; (b) cites; (c) six new table rows; (d) 3d-D cost bracket; (e) questions renumbered; (f) whole-form sentence | All applied. |
| U3BD-11 | FIX-NOW | ACCEPTANCE item 1 + header, residue, 3d-D cost | The binary is K182 + 3d-A + 3d-B + 3d-C. `lka-pos`'s expected figure is stated: about x1.15-x1.18 at the cell, x1.32 on the dense subject (HAND). |
| U3BD-12 | DOC | cost table, residue | `asr-lb-varwidth` is described as "shrinks, still named" and added to the expected candidates. alnum36 short's x1.14 is marked as the 3d-A-only prediction. |
| COST-7 | NOTED | 3d-B fact paragraph; question `en-or-fresh-row` | One-line pointer added. No plan.md row exists for RS-13's PLAN, so filing it is a question for the manager. |

## Controls
Each control the rulings named, with its re-stated or re-drilled verdict:
- F-7 HAND leg (the row every mover takes): 0 wrong on every fact-HOLDS leg. PASS per control: `hand:plaintext` red on 7 of 11 by-class rows, `hand:noretest` red on 6 of 13 plain rows (from u3bdplan's raw rows, `out/drillB/`).
- F-7 pin/pinb at offset 0 (12.3): NOT EVIDENCE (the wrong model). RE-DRILLED as F-7b: `docs/dev/lanes/u3bdfix2_evidence/scripts/{patch5.py,row5.sh,drill5.sh,200-u3bdfix2-drill5}`.
  - Command: `scripts/boxqueue add --name 200-u3bdfix2-drill5 docs/dev/lanes/u3bdfix2_evidence/scripts/200-u3bdfix2-drill5` (state: green).
  - Verdicts: `python3 -I scripts/tab5.py ... > out/drill5/table.txt; python3 -I scripts/verdict5.py out/drill5/table.txt`. The rule was fixed in verdict5.py's docstring before the run.
  - Verdict lines (`out/drill5/verdict.txt`, committed):
    - `RULE 1 wrong on every moving HOLDS leg: 0 -> PASS` (25 HOLDS rows; 21 move; 4 never move: a18 a25 a29 a31)
    - `RULE 2 pin:noreseed identical (cannot fail) on 0 rows; reachable 21; red on 21 -> PASS`
    - `RULE 2 pinb:noretest identical (cannot fail) on 12 rows; reachable 9; red on 6 (v8 v9 a26 a27 a28 a34) -> PASS`
    - `RULE 3 gF red: pin 4 of 4, pinb 4 of 4 -> PASS` (w5 was green at offset 0)
  - Caveat: `pinb:noretest` does not separate fall-back landings from candidate landings, so kind (3)'s accept read stays on Lemmas O1/O2.
- F-7 `pinb:noretest` as 12.3 ran it: NO REACH (re-stated; not PASS).
- C-1 "non-primed / `vm` moving must be 0": NOT TESTED by the plant (re-stated; it is the plant's own property). The scope rests on `lever primed by engine: {'dfa': 205}` plus r207's UTF-8 sample of 442. The rule becomes BUILD check C-B4, with a control.
- F-8 SKIP control: NOT TESTED on the FIX's shape (re-stated; no re-drill, because 3d-D is deferred). Its reach was 6 composed CT_LOWER rows, not 8.
- `census-unread` fact reading: `fresh_fact3.py` re-run inline on the three artifacts plus a control (`out/fact3_lengthfold.tsv`): HOLDS 3 of 3, control unchanged.

## Build plan for 3d-B
The plan is in checkers.md, "3d-B BUILD PLAN (REVISION 12.4)". In short:
- Fail-fast census, in one line: 148 movers, all HOLDS, 0 FAILS, 0 vm primed. Not empty, so no stop.
- Units, in order:
  - B-1 one predicate (R-1)
  - B-2 reseed cell helper (R-4)
  - B-3 replay helper (R-3)
  - B-4 widened agreement check (C-B2)
  - B-5 the fact, unread, with product_check's letter that reads the length-fold form (R-2)
  - B-6 scope assertion (C-B1)
  - B-7 3d-B proper (lever bytes only, no abi step)
  - B-8 counter run on the six unmeasured FASTER cell-regimes before the inbox request
- B-1..B-3 are answer- and byte-identical refactors. B-4..B-6 add checks and move no byte.
- Checks:
  - C-B1 the scope assertion (control: a product-lowered hybrid plant; two-edit sabotage row)
  - C-B2 the widened agreement check (control: a plant dropping the seed-column marking must fire on a primed witness, and must NOT fire the old loop; new sabotage row with a primed witness)
  - C-B3 the 148-mover list
  - C-B4 no `vm` artifact moves (control: C-B1's plant)
- Cells: the per-regime table in the cost item.
- What the owner is asked to approve: build B-1..B-7 lever-only, accept the stated costs, run B-8, then THE ACCEPTANCE at the K182 + A + B + C tip.

Open questions for the manager (in checkers.md, each with a leaning):
- `walk-short-move`
- `pinned-reach`
- `seeded-k-neg`
- `refactors-first`
- `unmeasured-movers`
- `en-or-fresh-row`
- `scope-assert-site`

Settled: `3dD-defer`, `census-unread`, `hybrid-3dD`, `recheck-size`.

## STATE AT HANDOFF
- STATE: done. Branch lane/u3bdplan; commits after the merge: WIP scripts, re-drill evidence, 3d-B fixes, REVISION 12.4, this report. Tip named in the handback.
- Validation: `make -s test-plan-lint` PASS. Job `200-u3bdfix2-drill5`: green, read, verdicts committed. Nothing owed. No queued jobs left.
- No rulings file named in the brief. Nothing outside the worktree was written except scratch under `/var/tmp/pcrec-pcrec/scratch/u3bdfix2/`.
- Not done (out of scope): no code. No re-drill of F-8 (3d-D is deferred). The plan.md row for RS-13's PLAN is the manager's (`en-or-fresh-row`).
