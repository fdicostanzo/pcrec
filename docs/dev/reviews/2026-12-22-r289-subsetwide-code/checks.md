# checks

## Findings

**CHECKS-1** CONFIRMED (answer net; effort small). Three of the 8 blocks of tests/assertions/step_memo.rxt cannot fail for the reason they were written, and two sabotage headers claim that they do.
- Newline block (line 57, `[a\n](?m:^)x|...`): plant S4830 moves no byte of the emitted C, at default flags, `--engine=dfa` or `--engine=vm`. Its only machine is `site=attempt` (no start loop, 153 elements charged), where `a` and the newline are stepped from the start state only, before the 1/16 cap lets a key be kept. S4830's header says "the two word-boundary rows and the newline row"; the reds are lines 21, 40, 46, all in the word-boundary blocks.
- Lookbehind blocks (lines 84 and 100): S4831 moves their C, but no subject of theirs goes red. S4831's header says "1 of the file's 97 cases, a lookbehind row"; the red is line 135, a LOOKAHEAD row (`(?:x(?!ab)|y)a[bc]`, subject `xac`), through the reverse machine. The file therefore has no red for "what a lookbehind has read" on a forward machine.
- Observed with `PCREC=<plant> tests/harness/run.sh step_memo.rxt` and an emitted-C compare per block (R/checks/mv.*/mv.py).
- General form: a red count was attributed to blocks without reading the line numbers. SAB_REACH_POP `^pattern |8` counts source lines, so it calls the dead blocks reached.
- Fix: replacements found by running. `(?m)[b-z]{1,6}[a\n]^x|WORDS` with `iiiiax` is red under S4830; the line-100 pattern as it stands with the added subject `kcbx` is red under S4831. For line 84 (positive form) 9,330 subjects of up to 5 tokens gave no red: replace the pattern. Correct both headers, naming the red line per block.

**CHECKS-2** CONFIRMED (answer net / doc; effort small). The strong net of the key is `core`, and rows S4830, S4831, S4832 do not name it. product_check, built by hand on each plant (pass phase): S4830 7 FAIL, S4831 50, S4832 228, S4833 37, subject 0. The harness file gives 3, 1 and 2.
- This also contradicts the step_memo.rxt header ("a small machine keeps none, which is why no older `.rxt` row could see a key that left one out"): `(?<=a)b(?=cd)` goes red under S4830 and `x(?!ab)..` under S4832, both tiny. S4830's own claim, that tests/assertions without this file stayed green, was not re-run.
- Fix: SAB_SUITES="harness core" on the three rows (or core alone for S4831 and S4832), and correct the header sentence.

**CHECKS-3** CONFIRMED (maintenance; effort small). The .rxt net depends on STEP_MEMO_SHARE and on the charge, and nothing counts whether it still reaches a hit. With each key plant relinked at other shares, red cases:

| share | atom key dropped | pending key dropped | payload key dropped |
|---|---|---|---|
| 4 | 3 | 3 (lines 103, 105, 135) | 2 |
| 8 | 3 | 2 (105, 135) | 2 |
| 16 (shipped) | 3 | 1 (135) | 2 |
| 32 | 3 | 1 | 2 |
| 48, 64 | 3 | 1 | 0 |
| 128 | 0 | 1 | 0 |

At 4 and 8 a lookbehind block works; at the shipped 16 it does not. A retune of the share, or a cheaper charge, empties a block silently in `make test`; only a mech run of the row would show it.
- Fix: print the memo's `asked`, `hits` and `kept` in the DFABUILD line, and give each witness a floor on `hits`. The CORE route of CHECKS-2 is a second net.

**CHECKS-4** CONFIRMED (size; effort small). The memo's cap has no plant and no net. Removing the `pooln + len > subset_elems / STEP_MEMO_SHARE` test (or X4, share 1) leaves step_memo.rxt 97/0, Section 1f 5/0 and product_check 896/872 green.
- `rep 5500 --engine=dfa` (`a{1,2}` 5,500 times), peak: base 399 MB, subject 463 MB, no cap 944 MB, X4 944 MB. That passes K7's 512 MB ceiling. Section 1f's `rep 1000` is too small, and `[a-z]{0,30000}`, `a{0,30000}`, `(a|b){0,30000}` stay under 80 MB without the cap.
- Fix: a Section 1f arm `rep 5500` under K7_MEM whose expected outcome is the element-budget refusal, plus a sabotage row on the cap test.

**CHECKS-5** CONFIRMED (speed; effort small). Section 1f reads only the first `site=search` line, so the charge of every later machine is unchecked. Plant `charged0 = 0` (work owed is netted against all earlier machines) passes step_memo.rxt, Section 1f and product_check. On `fan 300 --engine=dfa` the search line is unchanged and the later ones drop: reverse 13,342 to 1,659 charged (426,962 units of work, 257 per element), match-here 19,240 to 2,391. The trace line is already in the log Section 1f reads.
- I found no pattern where this lets a compile run long: the later machines measured are small. The defect is the unwatched promise of limits.md 3.3.1 paragraph 3, "each machine is charged".
- Fix: apply the law test (`t <= wpe * (c + 1)`) to EVERY `built` line of the trace, with a floor on the number of lines; add the `charged0` plant as a row.

**CHECKS-6** CONFIRMED (maintenance; effort small). Losing the count at one exit of `clo_walk` is seen at one exit of three. Final exit: Section 1f red, 4 fails. `clo_accept` exit (product builds only): green everywhere, since no Section 1f witness bears a checker; on 60 alternatives `kNN(?=ab)` it moves walked 1,330 to 1,326. Prune exit: green, because it moves `rep 1000` by 3,002 in 3,750,034 and the bands are 3 per element and a factor of 2.
- The effect on the charge is small in both cases. The counts are deterministic, so the cheap fix is one local counter stored at a single exit, which removes the decision; an exact pin of `walked` would also see it.

**CHECKS-7** CONFIRMED (speed; effort small). The three `stored` rows of Section 1f have no ceiling on the charge. A plant charging work IN ADDITION to the stored elements gives cls 1000 3,852,426 charged for 2,156,916 and passes cls, words and rep; only `fan 300`'s 1% band is red. A plant charging 1 extra element per transition with nothing owed (cls 2,190,128, words 1,015,993) passes all five.
- Consequence: a build whose work is in proportion could be overcharged, so moved toward a refusal, and stay green. The base tree's charges for these rows equal the subject's exactly (2,156,916 / 950,491 / 1,501,500).
- Fix: on `stored` rows pin `charged` exactly.

**CHECKS-8** CONFIRMED (doc; effort trivial). S4829's SAB_DESC says `fan 300` "does 60 units of work per element charged"; its header says 258. Measured under the plant: 168,362,739 / 652,598 = 258.

**CHECKS-9** CONFIRMED (doc; effort trivial). src/core/limits.h:190 prices the memo with "`a{0,9700}` 218 MB before, 252 MB with it". I could not reproduce it: base 24 MB, subject 25 MB with `--engine=dfa`, and 25 / 25 with `-fno-scan-edge`, 9,700 elements charged per machine. If another flag set was meant, the comment must name it. `rep 5500` (399 to 463 MB, +16%) is a reproducible witness for the 16%.

**CHECKS-10** CONFIRMED (maintenance; effort trivial). `K_GCHK` and `K_NPRE` have no net: X1, X2 and both together pass step_memo.rxt, Section 1f and product_check (plain and collide). I did not build a colliding input. `K_GCHK` looks redundant: at a step it is 0 on checker-free builds and PENDING on products with a consumed checker, and the pairs are already in the key. `K_NPRE` separates the pre-set from the pending pairs, a real ambiguity in principle.
- Fix: say in the key's comment which fields are load-bearing and which are by construction, so the next reader does not take a green suite for a proof.

**CHECKS-11** SUSPECTED (maintenance; effort trivial). The island lines have no net: X3 (`island_cells` steps uncounted) and X6 (no `work_charge` there) are green everywhere. X3 is visible in the trace (`\b\w{0,200}\b -e utf8 --ucp`: stepped 1,212 to 404); X6 moves nothing there, since the next byte step charges what the island left. A machine holds at most 32 non-ASCII atoms, which bounds the loss. Confirming a cost needs an island machine whose work exceeds 32 per element; I found none.
- Fix: a Section 1f island row, or fold the count into `step_target` so both callers share it (the general form: step, target and charge are one operation written twice).

## PROBED-AND-HELD

- Plants against nets (fails): step_memo.rxt / Section 1f / product_check plain.
  - S4827 0 / 3 / not run; S4828 0 / 3 / not run; S4829 0 / 2 / not run; S4834 6 / 0 / not run.
  - S4830 3 / 0 / 7; S4831 1 / 0 / 50; S4832 2 / 0 / 228; S4833 0 / 0 / 37 (the phase-crosses lines; 35 in the collide pass).
  - X1, X2 0 / 0 / 0; X3, X4, X5, X6 0 / 0, 0 / 0, 0 / 2, 0 / 0, product_check not run; X7 0 / 3 / 0.
- Every row S4827..S4834 is red in the suite it names. X7 (`longest` never raised) is the same detection as S4827, so no row is needed for it. S4828 is the only plant red on `rep 1000`.
- Section 1f, subject: 5/0. The weight: relinked at 16 and at 256 while `--list-limits` still says 32, both red (1 and 2 fails).
- `view_same`'s pointer shortcut removed: no count, answer or charge moves. It is speed only, and wants no row.
- Last pre-set state dropped from the key: 42 of 97 cases red.
- VM route: in `--engine=vm` no plant moves any of the 8 blocks (forced VM builds no prefilter). A capture-bearing form of the line-16 pattern does build one (search and reverse machines), and S4830 moves its C, so the same key serves that route. No block covers it; not filed, the code is shared.
- dfamemo.c, by reading: a hit adds `subset_charge`, which was measured across the build and so includes the work charge, and prints the first build's stepped/walked through `*dst = *src`. In the `fan 300` trace, attempts 1 and 2 show the first build's charge. No plant built.
- Pins, by comparing the two trees: files +1, blocks +8, lines +97 (the file has 8 patterns and 97 cases), C3_SKIP and own-oracle +97 with C3_PASS and C3_VERIFIABLE unmoved; the VM manifest +8 rows, all step_memo.rxt; d3 compiles +8 in each cell, records +1 and census +1 in the two c-vm cells, the one new member being the line-84 pattern; limits_check 84 rows and 46 checks, one new row. All are explained by the new file or the new limit. The suites themselves were not run.

- step_memo.rxt, 97 cases: subject and base 97/0; S4830 94/3, S4831 96/1, S4832 95/2, S4834 91/6 (each header figure reproduced); X1..X7, S4827-S4829, S4833 green (97/0).

## End

CRITIC COMPLETE
