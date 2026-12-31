# checks

## Findings

**CHECKS-1. The [K288] `small` witness stands 20 bytes from a red (and 95 and 161 on the other sides).** CONFIRMED. Severity: maintenance. Effort: one line. Blast radius: section (i) only.
tests/codegen/run_fallback_table.sh:1121 (`k288 small lowsize 2 ... --max-emit-code-bytes=40000`). Measured with an instrumented copy (`src/count/compile.c`, limits of the script's `lowsize`, basename `k288.c`):
first run K=2: 39,839 code bytes against 40,000 (161 under) and 59,905 total against 60,000 (95 under); second run K=1: 40,020 code bytes against 40,000 (20 over).
By `--max-emit-code-bytes` the wanted answer `--unroll=2` holds from 39,839 to 40,019 only: at 40,020 and at 39,838 the refusal says `--unroll=1` and the check is red. The file name costs 1 byte per letter (28 letters hold).
So any later change that takes 20 bytes out of every artifact (a stamp line) turns it red on unrelated work, loudly. K285C was moved in r435 (CHECKS-4) for a margin of 861.
*Fix, tried*: `(?:[a-f]+(z)){20}` for `{8}`, with `--max-emit-code-bytes=41165 --max-emit-bytes=100000 --size-cap=refuse`. The window is 39,847 to 42,482, so 1,318 bytes each way, and the total limit is out of play.
Base (built with the same limits) refuses with no factor; the subject names `--unroll=2`, which compiles.

**CHECKS-2. The two [K288] `large` witnesses stand 597 bytes from the limit without need, and the comment above them is wrong about them.** CONFIRMED. Severity: maintenance / doc. Effort: one number, one sentence.
run_fallback_table.sh:1119-1120, limit 675,718. The probe's artifact is 675,121 bytes (597 under). The comment (line 1101) says "the compile without that search is 1 to 2 KB larger and fits at no factor"; for this pattern that compile is 1,266,690 bytes at K=1, 591,569 larger. The 1 to 2 KB is right for `small`.
*Fix, tried*: `--max-emit-code-bytes=760000` on both rows: margin 84,879 bytes. Same path (first run stopped before any ladder, a probe attempt), subject names `--unroll=1`, which compiles; base names none. It holds at 690,000, 720,000, 760,000 and 800,000; at 900,000 the first run is no longer stopped and the default ships.

**CHECKS-3. The second probe's own path and two of its clauses have no witness.** CONFIRMED (plants run through section (i), all 15 checks pass; two of them also have an input that shows the harm). Severity: advice. Effort: two `k288` lines. Blast radius: section (i).
The probe is reached from two places. `k288 large` and `large, forced` cover the one at compile.c:3977 (the refusal after a ladder). Nothing covers:
(a) compile.c:3809, the probe after the K207 probe at K=1 (a pattern with no counter loop, or `-fno-size-term`, `--unroll=8`, `--size-cap=refuse`). Plant `if (0)`: section (i) stays green. In a sweep of 23 random one-pass patterns at the `lowsize` limits, the plant lost true advice on 6.
Witness: `(?:^|x)(?:W-){6}(?:W-){6}(?:W-){6}\s*$` with W = `(alpha|beta|gamma|delta|eps|zeta|eta|theta)`, on `lowsize`, `--max-emit-code-bytes=60000 --max-emit-bytes=400000 --size-cap=refuse`.
One pass at K=1 is 45,856 bytes, without that search 88,991, so the limit stands 14,144 and 28,991 bytes from the edges. (File: checks/pa.txt.)
(b) `lost ? 0 : 1` (compile.c:4990). Plant `1`: section (i) stays green, and the plant gives FALSE advice.
Witness: `(?:^|x)[ab]*a[ab]{12}c(?:(?:alphabet|betamax|gammaray|deltawing|epsilon|zetafn|etalon|thetan)-){9}(?:(?:one|two|three|four|five|six|seven|eight|nine|ten)-){9}` on `lowsize`, `--max-emit-bytes=2500000`.
Subject: refused, no factor named, and `--unroll=1` is refused too (36,458 against 31,920). Plant: "try --unroll=1". (File: checks/lost2.txt.)
*Fix shape*: `k288 "no ladder" lowsize 1 ...` for (a); for (b) a line that expects a refusal with no `--unroll`, with `--unroll=1` refused as well. One sabotage row for each if main wants them held in mech.

(c, added to CHECKS-3) `*rs = first_rows;` at compile.c:3984. Plant: line removed. Section (i) stays green, and the plant gives FALSE advice.
Witness (narrow, about 80 bytes at this limit): `(?:^|x)(?:[a-f]+(z)){10}(?:[a-f]+(z)){10}(alpha|beta|gamma|delta|eps|zeta|eta|theta)(a|bb)$` on `lowsize`, `--max-emit-code-bytes=40250 --max-emit-bytes=158487 -fprefilter -fno-prefilter-collapse`.
At 40,183 the plant says "try --unroll=1" and `--unroll=1` is refused at 45,183 bytes; the subject names nothing. The rows' state left behind has `drop-islands` in it, so the probe measures an artifact no first run builds. (File: checks/rb.txt.)
The same line at compile.c:3811 (after the first probe) also survives section (i); 68 random patterns showed no input that sees it, so for that site: SUSPECTED only.

**CHECKS-4. No check looks at how many attempts a compile takes, and the trace build's check of it can never fire. The bound itself is safe.** CONFIRMED by reading and plant. Severity: maintenance. Effort: small. Older than the change; the change adds one more term to it.
compile.c:4051 `if (attempt >= fit_attempt_bound()) fit-attempts` stands inside `for (attempt < COMPILE_MAX_ATTEMPTS)`, and `fit_tables_selfcheck` on attempt 0 has just required the two to be equal. So it is dead, though its comment calls it "the independent half of the bound check". What is left compares two formulas that share PROBE_ATTEMPTS, SIZE_TERM_LADDER_N and COMP_LEVER_ATTEMPTS.
Plant `PROBE_ATTEMPTS = 0` (the new term forgotten in both): sections (a), (f), (i) are green, 151 passes as before.
Measured with a counting copy (one CompileRun): the highest count over sections (a), (f) and (i) is 39 (the 550-unit K285 witness). The highest found is 47: `(?:a(b)c){3}` 40 times, `(alpha|beta|gamma|delta|eps|zeta|eta|theta)`, `(\s+){2}$` on `lowsize` limits (checks/a1.txt). The count is 6 default attempts (5 rows), a late ladder of 6, then 5 restarting rows of 7.
The constant is 94 (printed by the copy). limits.md 8.4p1d says "at most 93": right for a caller, since the 94th can only be read as the harness lever's (`COMP_LEVER_ATTEMPTS`; the base has 80 against its 79 too), but nothing says so beside the constant or ties the figure to it.
Why 94 is not reached: the first-pass ladders need a counter loop and code over the size term's threshold, and a default attempt that goes to a ladder does not arm the late one. So as a rule the two halves of the formula do not add up on one compile (480 random patterns: 47 at most).
If the loop ran out, the user would read "internal error: compile attempts exhausted (94) without a result" and get no artifact; `RUN_BROKEN` also stops the other `--tune` positions. With 47 as the highest count seen, a bound that is one too small would be neither noticed nor felt.
*Fix shape*: assert in section (i) that the K285 witness takes more than, say, 30 attempts and stays under the constant, by a trace record per attempt; or drop the dead line and say in the comment that only the formula is checked. Add "(the 94th is the harness lever's)" to the constant's comment.

**CHECKS-5. The new node-limit condition of `drop-end-mark` has no witness.** CONFIRMED. Severity: speed (a wasted ladder; no answer or refusal moves). Effort: one `fseq` line.
compile.c:1608, `size_same_nodes_can_help(s->cx) &&`. Plant: condition removed. Sections (a), (f), (i): 151 passes as before; `seq-nodes` has no end mark in its pattern.
Witness: the script's own `W_NODES` with `(\s+){2}$` behind it, `--engine=vm -fprefilter --max-nfa-states=100000000 --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000` (checks/nd1.txt).
Subject rows: five trials, `drop-islands`, five trials, `refuse`. Plant: five trials, `drop-end-mark`, five trials, `drop-islands`, five trials, `refuse`. Same refusal. Without `-fprefilter` the prefilter is gone before the node limit and the two agree.
*Fix shape*: that line as `fseq seq-nodesmark trplain refused "$T5 > drop-islands@size > $T5 > refuse@size"`.

**CHECKS-6. S6019 is seen, but not by the symptom its header names: the plant makes an internal error, not K286.** CONFIRMED. Severity: maintenance / doc. Effort: one `memset` in the plant, or two words in its header.
tests/mech/sabotages/S6019_row_keeps_the_factor.sh says "the pattern is refused, or loses its prefilter, although one fits". Run through section (i): 9 of 15 pass, and all three K286 rows and the K285 witness answer "internal error: re-emitting at --unroll=8 ... state leaked across attempts".
The reason: the plant keeps the ladder's record too, and with `st_fired` gone the self-check now compares it with another artifact. So nothing shows that the stamp comparison of the [K286] block can see K286 itself.
*Fix, tried*: put `memset(st_ok, 0, sizeof st_ok);` in the plant before its `continue` (checks/src/S6019b). Then the defect is K286's own: default stamps "overflowed-prefilter none size-model 1", `-fprefilter` is refused by the DFA, `-fprefilter -fno-prefilter-collapse` is refused for size. 5 checks red, all three [K286] rows among them.
The good side of it: the self-check alone now turns every row that keeps the ladder's record into a loud error, which is why S6010 has no input left (below).

## PROBED-AND-HELD

How the plants were run: sections (a), (f) and (i) of run_fallback_table.sh copied line for line into checks/chk.sh, against four compilers built from each planted compile.c (shipped, `lowsize`, `trplain`, `trlowsize`, `trlowboth`); 151 checks, all green on the subject.
Two `trlowdfa` checks were left out (that compiler was not built). "(i)" below means section (i) alone, 15 checks. About 40 plants, 600 swept patterns, largest attempt-count sweep pattern 336 bytes, largest witness 7 KB. The suites `core`, `sizeterm`, `tunedial` and `boolops` were not run: only the single commands named.

**Rows of the brief**
- S4926: the plant holds, 6 `island` texts red in decline_refusal_check. S5096: 1 text and the audit red (33 cells for 34). S6016: 2 red in (i). S6019: 6 red in (i), see CHECKS-6.
- S5017: K207's own 3d input drops the VM's islands, which the check forbids. S5018: names `--unroll=1` where nothing may be named. S5347: its reach text is gone. S696: the `(?>a){3,30}?cccc` witness stamps `option` instead of `size-model-declined`.
- decline_refusal_check on the subject: 26 texts, 34 cells, rc 0. With the `forced` route switched off 5 of its 6 new texts are red; the sixth, `one-pass-work`, has the same words on both routes and only its presence is checked.

**Plants of my own that an existing check sees**
- Reset skipped for `drop-end-mark`: 4 red; `prefilter-collapse`: 2; `drop-handoff`: 2; `drop-prefilter`: 1; `drop-islands`: 4 (all in (a) or (i)). For `decline-dfa-size`: only the 3d input of run_size_term.sh.
- Reset skipped for one cell: `defo.unroll_k` by S696's witness; `st_ok`, `st_code`, `st_total` by the 3d input (refused there); `st_k`, `st_nodes`, `st_whylen` change nothing anywhere, since a ladder writes them before it reads them.
- `unroll_seen` cleared per run, `size_ladder_seen` left out after a finished ladder, and the refusal not reading it: [K288] small. `probe_one_pass` ignored, and no probe after a ladder: both [K288] large rows. `probe_owed` without its `unroll_seen` clause: [K288] small.
- The seen factor CHOSEN by the later run (ruling 1): red, but by late ladder witness a of K285, not by a [K288] row.
- `drop-end-mark`'s `restart` cell false again, with both formulas lowered to match: the `fit-restart` invariant stops the compile and 2 checks are red. So the invariant is reached.

**Plants that no run of mine sees, and that I could not make harmful**
- The `ENGM_VM` clause of the `forced` route: green in the core check. `-fprefilter` where the DFA is the engine is refused before any machine is built ("-fprefilter requires the VM engine"), so the clause has no input.
- `probe_owed` without `after_one_pass`, `user_k != 1` or `tune_returned`; `unroll_seen` recorded at a returned `--tune` position; a smaller factor allowed to overwrite a larger one; `unroll_could_fit` dropped before the probe; `size_ladder_seen` left out where the last trial FAILED; the probe's refusal reading 0 instead of `unroll_seen`.
  The first three cost at most one more attempt. The `tune_returned` pair would need a refusal in the second `--tune` round after another position's ladder saw a factor that only capacity excluded: not built, SUSPECTED unseen.
- Reset skipped for `sel1-collapse` or `sel1-drop` (no size was measured before them), and for `st_rescue`, `st_capexcl`, `st_past_nodes`: green, older than this change, not pursued. `st_idx` and `st_final_k`: not finished.

**`st_fired`, S6010 and S6015: removed rightly.** By argument: after `fit_row_write` the reset has no condition, so no row leaves the phase FINAL; the only other `continue`s between a ladder and its FINAL attempt are the ladder's own trials and `decline-split`, which fires no row.
By plant: a copy that records the fired rows at each trial and compares them at the next trial and at FINAL. 130 random patterns past lowered limits (78 with a FINAL attempt) and the five witnesses of (i) (30 FINAL attempts): 0 differences.

**Margins of the other witnesses.** K286: K=2 ships at 403,766 code and 882,615 total bytes (96,234 and 117,385 under), K=3 is 73,697 over on code, and with the end mark K=1 is 221,849 over on total. No concern.
cells.tsv: `end_tail` 499 ships, 500, 501 and 550 are refused; `late_pf` 146 ships, 147 and 150 are refused; base and subject alike, so its comments hold.

**The bound, row by row.** 14 retrying rows, one fire each per pass; five restart (`drop-end-mark`, `prefilter-collapse`, `drop-handoff`, `drop-prefilter`, `drop-islands`): 1 + 14 + 6*6 + 1 (lever) + 6*6 + 5 + 1 (probe) = 94.
The two `sel1-*` rows can fire again in the second pass and are not counted, and the five rows of a DFA artifact leave more room than that. `decline-split` stays denied, so it fires once. The first probe stands where a ladder would, and only one second probe can follow it. 480 random patterns: no `internal error`, no failed invariant.

The cap of 4,000 compiles was passed: by my estimate about 5,000 (each full plant run is over 100), all before 19:13, and for some minutes three processes of mine ran at once instead of two.

## End

CRITIC COMPLETE
