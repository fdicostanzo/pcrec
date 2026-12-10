# Critic cost, round u3bd (r207)

## Findings


### COST-1 (SUSPECTED, design/speed; effort small; blast: THE ACCEPTANCE's outcome (ii-u))
3d-B's cost/benefit lists six cells, but R/raw/cells.tsv (and `== CELLS`) shows NINE bench cells whose NEXT changes under the plant: also `reach-dense` plain (none -> handoff, K 0, fact UNREAD), `grow-nlb-x300` plain (byte-class -> handoff, HOLDS), `grow-lb-a300` plain (memchr -> handoff, HOLDS). In the text: a300 appears only in 12.2's MEASURED item (x0.99 with 3d-B, not in the cost item); nlb-x300 only as the residue (x2.14, "after A and B", defensible); `reach-dense` is named only as "the seventh bench cell" in the census-anomaly paragraph and open question 6, with NO figure under the handoff row (its x0.89/x0.21 are 3d-A's fold, and it has no synchronizing class, so the 3d-B walk on it is the fold's case, unmeasured). It is in no benefit list, no PREDICTED list. If the build admits it and its ratio moves above the floor, outcome (ii-u) (unpredicted 3d-caused regression stops step 4) applies to a cell the text never predicted; if it declines, the "all primed cells HOLD" claim is wrong. Confirm by: measure `reach-dense` under `--rehand`, or state it in the PREDICTED list / cost item with the row that will serve it. Cite: checkers.md 1489 (cost item), 1513 (Q6).

### COST-2 (CONFIRMED by text, doc/design; small) THE ACCEPTANCE binary contradicts the 3d-D defer recommendation
Acceptance item 1 (line 1520) builds "K182 and 3d-A..3d-D" at the tip; 3d-D's recommendation (1502) and Q1 say "run THE ACCEPTANCE at the A+B+C tip" / "C+A+B tip". The two cannot both stand: if 3d-D is deferred, item 1, the "3d tip", and the expected-candidates line "`lka-pos` throughput, D's residue" (1517) must read x1.32 (not x1.13) and not "D's residue". The figure the acceptance would name under deferral (x1.32, HAND-from-report, u3slow `noofs`) is also not stated anywhere as the predicted/named figure. Also Q1 says "C+A+B", 1502 says "A+B+C": harmless but inconsistent.

### COST-3 (CONFIRMED, doc; trivial) leftover placeholder in 3d-D cost item
Line 1502: "a DEFAULT mover list (GU1 touched: [the census's default-arm upper bound: 38 in-scope default artifacts, 155 before the scope decision] default artifacts at most)" is an unresolved bracketed drafting note, not prose; reads as "[...] default artifacts at most". Numbers match summary.txt (603/155/38 default, 667/117/48 lever) so only the form is wrong.

### COST-4 (CONFIRMED, doc; small) open-questions numbering and Q2/Q6 and Q3 consistency
(a) Two items numbered 6 (`census-unread` and `refactors-first`), then 7 `recheck-size`: list is 1..6,6,7; slugs themselves are unique (3dD-defer, walk-short-move, pinned-reach, hybrid-3dD, seeded-k-neg, census-unread, refactors-first, recheck-size). (b) Q2 says "no bench cell is fact-FAILS (all nine primed cells HOLD)" while cells.tsv has 11 distinct primed cells (10 HOLDS + reach-dense UNREAD) and Q6 itself says reach-dense may be fact-FAILS; Q2's "nine" is 12.2's stale count. (c) Q3 "all 146 movers go to handoff" vs summary "PRIMED NEXT CHANGES: 148 (146 HOLDS + 2 unread)": Q3/Q2 use 146, Q6 uses 146 or 148; the text's own 3d-D-style "mover list fixed at 146" is not final until Q6 resolves.

### COST-5 (CONFIRMED, doc/design; small) benefit stated as served while cells stay above the floor
After 3d-B, `asr-lb-varwidth` is x1.10 (and, per 12.2's MEASURED, a300 short x1.10 under A alone), above the floor x1.044, so row 2 will still read it SLOWER (named under outcome (i), b154 ratio x20 not exceeded). The cost/benefit item presents x20.18 -> x1.10 as the largest benefit and the "Expected candidates" list (1517) omits it; the acceptance's outcome table (i) does cover it (named, step 4 proceeds) but the bench-terms statement should say "shrinks, still named" as 3d-D's item does for lka-pos. Same for the known utf8 limit: x1.10 sits inside the ledger's utf8 null p95 9.2-11.3%, so the acceptance cannot tell it from noise either way; unstated at this site. Also: `grow-lb-alnum36` short, the PREDICTED-LIST cell, is predicted x1.14 "under 3d-A" only; its figure with 3d-B's row (NEXT memchr -> handoff) is not given (only large x0.82/x0.69), so the predicted ratio is for a tip that is not the acceptance's tip. Named either way (list is by cell), but the "predicted before data" claim is weaker than stated.

### COST-6 (CONFIRMED, doc; small) wording contradicts the cells table
Line 1489: "Their WHOLE forms (`(?:...)\z`) take `rev-end` and no handoff (K none): 3d-B does not touch them." cells.tsv rows 36-37: `end-lb-c-z` WHOLE under `-fno-rev-end` is K -2, memchr-bounded -> handoff (the same sentence earlier says "both forms"). The claim is true for the other five cells only.

### COST-7 (SUSPECTED, process; small) RS-13 PLAN row not carried
r202 ruling (lines 274-275): "RS-13 FIX-NOW text + PLAN (the EN walk is untested code; trigger `en-or-fresh`...; until then 3d-B keeps s0-fresh". The 3d-B text quotes only "until then 3d-B keeps s0-fresh" (substring of the record: accurate) but neither the trigger `en-or-fresh` nor the plan row appears in the 3d text or the open-questions list (grep count 0 for `en-or-fresh` in the 3d-B/3d-D text and questions). It is the manager's PLAN, so omission may be fine, but the brief asked every handed-to-manager item to be listed; no slug. Leaning: add one line pointing at the plan row.

### COST-8 (CONFIRMED sound, note) 3d-D defer argued in the acceptance's own terms
x1.13 > floor x1.044 (D206 add. 4), so under row 2 lka-pos is named with or without 3d-D, b154 also read it SLOWER (reading (b)), so outcome (i) names it and step 4 proceeds; ranking GU1 (3d-D moves default bytes) outweighs a GU2 gain that does not remove the naming: the argument is sound and is in the acceptance's terms, but it is never stated in GU-ranking words, and see COST-2 for the figure/binary inconsistency.

### QUOTES verified word for word
- D206 addendum 4 "parity-naming: b", the floor-source quote ("floor-source: x1.044, Part C's program-identical p95 against the immediately previous window (...) \"about 1.04\"); Part B's months-apart figure is not the floor"), the Part C 684 / 1.1-4.4% / x1.044, Part B 18 lines / median x1.017 / p95 8.4%, the utf8 9.2-11.3% limit, and the readings (b)-(e) incl. alnum36 short "x1.14 under 3d-A": all MATCH decisions.md at 5c286f04c (line 10407). "max 15.4%" (Part B) is not in D206; not checkable here (ledger not in scope). The r201 header quotes (C-4, M-3 five items, "B-14, M-4, G-2: DOC") cannot be checked word for word: r201 is on the denylist; the M-3 content agrees with D206's record of it.
- r202 RS-13 quote "until then 3d-B keeps s0-fresh": substring of r202 line 274 ("..., as the note leans"): ACCURATE. "9,120 of 9,255 machines EN, EN = s0-fresh on every one": restart_theory.md 776-777 "the two agree on every machine": ACCURATE.
- Manager brief's "RS-1/RS-2/RS-3" gate: the text names RS-1 (parked rows not gated), RS-2 (scope column) and RS-3 (landing read set) in 3d-B/3d-D: present.


## PROBED-AND-HELD

- 3d-B six cells: all six plain forms primed, fact HOLDS, NEXT -> handoff per cells.tsv (6 rows checked); K values match text.
- floor x1.044 / D206 add. 4 quotes (checked word for word); census counts 603/155/38, 667/117/48, 146/148 match summary.txt.
- numbering/slug uniqueness: slugs unique (8).

## End
CRITIC COMPLETE
