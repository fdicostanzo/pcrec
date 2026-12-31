# r69why: the cause of R-67's 13 natural losers at one and two compares (kit request R-69, NEED 1; reading and hand timing)

Lane r69why (opus), branch `lane/memfn-r69why`. Rulings: `r69why_rulings.md` (last applied R-0). Evidence:
`r69why_evidence/` (cause.md is the full reading with its predictions; c/ the texts; mkvar.py the one-change programs; drvd.c the
direct-call driver; linux_cmd.sh and timing_cmd.sh the commands main ran). x86 asm: main's branch `lane/r69why-linux` a2eb0423d,
`docs/dev/lanes/r69why_evidence/linux/r69why_asm.tgz` (same.txt: our 18 texts equal the night's byte for byte).

## The losers (MEASURED by the night run, `r67time_result/cells.tsv`)
g0018 `[\x00-&]{2}[a-z]\b`, g0023 `([\x00-"]{5})(?=\W)`, g0034 `[P-R]{2}[a-z]\b`, g0038 `[K-N][0-9]{2}\b`, g0059 `[\[-`]{2}[a-z]\b`,
on prose, log and source. Instructions and taken jumps a byte are equal for O and N (g0034 log: 7.05 / 7.04, 1.0000 / 1.0000);
only the mispredicts differ (0.0063 to 0.0209 a byte). Per stop byte (COUNTED from the texts) O pays about 0.6-0.96 misses, N 0.9-3.1:
N adds 0.2 to 2.1 mispredicts a stop. At ~20 cycles a miss that is the whole loss (g0034 log: 0.29 of 0.30 cycles a byte).
The winners at the same compare counts (g0033, g0043, g0044, g0053) are the patterns where O was a two-level loop; N saves 1-2
instructions a byte there. On the losers O was already one loop, so N saved nothing and paid the misses.

## The cause, read from the x86 machine code (READ; gcc 15.2 -O2, the night's timed objects)
- The byte loop is the same seven instructions in O and N on all five (load, subtract, compare, `ja` to the head; one taken jump).
- The stop path differs by ONE compare and branch: O runs `lea K(c); cmp n; jae out` (its text's `if (!(c + K < n)) break;`, never
  taken inside a text) before the TEST; N has none, because R-67's loop bounds the pointer at `s + n - K`, which moves that test
  into the loop limit. A stop runs three conditional branches in O (exit, bound, TEST) and two in N (exit, TEST); the TEST's failure
  jumps to the loop head in both.
- Not the cause, as read: `__builtin_expect` (N.noexp's stop path is N's instruction for instruction on x86; the arm64 alignment
  effect does not carry over); alignment (the four placements put both heads at every 16-byte offset of a line); the `\b` block's
  place (it runs on 0.3-10 % of stops).
- Why one fewer branch costs a mispredict on Zen 4 is NOT readable from the code (a predictor fact: HYPOTHESIS). The one-change
  timing below decides whether this branch carries the extra misses.

## The one-change check (predictions in cause.md, written before any timing; timing_cmd.sh at b88245a52, main's box)
| prediction | one change | expected | outcome |
|---|---|---|---|
| P0 | direct calls (driver) | N/O within 0.05 of the night's | HOLDS: 13 of 13 within 0.05 of the night, misses within 15 % |
| P1 | N without `__builtin_expect` | misses back to O's (EXPECTED REFUTED after the asm) | REFUTED (10 of 13 keep over half), as expected after the asm |
| P2 | O with `__builtin_expect` | O gains N's misses | REFUTED (0 gain; gcc rotated O's loop) |
| P3 | controls g0049, g0033 | no move; g0033 keeps its saving | g0049 HOLDS (within 0.24 %); g0033 half NOT JUDGED (g0033.N.noexp not in the timed list) |
| P4 | placements | the loss at all four | HOLDS for N (all 4 placements, 13 of 13); second half void |
| P5 | N.bnd: N walks to n and tests `c + K < n` on the stop path | misses a stop within 0.15 of O's on 9+ of 13 cells | HOLDS: 13 of 13 within 0.15 a stop of O; machine code N plus that one branch |
| P6 | O.n2: O's walk bounded at `c + K < n` (gcc drops the stop-path bound) | O gains half of N's extra on 7+ of 13 | REFUTED as written (13 of 13 equal O); gcc rebuilt O.n2's loop (2 jumps a byte), so it did not isolate the branch |
| P7 | g0033.N.bnd, g0042.N.bnd | instructions within 0.3 a byte of N's | HOLDS (+0.01 to +0.21 instructions a byte) |

VERDICT: the cause is CHECKED by one change (P5): N.bnd, R-67's loop with O's stop-path bound branch put back and nothing else changed
in the machine code, has O's misses on 13 of 13 cells (misses a stop: N 0.86-2.81, N.bnd 0.49-0.93, O 0.55-0.97). The reverse check
(P6) did not isolate it (gcc rebuilt O.n2's loop). Figures: `r69why_evidence/cause.md` RESULTS; run: main's lane/r69why-linux
1f58cd3da, 15:00-15:23, box quiet, rc 0. Why Zen 4 mispredicts more without the branch is not read (a predictor fact).

## Can it be mended in the kit's text? YES (MEASURED on the 5 losers and 2 controls; no kit change built here)
- Form (gcc arm only; clang compiles O's text and is unaffected): keep R-67's one loop, but bound the pointer at `s + n` (not
  `s + n - K`) and test `c + K < n` on the stop path before TEST, exactly as O does: N.bnd's text (`r69why_evidence/mkvar.py`, `bnd`).
- x86 cost: nothing a byte (the byte loop is unchanged, 5.010 instructions on `none` against 5.009); about three instructions a stop
  (+0.02 to +0.10 instructions a byte at rare stops, +0.5 to +0.75 at 17-25 % stops). Cycles against O on the 13 loser cells 0.943 to
  1.041 (over 1.00 only g0018 and g0023 on source, 25 % stops); against N on the losers' natural texts 0.79 to 1.05; on the winner
  g0033, 3-4 % better than N; g0042 0.98-1.03 of N. arm64 gcc adds a second induction variable in this form (READ, gcc-16), so the
  Mac's form needs its own reading before the build.
- The 24 losses of the bit test at three compares (README) are a separate cause: the bit test's own instructions (12 a byte against
  9), not the stop path. Where the bit test earns its place (R-69's second NEED) is NOT measured here: that needs patterns neither
  run has seen and a rule frozen before the run, which is the build lane's. N.bnd changes only the stop path, so it does not touch
  that question.
- The same loss on another route today: none found. O, today's loop, has the bound test; clang compiles O's text.

## Patterns for the suite
None: every arm and variant gives the same matches and hash on prose, log, source, records and short (Mac answer check, 6 programs
for each of 9 patterns). No pattern had a questionable answer.

## STATE AT HANDOFF
STATE: done. The cause is read and checked; it is mendable in the kit's text (N.bnd's form); nothing was built.
OWED: none.
Last ruling applied: R-0.
