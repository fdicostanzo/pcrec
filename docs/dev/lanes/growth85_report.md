# growth85: the growth check's one red cell (cloud run 52487891866, main1229, 216d80156)

## Verdict: (a). An intended change made the text a little larger; the cell's number sat 5 bytes under the limit.
- Red: `spine/alt_lit@70586` (shard 85/96), "509302 bytes of emitted code (limit 500000)". The run is complete: the only
  other red job is `gather`, which repeats that line. 509302 is a figure of the refused compile that did not change
  (132a851ef reports 509302 at n=70586 too, one unit past its own edge: 509309 at 70587), so it is not the growth.
- Commit: a4f5dba4b "a span's end is stored as unsigned" (D241 repair 1; D245 rules it in for every DFA artifact).
  Checked directly at 70586: its parent emits 499995 bytes of code, the commit refuses. The merge 4ef20844c is not the
  cause: both its parents refuse.
- The text, written by `span_store` / `pcrec_span_slot` (`src/gen/emit_dfa.c`):
  `capture_spans[0][1] = (ptrdiff_t)match_end_position;` became
  `*(unsigned __PTRDIFF_TYPE__ *)&capture_spans[0][1] = (unsigned __PTRDIFF_TYPE__)((ptrdiff_t)match_end_position);`
  (+60 bytes), the same in the match-here writer (+60), and `<p>__step` reads it back the same way (+84).
- A constant: no per-branch or per-state growth. Whole file at n=100 / 1000 / 10000: 35368 / 44503 / 152603 before,
  35572 / 44707 / 152807 after (+204 each). Counted code at n=10000: 76826 to 76946 (+120; the `__step` line does not
  show in the count). The edge form has no match-here machine, so there it is +60.
- 5 bytes of slack + 60 = 55 over; each alternative costs 7 bytes of counted code (the pattern literal): 8 fewer.

## Caller-visible loss (named)
`0x|1x|...` with a main(): largest accepted 70586 before, 70578 now. Without a main(): 70702 before, 70694 now.
So 8 alternatives of this shape compiled before and are refused now. Patterns that stay accepted can also step down a
size rung: at n=70578 the old artifact kept the premultiplied table, the new one is "indexed".

## Change
`tests/growth/cells.tsv`: 70586 to 70578, by the harness's own rule (largest n that compiles with a main(), one past
refused: bisected with the default build), with its reason; the twin-without-main figure in the comment re-measured
(70695 refused; it said 70707). Twin cell stays 70773. `tests/ci/cloud_growth_shards.tsv`: the id renamed.
No limit raised; no edit under src/ cli/ lib/ memfn/.

## Validation
- `run_growth.py --cells spine/alt_lit@70578,spine/alt_lit_past@70773`: rc=0, 10 passed, 0 failed.
- The old number on the committed tree before the edit: `spine/alt_lit@70586` FAIL refused, rc=1.
- The 70578 matcher, built by hand: `0x` and `70577x` match, `zz` does not.
- `run_growth.py --shard-check`: PASS, 1618 cells exactly once.

## Limit cells near a limit
NFA-state and VM-node edge cells sit on exact counts; emitted text cannot move them. Emitted-code cells (cap 500000),
accepted artifact's slack now: `alt_cap_emit@799` 845, `cat_grp_emit@1007` 289, `named_emit@990` 185 (all three within
0.2 %, all VM artifacts, unchanged by a4f5dba4b); `calls_ring@22` 28474 (5.7 %), `calls@14` 65596; `lm_alt2`,
`star_rep` far; `lm_cat`, `lm_cls` print no size warning, so under 250000. Each of the three near ones goes red on a
fixed text growth above its slack. This cell has now moved three times in a week (abi 117, the reverse floor, this).

## STATE AT HANDOFF
STATE: done. Branch lane/growth85. Rulings file: empty, nothing applied. No owed runs; the cloud growth kind has not
been re-run at this tip. Borrowed trees returned.
