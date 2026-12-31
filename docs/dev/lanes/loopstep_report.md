# loopstep: what mending two loop faults would move and gain (no build)

Lane loopstep, 2026-12-31, on lane/grouprest 40d2893d9. Nothing under src/, cli/, lib/, memfn/src/ or tests/ changed. Zen 4, gcc 15.2 -O2 decides, clang 21 -O2 beside.
"Cycles" are user cycles for one byte of text unless a row says otherwise. The rule was committed first (`loopstep_rule.md`, 7ced6275c) and amended once (db171d8b6, see Timing).

## Summary

- **The joined step (landmark walk): worth mending. The repeated test: leave it.**
- The joined step slows 11 of the 7,457 test-suite patterns that compile (14 with groups off): those whose landmark is a set of bytes, found by a byte loop. The other 100 (150) landmark patterns use `memchr` and do not have it.
- On those 14, plain text costs about 3.2 to 4.0 cycles a byte today. The mend in pcrec's own text saves about 0.8 to 1.0 at the middle, 3.0 at best, under gcc.
- Its losses under gcc, both explained: `(\p{Lowercase}+)\p{Uppercase}` on the records text, 6.9 to 7.7; `\w+\s[0-9](?:$|\s)` on 4 KB of blanks, 6.8 to 8.5, which comes and goes with where the code lies.
- The same mend in the kit's loop text loses nowhere under gcc and saves a little less. By the rule it is the first choice; it needs the kit.
- clang does not join the steps (one pattern excepted). There the mends are a wash: pcrec's form 7.9 gained, 8.6 lost; the kit's 16.0 gained, 2.7 lost, summed over 126 measurements.
- The repeated test stands in 760 patterns (1,008 with groups off). Taking it out helped 8 of 77 drawn patterns, by 0.1 to 1.7 cycles, and cost up to 8 cycles on others.
- Why: without the test gcc compiles the "remember this match end" line another way, which is slow where matches are dense. No form tried gains more than it loses by the rule.
- No form gave a wrong answer: 972 programs, every start, against libpcre2.

## Premise

Quiet box, 16 code placements (`loopstep-timing.job`, first part).

| what | grouprest | here | off by |
|---|---|---|---|
| `\b(\w\w)\b` on the DFA, prose / log / source / records | 12.44 / 6.82 / 11.59 / 6.91 | 12.42 / 7.08 / 11.60 / 6.90 | at most 3.8 % |
| the same without the test | 11.46 / 5.30 / 10.71 / 5.65 | 11.57 / 5.77 / 10.82 / 5.81 | at most 8.9 % |
| `\p{Lowercase}+\p{Uppercase}`, 4 KB, no match, cycles a call | 8237 | 8219 | 0.2 % |
| the same with an empty asm after the loop | 4152 | 1.06 a byte, about 4340 | 5 % |

The last row needs care. Form J1 here put the asm one line lower, behind `if (landmark_position >= subject_length) return 0;`, and read 8224: the extra jump is gone (4104 taken jumps, not 8199), but
gcc now keeps the position on the stack and reloads it for every byte. On grouprest's line it does not. So the asm's worth hangs on the line it stands on. The 1.06 is a short direct check (`clk.c`), not a queued timing.

## Sites

**The repeated test.** One place writes it, `pf_close` (src/gen/emit_dfa.c), called at four sites, all in the DFA scan. Every one of the 760 (1,008) texts that carry it is the forward unanchored scan.
The VM has no such test: its attempt loop carries the width in its bound. The head's own test runs once a call and is not the fault.
House rule broken: `docs/dev/lanes/minw_report.md` F3 and F5 and `docs/spec/tuning.md` §2.55¶1 say one comparison for each landing of the filter; the text asks at every byte the scan spends in its start state.

**The joined step.** Counted, not guessed: 5,724 compiled artifacts, taken jumps for each byte today and with an asm in each byte loop (`loops.py`, `cnt.c`; only texts with at most one match in 16 bytes are judged).

| loop | writer | patterns with the extra jump, gcc | clang |
|---|---|---|---|
| landmark walk, byte loop | pcrec's step, the kit's loop | 11 of the 11 distinct spellings, 1.00 extra | 1, 2.00 extra |
| DFA scan's skip loop | the kit's loop, pcrec's step | 5, 0.58 to 1.80 | 7, 0.25 to 1.00 |
| the VM hybrid's skip loop | the same | 7, 0.25 to 1.00 | 0 |
| VM attempt loop's start seek | pcrec's step | 1, 1.58 | 18, 0.34 to 1.96 |
| handoff and reverse walks | pcrec | 0 | 0 |
| the kit's window search and its byte loop | **the kit's** | 14 and 12, 0.30 to 2.00 | 12 and 6, 0.25 to 1.00 |

Only the landmark walk has it on every byte-loop pattern. The DFA and VM rows are few and were not timed. In those rows an extra jump can also belong to the scan's step itself; I did not trace each one. The kit's rows are covchoice's cause 1 and are left to the kit.

## Movers

7,997 corpus rows, 7,457 compile, each with groups at default and off (`census.py`; the plant against the tree, `verify.txt`).

| mend | groups at default | groups off | route |
|---|---|---|---|
| the repeated test, any form | 760 | 1,008 | DFA, unanchored |
| of these, skip by a byte loop, where the test repeats at every byte that stays in the start state | 298 | 335 | |
| the joined step, planted on every landmark walk | 111 | 164 | DFA, landmark walk |
| the joined step, only where the loop is a byte loop | **11** | **14** | |

`scripts/emit_sweep.py` agrees on its own population (9,633 command lines, 8,952 compile): 745 move for the test, 135 for the step, 0 on `--engine=vm`; 5 and 0 of 40 composed sources.
Removing the test also moves 4 (5) VM artifacts such as `\p{L}{7,}` in UTF-8, by one number: the size of the refused DFA in `ENGINE_WHY`.

## Forms tried

| form | change | whose text |
|---|---|---|
| T1 | test only where the skip moved | pcrec |
| T2 | the skip loop stops at the last place with enough bytes | the kit; its general form is request R-40, waiting on its trigger |
| T3 | no test in the scan, only at the head | pcrec |
| T4 | same test, same place, as `position > length - W` | pcrec |
| J1 | an empty asm behind the byte loop | pcrec |
| J2 | the byte loop as `if (..) do .. while (..)` | the kit |
| J3 | the next start is computed when the landmark is found; a failed landmark only goes round | pcrec |

**Why the answers stand.** T: the test only ends a search early. From the start state the machine needs at least W more bytes to accept, so where fewer remain a scan without the test reaches the end with no accept and returns the same "no match".
`length - W` cannot wrap, because the head has already returned where fewer than W bytes remain. T1 keeps the early stop at every landing the skip moved to; where it did not move, at most W-1 more bytes are stepped. J: the same positions are tried in the same order.
**Run:** 972 programs, every form that applies, every start, against libpcre2 (`answers.txt`): no wrong answer. 41 programs could not be judged: libpcre2 refuses 34 of the patterns, gives up on 4, and 3 have no form.
No form names a compiler (D252). pcrec emits no asm anywhere today and the kit's gate refuses it, which with the line above speaks against J1.

## Timing

**The first run is void.** Its control, today's code under a second name, read 0.123 cycles a byte (3 a call) slower than today on the texts of short subjects, in every placement.
Cause, proved by `loopstep-order.job`: the driver (`capnight_evidence/drv.c`) calls all arms through one indirect call, which is cheaper for the arm it called first; with the control named first the sign turns, with direct calls it is gone.
The rule was amended (driver only; units, forms, texts and bars unchanged) and committed before the second run. I had seen the first run's figures by then. The premise figures above come from that driver; they are long texts, where the control agreed.

Second run, 229 programs, 9 texts, 16 placements, the control within 0.001 at the middle of every text. Cells over the bars, with summed cycles a byte:

| population | form | gcc: lost | gcc: gained | clang: lost | clang: gained |
|---|---|---|---|---|---|
| joined step, 14 programs, 126 cells | J1 | 3 cells, 0.89 | 72, 89.1 | 1, 0.90 | 8, 5.4 |
| | **J2** | **0** | 85, 108.2 | 9, 2.68 | 22, 16.0 |
| | **J3** | 2, 2.56 | 91, 127.4 | 17, 8.58 | 10, 7.9 |
| landmark by `memchr`, 122 programs | J3 | 0 | 1, 0.2 | 0 | 8, 4.3 |
| repeated test, 77 drawn programs | T1 | 21, 7.95 | 19, 21.1 | 19, 9.28 | 4, 8.4 |
| | T2 (21 programs) | 13, 36.6 | 25, 10.3 | 0 | 32, 14.8 |
| | T3 | 21, 22.0 | 13, 8.0 | 13, 5.76 | 9, 10.3 |
| | **T4** | 9, 6.08 | 5, 1.0 | 1, 0.25 | 6, 2.9 |
| grouprest's 17, the 12 with the test | T1 / T2 | 13, 5.50 / 4, 1.15 | 0 / 19, 12.6 | 20, 5.51 / 2, 0.98 | 1, 0.2 / 24, 8.6 |
| | T3 / T4 | 9, 3.92 / 5, 2.44 | 13, 10.1 / 0 | 6, 2.59 / 1, 0.16 | 10, 3.0 / 2, 0.5 |

Three of the 80 drawn T programs were not timed (libpcre2 refuses two, gives up on one). One T1 loss under gcc and two clang losses held in fewer than 3 of 4 placement groups and are listed as "placement", not counted.

J3 under gcc, middle of the 14 programs: prose 3.22 to about 2.4, log 3.43 to 2.6, source 3.19 to 2.3, no match 2.26 to 1.3, short subjects 3.2 to 2.4; dense matches 16.0 to 15.8.

**By the rule.** Joined step: J2, the only form without a loss under gcc. J3 is the first choice in pcrec's own text. Repeated test: STOP. T4 has the fewest and smallest losses, and they are six times its gains.
T1 gains more than it loses on the draw, but nothing at all on grouprest's 17, the patterns the fault was found on.

**Causes (D233).** Every loss with its jumps, instructions, wrong guesses and figure by code place: `causes.gcc.txt`, `causes.clang.txt`. The ones that matter:

- J3, `(\p{Lowercase}+)\p{Uppercase}` and its twin without the group, records, +0.8: J3 keeps two positions alive, gcc runs out of registers and reloads two table addresses for each byte of the walk forward (28.2 to 29.3 instructions). Checked with a form that keeps one position (J4): the loss is gone, but gcc joins the steps again and the gain goes too (3 cells of 153).
- J3, `\w+\s[0-9](?:$|\s)`, blanks, +1.74: the same code reads 7.0 in half of the placements and 10.0 in the other half, by its offset within 64 bytes; today's reads 6.5 or 7.0. Every blank is a landmark here, two more jumps each.
- J1, three cells of one pattern: the stack reload described under Premise.
- T2 and T3 on dense text, +2 to +8: fewer jumps and fewer instructions, yet slower. Without the test gcc turns "if accepting, remember the end" into a conditional move, and each byte then waits for the last. Checked by switching that step off (`-fno-if-conversion` and its two relatives) on the three patterns with a loss above 3 cycles: their slow forms fall from 18.2-22.6 cycles to 9.4-12.3.
- T1: one more value to keep and compare, 0.2 to 3.3 more instructions a byte in most of its losses.
- T4, five `\p{..}` patterns on short subjects, +0.9: same jumps and instructions; the figure changes with the code's place. The place is the only difference I found; I did not prove it further.
- The remaining T losses (0.1 to 0.7) have counts beside them but no single-change check. Since T stops, I did not chase them.
- clang, J3: 0.5 to 0.7 more jumps for each byte on the four `(?:^|b)[a-c]+\d` spellings. Counted, not checked by a change.

**Box time:** 593 + 80 + 493 + 78 s, 20.7 minutes in four queue jobs: just over the 20 allowed, because of the void run. Short counting runs came on top, outside the queue.

## What a build needs

**The joined step, J3 (pcrec alone).** `emit_landmark_walk` in src/gen/emit_dfa.c, about 12 lines, and only where `hit.reads_table` is set, so 11 (14) corpus patterns move instead of 111 (164).
- Checks run against the plant on all landmark walks: `run_landmark_walk`, `run_start_landing`, `run_dfa_stamps`, `run_search_pinned`, `run_prechecks`: all green (`sweep_and_checks.txt`). The full suite was not run.
- Sabotage: S1821 changes the line `landmark_position++;` after the verify, which J3 removes; its text must be rewritten. S1827 reads the reach guard, which stays.
- Spec: no sentence describes this loop's step; none to change.

**The joined step, J2 (the kit).** The loop's text at the landmark site (`DELEG_LMHIT`) as `if .. do .. while`. Timed at this site only. Every other table loop is the same kit text and would need its own timing before it changes. It takes a request to the kit, which main files.

**abi:** no step for either. D207: a change to the program text alone is not an interface change. The identity gate's whole-file pin is re-pinned if a pinned file moves.

**A test that would have caught them.** None exists: the checks that use `objdump` read calls, attributes and sizes, not jumps in a loop. `cnt.c` counts taken jumps exactly: 4 KB without a match must take about 1 a byte, today 2.
It needs the CPU's counters, which I have not tried on the cloud runners. For the repeated test, the row `[1.3b] DFA pf_close check` in `run_prechecks.sh` asks only that the text is there.

**The repeated test, if it is taken up again:** `pf_open` and `pf_close`, about 5 lines; that same `run_prechecks.sh` row (the one check T3 turned red); sabotage S3072; `tuning.md` §2.55¶1; the corpus pins of artifact sizes, not listed one by one.

**Recommendation.** Ask the kit for J2 at the landmark site. If a kit change is not wanted for 11 patterns, build J3 behind `hit.reads_table` and accept its two losses. Leave the repeated test, and correct the sentence in §2.55¶1 that says "one per candidate the filter lands on".

**Found on the way, not chased:**
1. The conditional move costs today's code too. With the three gcc switches, dense text falls from 15.0 to 10.6 (`\bab(?:cab)*d`) and from 12.4 to 9.7 (`[a-c]{2}(?<!\W)b?`). Three patterns, one repeating text each, one placement; natural text not tried.
2. Every lane that timed with `capnight_evidence/drv.c` (covchoice and grouprest among them) has the first-arm bias: up to 3 cycles a call, seen here on short subjects only. Their short-call figures deserve a second look.
3. T1 only where the skip is not a byte loop lost 1.8 and gained 19.3 on this draw. That condition was seen after the data, so it needs a fresh draw.

## STATE AT HANDOFF

- Branch lane/loopstep, evidence in `docs/dev/lanes/loopstep_evidence/`. The plant is `plant.diff`; its borrowed tree is returned.
- Last ruling applied: none; the rulings file was empty at every look.
- OWED: none. Patterns for the suite: none new; every pattern named here comes from the corpus or grouprest's set.
- Not done: the full test suite with a plant; timing of the DFA and VM sibling loops; J1 on grouprest's line over all 14 programs.
