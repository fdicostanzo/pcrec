# cost

## Findings

### COST-1 CONFIRMED (size/engine): word lists behind `^.*` leave the DFA at a third of the old count, and the design's table does not have the family
`^.*(?:w1|..|wN)` (pseudo-words of 4 to 7 letters, `cost/a2.py`), largest N that still says RX_DFA_SCAN "attempt" at the defaults, by bisection: BASE 1,111, SUBJECT 323. `(?m)^.*(..)`: 1,105 to 322. `^.*?(..)`: 1,275 to 375. `^.*\b(?:..)\b`: 2,856 to 1,747.

(COST-1 continued.) Cause: a state of such a machine has 15 to 25 ways; BASE put them in an address table (not counted as code), SUBJECT writes a `case` line a way (state_code.c write_switch), all counted. N=324 default: VM, "dfa over the emitted-size cap: 500194 bytes"; `--engine=dfa`: a clean refusal that names --max-emit-code-bytes, which does work (2M: DFA). Corpus patterns do not move.

### COST-2 CONFIRMED (gcc time): the same family costs gcc -O2 about 10 times BASE, at ordinary sizes, far below any cap
gcc -O2, user+sys s, BASE to SUBJECT, `^.*(?:N words)`: N=20 0.1 to 0.3; 40 0.2 to 0.7; 80 0.3 to 2.4; 160 0.7/1.0/0.7 to 7.8/7.8/7.4 (three runs); 323 2.5 to 23.3. `(?m)^.*` at 160: 1.0 to 10.7; `^.*?` at 160: 0.8 to 4.4; `(?s)^.*(?:` 100 two-byte words `)`: 0.2 to 3.5. Object size about equal. -ftime-report at 160: tree FRE 3.15 s and PRE 1.85 s of 7.55, BASE FRE 0.11 of 0.92: a dense CFG of n states by many ways. Not the loops: `--tune=-2` the same 7.4. Repro: `cost/a3.py`, `cost/a4.py`.
Design section 6 has no machine with many ways a state. Fix: a way form for a state of many ways whose ways are mostly another state's (one shared `default` switch), or a table machine for such a machine; at least the family in the table and a limit on summed ways.

### COST-3 CONFIRMED (speed, instructions:u per call, gcc -O2, default tune): 1.4 to 1.57 times BASE on the same family, from 20 words on
`^.*(?:N words)` against repeated `thequickbrown`, 2,600 bytes: 80 words 23,445 to 36,827 (1.57), 20 words 23,446 to 33,618 (1.43); text made of the words 64,251 to 96,431 (1.50). BASE is 9 instructions a byte, SUBJECT 13 to 14: each state first runs a loop test (`s1: while (at < end && subject[at] == 98) at++;`) that nearly always fails, the end test a second time, the class load, the bound test of a switch. Instructions only; cycles are the timing night's.
Other shapes over 1.2 at the default: `^(?:[a-f]+\d|[xyz]+;)+$` on `a1x;` 1.23 (loops of one byte). Under it: `^(?:[^,\n]*,)+` on `a,b,` 1.18, `^(?:\p{L}+ )+` utf8 1.16.

### COST-4 CONFIRMED (speed at --tune=-2 only): loops with a kit matcher take up to 1.52 times BASE's instructions
`--tune=-2` `^(?:\w+ )+$` on `abcdefgh `, 1,800 bytes: 15,036 to 22,824 (1.52); `^(?:[aeiou3-7_]+[xz5 ])+$` 1.48; utf8 `\p{L}` 1.27. That tune asks for size and gets it, so low; the design gives no number for it.

### COST-1 to COST-3, more evidence and dispositions (all CONFIRMED)
COST-1, severity size/engine and design (table of section 6 incomplete); effort medium; defect of this change. More limits, BASE to SUBJECT: `(?i)^.*(?:words)` 1,111 to 323; `^[a-z]*(?:words)$` 860 to 303; `\G.*?(?:words)` 1,275 to 375; `^(?:.*?(?:a|bc|d)){N}` 1,473 to 1,132. With a capture, `^.*(w1|..|wN)` is a VM artifact and its prefilter is this walker: the prefilter is kept to N=568 in BASE and 230 in SUBJECT, then dropped without a word (`cost/c3.py`, `d1.py`; no speed measured for the drop). D255 ruled on six families; none of these is among them, so the owner has not accepted them. "No corpus pattern moves" still holds.
COST-2, severity gcc time and design; the same in the VM artifact's prefilter: `^.*(160 words)` 0.8 to 4.9 s, `(?m)^.*(160 words):(\d+)` 0.9 to 7.6 s. `--harness=no-walker-loops`: 6.9 against 7.1 s, so the switches, not the loops. Site: state_code.c way_forms[] row `{ "switch", any_ways, write_switch }`.
COST-3, severity speed; cause by one change: with `--harness=no-walker-loops` 36,827 falls to 29,026 (BASE 23,445), so the loops are 7,801 of the 13,382 more and the switch the rest. Site: stay_forms[] row `loop`, taken for any stay set, here one letter (`subject[at] == 98`) that seldom repeats. The VM artifact `^.*(80 words)` has it too: 23,501 to 36,867 (1.57). Fix: add this family to the night's cells before the speed is judged; then a row that writes no loop where the stay set is small beside many ways. Blast radius: states with both a stay and three or more ways.
All three go with one shape: a machine whose states each have many ways (word search behind `.*`).

## PROBED-AND-HELD

- pcrec's own time and memory (BASE/SUBJECT, default caps or raised): no family is a runaway. 1,000/2,000/4,000/8,000 different sets with raised caps: SUBJECT 0.03/0.08/0.24/0.31 s and 9/14/22/34 MB, BASE 0.01/0.02/0.06/0.11 s and 6/10/15/26 MB; --tune=-2 0.19 s at 8,000. `^.*(?:2,400 words)` 0.35 s, 49 MB against 0.25 s, 39 MB. So kit_matcher's linear list, pcrec_tbl_ref, the class by way loops, the `most` loop, and `defs` and `walk` held together do not show. check_ways runs only under --harness=state-records. Many-way machines built from `x(?!x)` never reach the walker (VM in both trees).
- Edge of the caps, `^.*(?:words)` 323/324/1,111: DFA, then VM with "dfa over the emitted-size cap"; --engine=dfa refuses cleanly and names the option; --max-emit-code-bytes=2000000 brings the DFA back. `(?m)^(?:ab){N}$|^c` at 9,990 and 10,010 states: same engine, same kind of refusal, in both trees; 12,000 states with --max-dfa-states-goto=20000 and raised caps compile (1.24 MB, BASE 3.55).
- 25 repeated units, each with and without `$`, limit by bisection (upper bound 4,095): none below 0.9 of BASE. utf8 `\p{L}{4}`: DFA now, VM in BASE.
- gcc -O2 near the limits, single runs: 1,490 loops 6.6 to 7.5 s; `^(?:\d*[a-z]){2650}` 23.8 to 20.2; `^(?:\w+ ){1400}\w+$` 19.5 to 14.7; `^(?:1,500 words)$` 4.1 to 1.5; `^.*\b(?:1,700 words)\b` 5.1 to 5.6; group step `^(?:([a-f]+)\d){400}$` --engine=dfa 2.8 to 3.1. None over twice BASE except COST-2.
- Lines of plain states: 20 entries into one line of 400, and `.{1600}`: 0.0 s where BASE took 0.4 and 6.3.
- Instructions, default tune, 3 text sizes: failing at the first byte 0.31 to 0.57 of BASE; (?m)^ with many short or empty lines 0.87 to 1.00; loops of long words 0.88; switch of 4 pairs 0.88; empty csv fields 0.56; `^.*\b(?:words)\b` 1.05. Group step: kv, date and alternation samples equal (they are on other scans), csv 1.07, `^(?:(\w+) )+$` 0.93 (at --tune=-2 1.29, COST-4).
- Copies of a VM artifact's prefilter: the 10 largest and 5 middle corpus patterns with one, at auto / prefilter:inline / prefilter:shared: 270,465 to 154,533 / 156,488 / 155,061 bytes of object. One grows, and only under inline: `(?:\Gab|x)(cat)(?=dog)` 5,921 to 6,657. Words 160 with a capture: 127,282 to 124,018, same under both controls.
- Not reached: no cycles; gcc -O3 and clang; --tune=2 only for five shapes; every gcc figure except words 160 is one run on a shared box.

## End

CRITIC COMPLETE
