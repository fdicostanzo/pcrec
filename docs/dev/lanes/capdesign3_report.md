# Lane capdesign3: the captures design ([ENG-TDFA] U4), text repairs from review r356

## Summary

`docs/design/dfa_engine/fixcap_design.md` carries F1 to F8 as ruled; no ruling contradicts the trial. No product code. F1 and F3
were tried in a scratch copy (`capdesign3_evidence/trial3.patch`, 23 hunks on main 0dbf6dbb9) and compared with main's compiler (`same3.txt`):

| population (compiled by both) | split | newly refused | not split, yet moved |
|---|---|---|---|
| census, 6,740 patterns, `--tune` 0 / +2 / -2 | 463 / 461 / 463 | 0 | 0 |
| the 5,815 byte patterns read as utf8, same tunes | 432 each | 0 | 0 |
| 60 patterns of the reviewer's kind | 39 | 0 | 0 |
| those under 53 compile options (3,180) | 1,481 | 0 | 0 |
| control: the previous trial, the 60 patterns | 39 | 7 | 7 |

## Decisions

1. F1: the split is decided in `compile_driver` at T3 (`pflw_rows[]`), whose walk moves above the choice of the lowering; the
   lowering is picked from that value (§4.2). Under `-fprefilter-collapse` only what it collapses is declined.
2. F3: a split that crosses a cap is dropped before anything is recorded and the compile starts again as today's first attempt:
   a new row `decline-split` (§4.2). Two census patterns take it, at `--tune=+2` only (`(\p{Xwd})x`).
3. F2: `match_form` stays NULL. The caller's reader must test `chosen`, not "is it split": a late writer turns never-matching
   splits into DFA artifacts (`(a)\b(b)`). My trial had this wrong once; the check caught it.
4. F4: the reader table is in §4.2; `pfc_wanted` is right as it is: after F1 it is an input of the decision. F5: sizes measured
   again as in the design's table (text, rodata, data): x5.3, x2.7, x1.7 (r356: x4.87, x2.47, x1.64).
5. F6: a pattern confirmed above 1.2 goes to the owner whatever its cell says; a cell whose floor is above 3 % decides nothing.
   On made-up results a 3 % class loss is seen reliably only when the noise is about 2 % a pattern or less (`rule3.txt`).
6. F7, F8 as proposed; register row 7a rides with U4d. Page: three questions, 58 lines as before (825 -> 866 words). The summary's add. 5 sentence is shorter, to fit its cap.

## Checks run

- `stamps3.py`, 471 patterns at three tunes: every split artifact has the previous trial's text, `match_form` aside, so the
  design's counts still hold; match-here's C text is today's on 463 of 463; `match_form` NULL on 463 of 463.
- Clean: `make test-doc-lint test-plan-lint test-spec-history`, `summary_lint.py --drift` (two others drift, not from here), `scripts/lanecheck`.
- Not run: `make test` (no product change); any timing; answers against libpcre2 (same text as the trial r356 tested). OWED: nothing.

## State at handoff

Complete; docs and evidence only. Rulings file: empty. Next: main re-checks U4d's text (§4.1, 4.2, 4.5, 6), then the owner's page.
