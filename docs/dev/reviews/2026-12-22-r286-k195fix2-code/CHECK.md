# CHECK findings (r286, k195fix2-code)

## Read
COMMON.md, STATUS.txt, subject.diff (code, spec, tests), gate_growth.py, reread.rxt and its generator, sabotage rows.

## Findings
(method: the bound's constants are literals in the emitted C, so 'wrong versions' were made by editing the emitted text of SUBJECT's own output in R/CHECK/w (mutants.py, a compiler wrapper); no compiler was built. Growth cells: SUBJECT's own gate_growth.cell() over the 12 reread/allow/cut cells; answers: tests/harness/run.sh on reread.rxt.)

### CHECK-1  CONFIRMED, speed (test gap), severity high for the checks: the WORK half of the allowance is held by no check
Wrong version: `run.steps_left = run.work_left = (long long)*allowance;` (src/gen/emit_vm.c:13330) written as `run.steps_left = ...` only, so `work_left` keeps the artifact's own budget.
Observed: all 12 reread/allow/cut cells PASS; reread.rxt all pass. The two codegen give-up arms spend steps, not work (read, not run). S4807 plants both halves together, so it cannot see this.
Consequence, `(?>a|ab)c|x[^q]*+z` over `abcxxxxx`*, instructions at 4096/8192/16384: BASE 6.47M/25.5M/101.4M, SUBJECT 6.62M/26.1M/103.5M (x1.02), wrong version 45.5M/216.4M/929.6M (x7.0, x8.5, x9.2).
Repro: `PCREC_TMPDIR=R/CHECK/tmp python3 R/CHECK/w/run1.py` (last table) and `python3 R/CHECK/w/cells.py nowork`.
Fix: one `allow` cell, same text, `[^q]*+` in place of `[^q]*`. RUN: green on SUBJECT (68838 / 1078259 loads against 67079 / 1054727), red on the wrong version (195007 / 7513899). Plus a row. Effort: minutes. Blast radius: gate_growth.py, CELL_FLOOR.

### CHECK-2  CONFIRMED, speed (test gap), severity high for the checks: an overstated `read` on the ORDINARY unanchored walk is held by no check
S4836 plants r284 F2's class only on the attempt walk (emit_dfa.c:17794). The same wrong value at :15686 (the reverse-pass walk, 8 of the 12 cells' prefilter) leaves all 12 cells green, because those cells' calls do read to the subject's end.
Consequence, `(?>a|ab)c|x(?:[xy]|[xy][xy]){20}w` over `abc\n` + 25 `x` + `\n`, at 4096..32768: BASE 97166/194846/389495/778794 (linear), SUBJECT x1.008, wrong version 112114/252316/616547/1798658, growth 2.25, 2.44, 2.92, x2.31 of BASE: promise 2 broken with every check green.
Repro: `python3 R/CHECK/w/run3.py`, `python3 R/CHECK/w/cells.py readmain`. (For `(?m)^` forms the plant S4836 is caught.)
Fix: that pattern and text as a `reread` cell with LONG_N 16*N. RUN: SUBJECT 91727/183497/366995 loads PASS; wrong version 277656/922351/3307995 FAIL. Plus a row. Effort: minutes.

### CHECK-9  CONFIRMED, answer (test gap), severity high for the checks: a hand-over that skips its first start LOSES A MATCH and no K195 check sees it
Wrong version: the search passes `attempt_position + 1` to `<prefix>_pass_starts` (emit_vm.c, the `reread_pass` text). SUBJECT is right; this is an off-by-one the checks would let through. All of reread.rxt passes on it and all 12 growth cells are green, because no subject's match begins at the very start where the bound first acts.
Observed, `a(?=(x))(?:[^b]*b)?` over `a`*h + `x` + `a`*m: h=20 m=100, h=46 m=100, h=19 m=200 and h=46 m=200 answer no match where BASE and SUBJECT answer 19,20 / 45,46 / 18,19 / 45,46. 6 of the 177 texts tried (h 1 to 59, m 100, 200, 400) differ; SUBJECT and BASE agree on all 177.
Repro: `PCREC_TMPDIR=R/CHECK/tmp python3 R/CHECK/w/run5.py`.
Fix: a reread.gen.py block with that pattern and `'a'*h + 'x' + 'a'*m` for h in 1..59, m in (100, 200) (the sweep finds the hand-over whatever the constants), and a row. Effort: small; corpus pins move. The rest of the corpus was not run on this wrong version.

### CHECK-3  CONFIRMED consequence, gap by reading (plant wanted): the loop clause of `ends` in `vm_emit` (emit_vm.c:9346) is held by no check
`!(a->k == A_REP && a->u.rep.rmin > 1)` decides that `(?>x[^q]*z){2}` at the pattern's end is uncounted. Every checked uncounted witness (`(?>x[^q]*z|x)c`, `(?>a|ab)e[^q]*c|x(?=[^q]*c)y`) holds its scan BEFORE the end, so `ends` is false there whatever the clauses say.
Consequence (plant S4835's compiler gives this witness the artifact the missing clause would, since `v->uncounted` is all it turns off): `(?>a|ab)c|(?>x[^q]*z){2}`, unit `abcxxxxx`, suffix `z`, n 2048/4096/8192: BASE and SUBJECT 1.68M/6.51M/25.6M, plant 9.4M/52.8M/242.4M (x5.6, x8.1, x9.5). SUBJECT itself is right.
Fix: that pattern as a second `uncounted` witness (expect 0) in the [K195] codegen block, and a row. Effort: minutes.

### CHECK-4  SUSPECTED by reading (plants wanted), maintenance: further decision points with no row and no check found
- The A_LOOK clause of `ends`: no witness ends in a lookaround holding a scan. I did not find a text where dropping it costs anything.
- `ncut++` in the two revdet cuts (:6049, :6199): the witnesses use atomic groups and lookaheads; I found no revdet pattern where the count matters.
- `collapse_reason == CR_NONE` in `short_reads` (:11580): `(?>a|ab)[a-z]{0,25}q` (width 28, `count-collapsed`) is bounded only by it; no check holds a narrow collapsed pattern. Over `ab`*+`q` it is worth x0.925/0.861/0.752 of BASE at 4096/8192/16384 (SUBJECT growth still 3.67, 3.47: COST's question).
- `VM_REREAD_SHORT`: the only `short` witness is 4 wide and the narrowest finite bounded cell (the `(?m)^` one) is 42 wide, so 4 to 41 all pass; the spec states 32.
- `has_linked_calls && ngiveback && ncut` (:11582): the three patterns with calls I tried have no prefilter, so the term may be dead. What would settle it: one hybrid artifact with a linked call. If there is none, delete the term.
- The pass arrays' fallback size: reached by `(?>a|ab)*` + 180 `(x)?` + `c` (frames[16], trail[16]); no check has such a pattern. No gain or loss there (x1.000 of BASE at 2048 and 4096), so the value looks answer- and price-free on it.
- `read` at the minus-width walk (reached by `[a-z]{40}(?=(x))`), pinned, cover, island and landmark walks: no cell uses them, in either direction. I did not reach the last four in a bounded hybrid in 10 tries.

### CHECK-5  CONFIRMED, maintenance, low: constants with no floor
All 12 cells stay green with the 16 lengths at 8, 4 or 1; the 64-length back-off at 16 or 1024; the first allowance at 1/4; the pass-fairness at 64; no cap on the allowance; no step charged per start. Prices on the four dear-start texts, for the 16 at 8 and 1, the back-off at 16, the share, the cap, the fairness and the start charge (the 16 at 4 and the back-off at 1024 were not priced): at most x1.045 of BASE for all but the back-off at 16, which reaches x1.102 on `(?>a|ab)c|x[^q]*z` at 16384 (criterion x1.10), against SUBJECT's x1.027. So one of these leaves the criterion, narrowly, and its cell stays green because ALLOW_MAX is held on loads.
Caught: 16 at 20 or 24, 64 at 1, the share at 1 or 1/256, growth at 1 or 64, fairness at 1 or 1000000, 64 steps a start, frames[1], steps left uncharged, no run-state reset, read 0.
Fix if wanted: none needed for safety except a tighter ALLOW_MAX (1.05 passes SUBJECT's three cells: largest load ratio 1.027). Blast radius: one literal.

### CHECK-6  CONFIRMED, maintenance, low: S4836's reach command does not reach its site
It compiles `(?>a|ab)*c`, whose prefilter is the unanchored walk; the plant edits the attempt walk. That artifact is byte-identical on SUBJECT and on the plant (sha 76f98b10f498b9ed both), so the reach line would print with the site dead. The row's real witness (the `(?m)^` cell) does move. Fix: use the cell's pattern in SAB_REACH.
Same family, weaker: S4835's and gate_growth's two `linear` cells for r284 F1 do not show F1. On the plant their loads are unchanged (4098/8194/16386 and 4097/8193/16385); they go red only on where `rx_pass_starts` is. CHECK-3's text shows the cost.

### CHECK-7  CONFIRMED, maintenance, low: the first `(?m)^` `reread` cell never reaches the bound on SUBJECT
Loads 146326/292721/585444 on SUBJECT, on BASE and on S4810 alike. It is a guard against overstatement (S4836) and is filed as `reread`, whose text promises a repaired quadratic. A comment says so; the kind's name does not.

### CHECK-8  CONFIRMED, doc, low: re-pin comments start from numbers BASE never had
tests/rxtsource/run_rxtsource_tests.sh: C3_PASS `42781 -> 42757` (BASE's pin is 42538), C3_SKIP `78831 -> 78854` (78723), CENSUS_LINES `121705 -> 121704` (121354), RUNSH_LINES, C3_VERIFIABLE, C3_SKIP_PCRE2ONLY and C3_SKIP_NOPYTHON likewise: steps inside the lane. The numbers themselves add up: lines +350 = pass +219 + skip +131; skip = pcre2-only +41 + no-python +90; verifiable +309 = 219 + 90. Fix at the landing re-pin.

## Plants wanted
All in src/gen/ of SUBJECT; suites to run: gate_growth.py, reread.rxt, the [K195] codegen block. Expected today: every one GREEN (that is the gap). 1, 2 and 4 were seen green as edits of the emitted text; 3 and 5 to 8 are by reading.
1. emit_vm.c. BEFORE `run.steps_left = run.work_left = (long long)*allowance;` AFTER `run.steps_left = (long long)*allowance;` (CHECK-1)
2. emit_dfa.c. BEFORE `emit_search_success(cx, c, "match_start_position", "match_end_position", "scan_position", "        ");` AFTER `emit_search_success(cx, c, "match_start_position", "match_end_position", "subject_length", "        ");` (CHECK-2)
3. emit_vm.c. BEFORE `!(a->k == A_REP && a->u.rep.rmin > 1);` AFTER `true;` (CHECK-3)
4. emit_vm.c (CHECK-9). BEFORE `attempt_position = %s_pass_starts(subject, subject_length, attempt_position, &allowance%s);` AFTER `attempt_position = %s_pass_starts(subject, subject_length, attempt_position + 1, &allowance%s);`
5. emit_vm.c, first revdet cut. BEFORE `    v->ncut++;\n    pcrec_vm_b_cut_local(v->sb, loop);` AFTER `    pcrec_vm_b_cut_local(v->sb, loop);` (`\n` is a line break)
6. emit_vm.c. BEFORE `v->uncounted || (v->has_linked_calls && v->ngiveback && v->ncut);` AFTER `v->uncounted;`
7. emit_vm.c. BEFORE `v->cx->collapse_reason == CR_NONE &&\n                             pcrec_cwmax(root) <= VM_REREAD_SHORT;` AFTER `pcrec_cwmax(root) <= VM_REREAD_SHORT;`
8. emit_vm.c. BEFORE `VM_REREAD_SHORT = 32,` AFTER `VM_REREAD_SHORT = 5,`

## PROBED-AND-HELD

- Named suites, new rows. gate_growth (coordinator's logs): red on S4805 (11 cells), S4807 (3), S4809 (1), S4810 (10), S4811 (1), S4836 (1), S4837 (1). reread.rxt through tests/harness/run.sh, run by me: S4806 and S4839 rc 1; S4805 and unplanted rc 0. Codegen arm on the plants' own text, single patterns: S4810, S4811 0 lines name the function where 2 are expected; S4812, S4835, S4838 2 where 0 are expected. All 12 go red where the row says.
- Re-anchored rows, old shape still planted: S221 writes literal 0 for the start, S1655 re-runs a failed attempt, S1135 drops the capture fill, S371 has no `reseed_steps` text and still compiles. I compared emitted text; I did not run their suites (searchpinned, callouts, kitproof, codegen).
- Reach commands of all 16 rows print their expected word on SUBJECT (see CHECK-6 for S4836).
- Adaptive-dense row: no sabotage row, but held by the DENSE cell and the codegen `unbound` witness (by reading).
- Answers: a run state not reset, a start advanced one byte at a time in utf8, steps or work uncharged, 16 lengths at 1: reread.rxt stays green on each. The utf8 one looks harmless (a bounded hybrid's match is never empty, and no character starts inside another); four patterns built to show it had no prefilter.
- reread_reach.py on SUBJECT: 235 of 302 cases pass a start unasked, blocks 13 to 38, floors 10 and 220: it counts its population. Subjects 1 to 3103 bytes; growth cells 1024 to 131072; my instruction tables 2048 to 32768. The bound acted (passes taken) in every table except the linear ones, where the calls never read 16 lengths.
- REREAD_PER_BYTE 160 is 16% over the largest cell (138 a byte) and is what catches 20 lengths for 16; CUT_PER_BYTE 930 against 826 and 1047. Ceilings without a floor are not blind to a walk that stops early here: `read` stated as 0 is red in 8 cells. All `allow` and `cut` cells are on the `clamped` row under `byte`: neither adaptive row nor utf8 has one.
- Loads against instructions: loads omit VM frame work. On the four texts I measured both agree in direction; the one disagreement at a threshold is CHECK-5's back-off.
- Other pins: d3 compiles +6 a cell with no census member moved, AXES 317 + 9 + 3 = 329, xaxis x21 and limits allowlist entries match the code; FILEPIN/ABASEPIN are declared self-pins the landing must re-pin (the hash was not checked); the cloud weight 387 is labelled an estimate.

## End
CRITIC COMPLETE
