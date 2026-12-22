# CHECKS: critic round k195-code

Tool: `CHECKS/nets.py TREE [reread|growth|codegen]` runs the subject's three nets piecewise through the kit's slots: every case of reread.rxt against the file's own expectations (with counters inserted in the emitted `rx_search_bounded`), the seven `reread`/`allow` cells of gate_growth.py (its own `cell()`), and the text of the [K195] codegen block (13 witnesses + the give-up arm). SUBJECT: all green. "No net" below means these three; whole suites were not run. Outputs: rows1.txt, rows2.txt, hand1.txt, hand2.txt. Hand plants H1..H10: `plants/H*`, edits in CHECKS/p/.

## Findings

### CHECKS-1 CONFIRMED, maintenance (a sabotage row that cannot detect). New in SUBJECT. Effort: small.
S4812 (`bound-without-counters`, SAB_EXPECT=DETECTED) is an EQUIVALENT plant: it deletes `caps->has_budget &&` (emit_vm.c:11531), but emit_vm.c:8418 sets `work_budget = PCREC_WORK_BUDGET_NONE` whenever `has_budget` is false, and the next condition (11532) tests exactly that. No option gives one without the other (cli/main.c:1678 says there is deliberately no separate switch).
Command: `kit.py emit --tree subject|plant:S4812 --flags '--features all --fno-step-budget' --pat '(?>a|ab)*c'`, then `cmp`: IDENTICAL, 0 lines name `search_bounded`. Expected: the planted artifact carries the bound and the codegen `--fno-step-budget` check goes red. Its SAB_REACH only looks for `RX_VM_RESEED`, so it passes.
Consequence: the row's text "Validated by plant at landing" cannot be true of this plant. Fix: one of the two conditions is redundant; drop one in the source, and plant the removal of the one left.

### CHECKS-2 CONFIRMED, answer (test gap: a wrong-match plant passes every net). New in SUBJECT. Effort: small.
Plant H1 hands `attempt_position` instead of `search_from` to the attempts of `rx_search_bounded` (emit_vm.c, `args` in `vm_emit_search_bounded`), so `\G` is true at every start. No net is red. Damage, `cmp --trees subject,plant:H1 --p2 0 --pat '(?>x|x[^z]*z)c|(x)(?=q)|\Ga|b'`:
`b'x'*60+b'a zc'`: SUBJECT 0, libpcre2 no match, H1 `1 60,61`. `b'x'*40+b'aaaa zc b'`: SUBJECT and libpcre2 48,49, H1 40,41.
Cause: reread.rxt's `\G` block is there for this, but only one of its 30 cases enters the bounded search, `'x'*40+'zc'`, which has no `a`. Fix: add those two subjects.

### CHECKS-3 CONFIRMED, maintenance (the corpus rarely reaches what it tests). New in SUBJECT. Effort: small.
Of reread.rxt's 273 cases (an `mg` line is one case) 31 enter `rx_search_bounded`. Per block: `(?>a|ab)*c` 1 of 63; utf8 1 of 23; `(?>a*?)b` 3 of 31; `a(?=(x))(?:[^b]*b)?` 14 of 55; `(?>a|ab)*c$` 2 of 29; `\K` 1 of 27; `\G` 1 of 30; the last block 8 of 15. The every-start sweeps of six of the seven swept blocks reach it 0 times (`'ab'*28+'c'` is the longest of those and stays under sixteen lengths). So a mid-subject start is tested in the bounded search by one pattern only. The header says "Every subject set runs past that point": true of a set, not of the cases. Nothing in the suite would notice if reach fell to 0 (a larger constant, a prefilter that reads less).
Command: `V=1 nets.py subject reread`. Fix: longer sweep subjects, fewer starts, and a reach count or floor.

### CHECKS-4 CONFIRMED, answer (test gap: the step and work budgets can stop being enforced). New in SUBJECT. Effort: small.
Plant H6 drops `steps_left = run.steps_left; work_left = run.work_left;`, so every named attempt in the bounded search gets the budget left at the handover, again. No net is red. Damage: `cmp --trees base,subject,plant:H6 --flags '--features all --step-budget=50000' --pat '(?:a|aa){10}(?=(x))a*z' "b'a'*100+b'z'"`: BASE -2, SUBJECT -2, H6 `0`. The codegen give-up arm only tests that a give-up does NOT appear; no check wants one that must appear past the handover. Fix: that witness as a third arm (expects the steps give-up).

### CHECKS-5 CONFIRMED, answer (test gap: a caller's larger buffers). New in SUBJECT. Effort: small.
Plant H8 makes the handover always use the function's own default-size storage (the `fits ? NULL :` argument, where the default pair is small). No net is red: none calls `rx_search_in`. Damage: `cmp --trees base,subject,plant:H8 --mode in:100000:100000 --flags '--features all --backtrack-frames=40' --pat '(?>a*?)(?:b|bb)*d' "b'a'*300+b'b'*30+b'd'"`: BASE and SUBJECT `1 300,331`, H8 -3. Whether another suite calls `rx_search_in` past the handover was not checked.

### CHECKS-6 CONFIRMED, speed (the `allow` cell is quadratic and passes because it is measured at one size). Effort: small for the cell. The growth itself is GROWTH's.
Loads per byte of the cell's own artifact on SUBJECT at n = 4 / 8 / 16 / 32 KiB: 112.7 / 185.0 / 329.1 / 617.1 (BASE 586 / 1162 / 2314 / 4618). ALLOW_PER_BYTE = 400 holds only at N = 4096; at 32 KiB the same artifact is over it. The docstring's "costs at most ALLOW_PER_BYTE loads a byte" is false as a statement about texts of any length. The cell does catch S4807 (586 a byte), so it works as a fixed-size pin; it should say that.
For GROWTH/COST, one line: on `(?:(?>x|x[^z]*z)|y[^z]*+q)c`, unit `x y y y y y y y `, suffix ` zc`, SUBJECT loads 1.8 to 1.9 times BASE at each of 4, 8, 16 KiB (490.5 against 268.4 a byte at 4 KiB) and 1.35 times its instructions at 16 KiB (380 M against 282 M). No cell holds a pattern the bound makes slower. Command: CHECKS/allow.py.

### CHECKS-7 CONFIRMED, speed (test gap: the accounting of `owed`). New in SUBJECT. Effort: small.
Plants H4 (work not counted in `spent`) and H5 (steps not counted) pass every net. On the CHECKS-6 `y` witness both load 1.45 to 1.48 times SUBJECT. tuning.md 2.35¶2a promises "each start and each unit of backtracking or work paying for one byte"; no check would see that stop being true. Plant H3 (the `1 +` dropped) also passes every net and I found no damage (loads and instructions within 3% of SUBJECT on four patterns), so the "each start" half of that sentence has no measured effect here.

### CHECKS-8 CONFIRMED, speed, minor (the `reread` cells see only the ratio). New in SUBJECT. Effort: small.
Plant H9 sets VM_REREAD_LENGTHS to 1000. Five of the six `reread` cells stay green while loading 39 to 49 times as much (`(?>a|ab)*c`: 8,225,785 against 195,528 at 4 KiB). It is caught, by `(?>a*?)b` and the `allow` cell, but on texts that never reach the handover, not by a limit on cost. A cap on loads per byte in `reread` (about 48 measured for `(?>a|ab)*c`) would pin the constant's size.

### CHECKS-9 CONFIRMED, minor (no utf8 witness of the bounded loop's advance). New in SUBJECT.
Plant H2 (`attempt_position++` in place of the encoding's advance in the bounded loop) passes every net. No wrong answer found in two subjects of one pattern against libpcre2; it costs 1.15 times the instructions on `(?>é|éb)*c`, 12 KB. Whether an attempt inside a character can move an answer is SUSPECTED only: a utf8 pattern whose prefilter accepts from a continuation byte would settle it.

### CHECKS-10 by reading, minor (coverage of the rows). New in SUBJECT.
- adaptive-dense has no sabotage row and no growth cell. Only the codegen block's text count covers it (witnesses `dense`, `unbound`).
- The `adaptive` row has one growth cell, `(?>a*?)b`, byte only; utf8 adaptive is covered by text only (`framed`, `frameless`).
- `prefilter_read` = `subject_length` has one growth cell (`(?>a|ab)*c$`); every other cell is `scan_position`.
- Which rows overlap: S4805 and S4807 redden the same seven cells, S4810 six of them. S4809 has a single witness (`a(?=(x))(?:[^b]*b)?`), S4806 a single block (the last one, 5 of 15 cases). Removing either witness leaves its row undetected.
- SAB_REACH is the same command in S4805 to S4810: it shows the function is emitted for `(?>a|ab)*c`, not that the row's own witness reaches the planted line. For S4809 and S4806 that pattern is not the detecting one.

## PROBED-AND-HELD
- Rows, each built and run through all three nets (28 compiles a tree). DETECTED by the suite the row names: S4805 (7 growth cells), S4806 (reread.rxt last block, 5 cases answer 0), S4807 (7 cells), S4808 (reread.rxt, 7 of 8 blocks, -2 for a match; also the give-up arm), S4809 (1 cell), S4810 (6 cells + codegen `clamped`), S4811 (1 cell + codegen `framed`, `frameless`), S371 re-anchored (codegen: 4 artifacts name the bounded search once instead of twice; its older text checks were not run). NOT detected: S4812 (CHECKS-1).
- S1655 re-anchored: builds, and none of my three nets sees it, as expected; its suite is `callouts`, which I did not run. The two callout patterns whose artifact I read have RX_VM_PREFILTER "none", so I found no artifact with both a callout and the bounded search, and the doubled attempt at one start does not fire a callout twice there.
- Hand plants caught: H7 (no reset after a stopped attempt: 3 blocks, -3), H10 (a paid attempt that succeeds read as a failure: 3 blocks, lost or later matches), H9 (CHECKS-8).
- Give-up arm: both subjects enter the bounded search (S4808 turns both to -2).
- Longest subject: 3,103 bytes in reread.rxt, 32,771 in the load counts, 32,001 in cost. Reach shown by counters in the emitted C (reread.rxt) and by plants that change the result (elsewhere).
- Compiles: 21 trees x 28 declared patterns, plus fewer than 100 (estimated) of my own patterns; the cap of 400 was read as the latter.

## End
CRITIC COMPLETE
