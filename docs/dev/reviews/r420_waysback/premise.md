# premise: findings

## Findings

Method: the table filled as that day's code and spec read, then run on the pre_k* compilers.

### The answer in one table

"Day before" = the parent commit of each fix. Runs: `R/kit/rows pre_kNNN -- PATTERN`, and `ways.one()` of the unchanged ways.py on the `pre_*_L0` compilers (`R/premise/w.py`).

| bug, pattern | label at `refuse` (trace) | part to blame, present? | cell that day's builder writes | check 1 (unit 1) | check 2 (unit 1) | check 3 as ways.py IS (unit 1) | caught by |
|---|---|---|---|---|---|---|---|
| K177 `[ab]*a[ab]{13}c?d?e?f?` | size, after `drop-premul` | DFA engine, yes | DFA x bytes: no row existed, so `NOT(some reason)` | forces the question, any reason passes | silent: it only reads cells that name a row | **HOLE row**: `--engine=vm` 28,562 bytes, default refused | check 3's comparison; check 1 if the author or a reviewer refuses the reason |
| K179 six nested `{41}` | **other** | DFA engine, yes | DFA x other: `NOT(NEVER_RAISED)`, as the design's own sample line | passes | silent | **`NODEFAULT`: skipped, no row** | only unit 3 (`EVERY_WAY` witness, or a true kind on the limit) |
| K207 seven nested `{7}` | sel1-collapse, then **other** | unroll factor | UNROLL x other: `NOT`; the limit was "a literal alias" of the node limit | passes | silent | **`NODEFAULT`: skipped** | only unit 3 |
| K207 five nested `{7}` | size (code) | unroll factor: by that day's code **not present** (`vm_rungs & 0x10`) | `ROW(UNROLL_RESCUE)` | passes | silent about the unroll factor; reports "PREFILTER, code", the wrong part | a HOLE row, but for the 7 KB prefilter, not the 14 MB unrolling | **no check of any of the three units** |
| K278 `\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}` | overflow, then size | prefilter, yes | `ROW(DROP_PREFILTER)` + the official premise as an excuse, or none | passes | reports it only if the premise is NOT written as an excuse | **HOLE row**, whatever the table says | check 3's comparison; check 2 conditionally |

Unit 1 finds 2 of the 5 for certain, both through the comparison in check 3, which needs no table. Check 2, the check the table exists for, is the sure finder of none.

### PREM-1 CONFIRMED (design; decides unit 1) Check 2 finds none of K177, K179, K207
Section 6 check 2 asks only about parts "whose cell for this kind is a row". K177's cell had no row; K179 and seven-deep K207 arrive with label `other`. Repro, `rows pre_k179 -- '(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}'`: `CANDTRACE fallback other refuse`; seven-deep on pre_k207: `overflow sel1-collapse`, then `other refuse`. In unit 1 the kind still comes from `fit_labels`; the limits column that would correct it is unit 3 ("with the character DFA").
A `NOT(reason)` cell is never tested by anything in unit 1. Change: check 2 must also report a present part with a `NOT` cell unless its reason is an evaluated excuse, and must treat `other` from a numeric limit as an error. Otherwise do not claim K177's class for unit 1. Severity: design. Effort: small in text. Blast radius: section 6, 8.

### PREM-2 CONFIRMED (design) Five-deep K207 is caught by no unit, because its premise was in the spec
On that day `size_term_applies` (pre_k207 compile.c:2357) said "Can the unroll ladder help this attempt at all? A VM program with a counter loop", and limits.md 8.4 paragraph 1c said: "The unroll ladder runs only on a program that has a counter loop at the default unroll factor ... `ab|c` in five nested `{7}` is refused". An honest builder copies that into `present` (or the "count stays the same" excuse). Its limit has the right kind already, so unit 3 does not help either. The plan's "K207: shown" holds for the seven-deep half only.
Check 2 would print "PREFILTER, code" for it (the prefilter is present, no excuse holds), and that is the wrong part: with `-fno-prefilter` pre_k207 still refuses ("at least 1500032 bytes").

### PREM-3 CONFIRMED (design; cheapest gain) ways.py cannot see K179 or K207, though section 12 leans on it as the independent control
Two causes, both in ways.py:
- `UNR`, the unroll alternatives, is defined on line 14 and never used (`grep UNR ways.py`: one hit). On pre_k207_L0 `--unroll=1` needs 32,723 bytes of code, and with the limit at 33,123 the default is refused; ways.py compares with `--engine=vm` at 14,137,252 instead.
- `one()` returns `NODEFAULT` when the default is refused with raised byte limits, before asking any alternative. That is exactly K179 (`--engine=vm` compiles) and seven-deep K207 (`--unroll=1` compiles). 527 of 7,647 patterns leave this way.
With both mended (a few lines) the comparison would flag all five witnesses with no table, IF such a pattern is in the population; I did not check that the corpus of those days had one. Adding the unroll alternatives will also print the section 8a paragraph 5 cases, which need a listed reason. I did not run a mended copy over the population.

### PREM-4 CONFIRMED (design) What makes check 3 go red is not stated
Section 6 item 3 specifies only "a floor on the number of refusals seen for each thing and kind", i.e. a feed for check 2. Section 12 says it "compiles the other forms by options and compares sizes". Only the second reading finds K177 (sample of 61 population patterns on pre_k177_L0: 3 HOLE rows, all `drop-anchored,drop-premul,refuse`, e.g. `[^\p{bc=L}]` 35,407 against 398,711) and finds K278 independently. But today's tree prints 1,299 HOLE cells at lowered byte limits (24 + 47 + 240 + 13 + 975), so a red rule needs an accepted-groups list, which the design neither shows nor counts in its 190 lines. Also `ways_summary.py` would have filed K177's rows under "all rows used", the group the design calls "too little to matter"; only the byte excess would have shown them.
Change: state the rule: red on a HOLE outside a listed group, with the size excess.

### PREM-5 CONFIRMED (design) "It would have found this bug on the day" credits hindsight
The hole is as old as `drop-prefilter` itself: 24fad37d2 (2026-09-30) already has `!s->dfa_disabled` in the row's condition. That day's author did not forget the case. `docs/dev/lanes/pfdrop_report.md` (lines 30-32) states it as a decision: "The second exclusion keeps `esel_of`'s premise true: a drop rung and a DFA overflow never share a compile." `esel_of` enforced it with an internal error. That author, filling the table, writes the excuse "after a DFA overflow" with that sentence, and check 2 is silent. The list in section 5 lacks this excuse because it was drawn up after the bug was found. "Could not be written without adding a line that a reviewer reads" is true, but the same sentence was already written in the report, the code and the header.
What holds: leaving the excuse out is loud, while a condition that empties a row is silent. And check 3's comparison finds it either way (24 cells at L0).
Change section 8's sentence to: "the comparison would have found it; check 2 would have, if the premise had not been entered as an excuse."

### PREM-6 CONFIRMED (doc, small) Section 3's cell "end mark x states: `sel1-*`" is wrong for the DFA limits
The marked machines are optional: `revend_build_one` (compile.c:835) returns `!d->overflowed`, and its comment says "a decline, never a refusal ... writes no overflow RECORD"; `--list-axes` `rev-end-form` 5 says the same. The cell should read "built only if it fits", like the two rows below it. By reading, only the NFA state limit inside `revend_build_marked`'s own NFA builds could still reach `sel1-*`. A table filled from section 3 starts with a cell that is wrong, and unit 1 has no check that would say so.

### PREM-7 CONFIRMED (doc, small) "Written in three places" is short by one that acts
The three are right (compile.c:1728-1732, select_engine.c:1655, internal.h:4622). A fourth is `fit_seq_legal[]` (compile.c:2598): it has no pair `SEL1_COLLAPSE -> DROP_PREFILTER`, and trial.diff has to add it. Unit 0's line does list "one legal order", so only section 4's count is off. It matters because section 5 keeps that table as the independent statement: here it held the same false premise as the rows.

## PROBED-AND-HELD

- **The plan's own form of phase 3 would not have caught section 4: HOLDS.** The plan's datum is "for each thing and each kind of refusal: the retry row, or cannot be the cause". Prefilter x code and x source are filled by `drop-prefilter` since the day the row landed, and the plan has no check at `refuse`. `now` shows `overflow sel1-collapse`, then `size refuse`, 1,275,719 bytes; with `-fno-prefilter` it compiles.
- **K177 on the plan's form:** that cell would have been empty, as the plan claims; the design's check 1 keeps that much.
- **Unit 3's `EVERY_WAY` witness for K179 and seven-deep K207: HOLDS.** limits.md 3.3.3 paragraph 1 of that day says the NFA limit has "no fallback engine", so the builder writes `EVERY_WAY`; the witness then fails, because `--engine=vm` (K179) and `--unroll=1` (K207) compile it on the pre_* compilers.
- **Counts of section 2: HOLD.** 18 `fallback` rows; 86 limit rows, 47 compile budgets, 3 size caps.
- **`fit_labels`: HOLDS.** Whatever carries no cause, overflow or size mark becomes OTHER in silence (compile.c:2192); K179 and K207 show it.
- **"Costs one walk": HOLDS by reading.** The hand-off's presence is a stored field (`req_handoff_vm`); the dear question (`pcrec_req_handoff_in_vm`) is asked earlier, in `size_refusal`. The walk runs once per refusal event, three times for K278's pattern (the dial positions).
- **Section 3, cells read against the code and found right:** prefilter, exact count and hand-off x nodes (`size_same_nodes_can_help`), islands x product, lookaround's DFA on overflow and size, split on `other`, DFA x bytes. The other cells were not checked one by one.
- "No other site is needed": not settled; I looked only at the writers of the two refusal labels (dfa.c:513, compile.c:128) and found none outside the design's map.
- Cost: under 1,600 compiles by estimate, not metered.

**Verdict.** The table and check 2 do not earn their place by these bugs. The part of unit 1 that does is the comparison in check 3, once PREM-3's two gaps are mended and PREM-4's red rule is written; it needs no table. The table's real gain is check 1 for the next engine, which belongs with the character DFA.

## End

CRITIC COMPLETE
