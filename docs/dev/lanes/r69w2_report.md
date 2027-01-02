# r69w2 report: D233's causes for job 114's cells over 1.10 (R-69 v2), and the check job that tests them

Lane r69w2 (opus, measurement analysis), branch `lane/memfn-r69w2` cut from `lane/memfn-r69data` 21c1a4996. Brief: the manager's
message of 2027-01-02. Rulings file `r69w2_rulings.md`: empty at every checkpoint (no R-n applied).

## What was read, and the limit

- Job 114's `times.out` (`r69btime_run114/`), read by two readers written here: `r69w2_evidence/cells69w2.py` (per cell, the four
  placement medians of O, N and O2, verdict69b.py's figure) and `r69w2_evidence/cause69w2.py` (the same cells, plus the OTHER columns
  of the timer's line for the same runs: instructions, taken jumps and wrong guesses a byte; it sorts each cell over 1.10 into ONE
  group by the first rule that holds, its header has the rules). Their outputs are committed: `cause114.tsv` (the 105 cells),
  `cause114_swap.tsv` (the same rules with O and N exchanged: where TODAY's text loses to N's, for D233 (4)), `over110_114.tsv`.
- `r69br_p2_x86.tgz`: main's x86 jump listing of O and P2 (`jumps_all.py` summaries: jumps and instructions a byte, which branch is
  taken), unpacked in scratch. It holds no instructions.
- The C of O and N for every row (lane r69br's Mac emission, `scratch/r69br/mac2/{ob,p2}/c/`; N's text equals P2's on all 593 rows,
  r69bt), and the kit's row at ba9473e61 (`memfn/src/window_ren.c` `loop_walk_holds`, `window_find.c` `wf_loop_define`).
- **The limit.** This Mac has no gcc that writes x86 code, and the verdicts are Linux. So part (1) is read from the counters the
  timer took on the Linux box, from the placement pattern, and from the C, not from an instruction listing. The listing is the
  check job's FIRST step (below): it prints the walk's byte loop of every losing row, in job 114's own objects, with its head
  offset, length and 64-byte lines at each placement, and its instructions; twelve predictions (L1 to L12) say what it will show.

## The cells over 1.10, grouped by cause (every cell has a group)

c.wd: 82 of 1179 cells. c.z: 23 of 1066 cells. Both counts equal the verdict's listing. Groups (`cause114.tsv`, column `group`):

| group | c.wd cells | c.z cells | rows | what the counters and placements show |
|---|---:|---:|---|---|
| STEP | 23 (20, plus 3 STEP+LEVEL) | 6 | wd b0022 b0027 b0088 b0091 b0064; z b0246 b0238 | equal instructions and taken jumps; N slow in ALL four rounds of one or two placements, level with O elsewhere |
| LEVEL | 31 | 5 | wd b0061 b0062 b0067 b0064 b0079 b0088 b0107 b0108 b0112 b0039; z b0219 | equal taken jumps, equal or FEWER instructions; N at 2.0 a byte at all four placements where O reaches 1.5 at two or three |
| STOP-PATH | 12 | 10 | wd near b0029 b0031 b0033 b0057 b0062 b0067 b0088 b0112, dense b0031 b0038 b0054, short b0091; z near b0174 b0180 b0184 b0188 b0197 b0207 b0219, dense/log/short b0219 | N retires more instructions (+0.3 to +8) and more taken jumps (up to +2) a byte, at every placement |
| MISPREDICT | 8 | 1 | wd freq b0002 b0028 b0039 b0044 b0052, prose b0039 b0044, source b0044, records b0086; z source b0162 | N takes +0.02 to +0.13 more wrong guesses a byte, about 13 cycles each, at least half of the loss |
| SPLIT | 8 | 1 | wd b0000 (2) b0032 b0039 b0041 b0044 b0047 b0052; z b0149 | equal counts; N's slow placement is slow in only two or three of its four rounds |

### The c.wd group near 1.25 (b0022, b0027), then b0064 and b0088: STEP

- **(1) What costs more.** b0022 `\b([\xcc-\xff]{3})\b` and b0027 `\b([\x96-\xff]{3})\b`, all six texts where the stop is rare:
  O runs 1.00 cycles a byte at all four placements. N runs 1.00 at pads 0, 16 and 32 and **2.00 at pad 48, in all four rounds**
  (for example records, b0022: O 1.001 1.000 1.000 1.000, N 1.000 1.000 1.000 2.002). The mean of the placements gives 1.25. Both
  loops are the same size: 5 instructions a byte and one taken jump a byte in both arms (`jumps_all`: O j=1 i=5, N j=1 i=5; the
  timer: 5.011 against 5.012 instructions, 1.002 taken jumps a byte). What N adds is WHERE the loop sits: a whole extra cycle a
  byte at one placement in four, with nothing else changed, is a loop body that crosses a 64-byte line there (Zen 4 fetches a
  crossing loop in two cycles). O's index loop fits inside one line at all four placements; N's pointer loop (`*P` against
  `S[C]`, a different encoding and head) does not at pad 48. Predicted by listing: L1 to L4.
  b0088 `[\x09\x19r][aeiou]{2}` and b0091: the same step one level up, 2.0 to 3.0 a byte at pad 0 (b0088) and at pads 0 and 16
  (b0091, an 11-instruction loop, long enough to cross at two placements). b0064 `[\x1d-\x1ft][ \t][A-Z]`: 3.0 at pad 16 (a STEP)
  on top of a LEVEL (below): records O 1.54 1.54 2.04 1.54 against N 2.05 3.04 2.08 2.05; its 1.38 is the sum of both causes.
- **(2) The row.** `loop_walk_holds` (`window_ren.c`, ba9473e61) admits every site of 1 to 4 compares, the plain resume and d >= 0;
  `wf_loop_define` writes the gcc arm `{ P = S + C; for (; P < L; P++) { if (__builtin_expect(!(STOP), 1)) continue; .. } }`. No
  row or condition chooses a layout: the loop's bytes and their place are gcc's. What the row does choose is to replace a loop
  that may ALREADY take one jump a byte. It cannot see that (the count is the compiler's), and where it is so, no gain can
  offset a placement step. The losers sit there: on the texts where the stop is rare (natural, none, late), 57 of c.wd's 64 cells
  over 1.10 are on rows whose O loop already takes one jump a byte, with N's instruction count or one more (33 such rows:
  N/O 0.977 on their 198 cells, 32 of them over 1.10; O's taken jump on the bound, 14 rows: N/O 1.026 on 84 cells, 18 over 1.10).
  On rows where O takes two or more jumps a byte, 5 cells of 132 are over 1.10 (N/O 0.41 to 1.08 by row group); 2 cells are on
  rows with no loop read.
- **(3) The check.** NA: N's text compiled with `-falign-loops=64`, ONE flag, which starts the loop at a line so that no
  placement makes it cross. Predicted: b0022 and b0027 re-timed as N give 1.20 or more (P1), as NA 1.03 or less (P2); every STEP
  cell as NA 1.05 or less (P3).
- **(4) Another route today.** Yes. O's own text loses the same way on other rows: by the same rules with the arms exchanged,
  O is slow in all four rounds of one placement where N is level on 56 c.wd cells and 32 c.z cells (STEP and STEP+LEVEL in
  `cause114_swap.tsv`). Examples: b0001, b0003, b0025, b0037, where O is 2.0 a byte at pad 16 and N is 1.0 at every placement. The
  step belongs to any byte loop near a line edge. N lands there on 29 cells; O lands there on 88. Controls in the check: P4 (O/N
  1.20 or more reproduces), P5 (OA/N 1.03 or less), and L10 to L12.

### LEVEL (c.wd 31 cells, c.z 5)

- **(1)** O reaches 1.5 cycles a byte at two or three placements. N sits at 2.0 at all four. Example: b0061 none, O 1.51 2.01 1.51
  1.51 against N 2.01 2.01 2.01 2.01. Both retire one taken jump a byte. N retires the same instructions (b0061, b0064, b0067) or
  ONE FEWER (b0062, b0107, b0108: −1.00 a byte). So it is not work and not a placement, because all four offsets were tried and
  none reached 1.5. It is the loop's SHAPE. On these rows O's taken jump is the bound test (`Otk=END`: b0061 b0062 b0064 b0067
  b0079 b0086); N's is the byte test at every row (`Ntk=BYTE`). gcc orders N's blocks with the back edge on the stop test.
- **(2)** The same row. The text that tells gcc the order is the hint `__builtin_expect(!(STOP), 1)` in `wf_loop_define`'s gcc arm.
- **(3)** Two readings, each predicted with a number: P6 says the alignment (NA) does NOT mend it (NA/O 1.15 or more); P7 says
  dropping the hint (NH) does (NH/O 1.05 or less). P7 has LOW confidence. If both miss, the group is unexplained beyond "the
  loop's shape", and the listing says which instructions differ.
- **(4)** It runs both ways today. N reaches the lower level where O does not on 13 c.wd cells (LEVEL in the swap: rows b0025
  b0026 b0059 b0092 b0114 b0119).

### STOP-PATH (c.wd 12, c.z 10)

- **(1)** On `near`, nearly every byte is a stop that fails the window test. b0180 `\b[D-G]`: O 14.0 instructions and 1.0 taken
  jumps a byte (2.7 to 3.0 cycles); N 22.0 instructions and 3.0 taken jumps (4.0 cycles) at every placement. The text says why.
  At each stop N leaves its hinted loop by a taken jump to the out-of-line stop block. There it computes `C = (size_t)(P - S)`,
  tests the window's bound (`C < N`, written at every site by `wf_loop_define` although at d = w = 0 the loop's `P < L` already
  holds it), runs the window test and jumps back to `P++`. That is two taken jumps a stop that O's loop does not take: O falls out
  of WV's `while` into the test and re-enters the walk. The c.wd near cells (b0031, b0033: +2.0 instructions, +1.0 jump a byte) are
  the same path with a longer test.
- **(2)** `wf_loop_define` (`window_find.c`, ba9473e61), the `g` text: the hint, and the stop block `C = ..; if (!(BOUND)) break;`.
- **(3)** NH, the ONE text change (`mkvar69w2.py nohint`: `if (__builtin_expect(!(STOP), 1)) continue;` becomes
  `if ((!(STOP))) continue;`). Predicted: NH/O 1.10 or less (P8); NH's taken jumps within 0.2 a byte of O's (P9); N's extra jumps
  reproduce, +0.60 a byte or more (P10; job 114 reads +0.755); alignment does not mend it (NA/O 1.15 or more, P11).
- **(4)** No O text holds a hinted loop: 0 of the 270 O files contain `__builtin_expect(!(`. The route to today's loop at these
  sites is the deny `--memfn=no-walk-loop` (`tuning.md` §2.67). The opposite loss, more work a stop in O's own loops, is what N
  wins on 329 c.wd and 269 c.z cells (STOP-PATH in the swap).

### MISPREDICT (c.wd 8, c.z 1)

- **(1)** On `freq` (a common stop byte, an unpredictable test) N takes +0.07 to +0.13 more wrong guesses a byte (b0039 freq: about
  1.7 of its +2.6 cycles) and one more instruction a byte. The prose, source and records cells of b0039 and b0044 take +0.02.
  This is r69why's class of effect (gcc's layout of the gcc arm changes the branch guessing; `r69why_evidence/cause.md`), read here
  from the counters only.
- **(2)** The same row and hint. **(3)** NH/O 1.08 or less (P13, LOW confidence); N's extra misses reproduce (P12).
- **(4)** It runs both ways: O guesses worse than N on 9 c.wd cells (swap: rows b0000 b0029 b0032 b0049 b0059 b0081 b0096 b0114).

### SPLIT (c.wd 8, c.z 1): partly unexplained

- **(1)** The counts are equal, and N's slow placement is slow in only two or three of its four rounds (its median sits at a half
  level). This is the process's two levels, the effect the rule's figure was chosen against (`r69bt_evidence/null_choice.txt`).
  b0149 is a window-test-`(1)` row: there N's WL is the `#else` line, today's loop, so N compiles to O's machine code, and its cell
  (1.128) is a process draw, not a text cost.
- **Unexplained: why.** Verdict B5 (2) prints N in two levels on 12.5 % of c.wd placements against O's 6.7 % and O2's 6.8 %. Why
  N's objects split twice as often is NOT explained by this reading. The check times these cells again (P14: at least 6 of 9 do not
  reproduce).
- **(4)** The swap holds 1 such cell for O.

## The two splits asked for

- **By placement** (N's placements slow in all four rounds, over the cells over 1.10; pads 0 / 16 / 32 / 48): c.wd 46 / 47 / 26 / 46,
  c.z 22 / 15 / 16 / 14. The losses are not in any one placement.
- **By text-pinned rows** (N 212, O 133, printed by 107): NOT in this lane's inputs. Job 114's verdict prints only the counts;
  the per-row list is job 107's `B/place.txt` on the Linux box. The check job's first step prints it, as `PINSPLIT` lines: per
  class and per group, the losers on rows text-pinned in N and in O. What the data already fixes: a STEP cell is slow at some
  placements and not others, so N's loop MOVED with the padding on those 29 cells, and none of them is text-pinned in N.

## The check job (D233 (3))

`docs/dev/lanes/r69w2_evidence/141-kit-r69w2time.job` (named 141 with its not-before 2027-01-03T01:05 by the manager after the lane; the lane's text was sha256 d08d6edd31ddc925f09e161c0f98e85165b96404a075462ffdb7da6423ddebe0).
The manager names the number and the window.

- **Reads** job 107's build `B` (`/var/tmp/pcrec-pcrec/scratch/r69btime/build-ba9473e61`), verified against B's manifest by
  114's own verify text. It NEEDS B intact. **Writes** only `/var/tmp/pcrec-pcrec/scratch/r69w2time/run-9b74c5217`.
- **Steps** (`r69w2run.sh`): (a) the listing of job 114's own objects, `loop69w2.py`, with the `PINSPLIT` lines; (b) build NH, NA
  and OA for 43 rows, each at 4 placements the way 107 built O and N (`place69b.py pad`), with O, N and O2 linked in as 114's own
  objects; (c) time 43 rows x 6 arms x 16 rounds with R-67's timer, changed only to take the arms as an argument
  (`ptime69w2.py`, `ptime_vs_r67time.diff`); (d) read with `check69w2.py` against `pred69w2.tsv`. The 43 rows are the 39 with a
  cell over 1.10 and 4 controls where O lost a placement. The build runs inside the job, before the first cycle, never during the
  timing; there is no separate build job.
- **Tools and predictions frozen** at WSHA 9b74c5217 (pred69w2.tsv sha256 932f8192...). Last line:
  `CHECK69W2 predictions 27 met M missed K`. A MISSED line is a finding, never a re-run. est 700 s, cap 2400 s; `--ready` is 114's.
- **Dry run**: only in a scratch clone on the Mac (`R69W2_M=<clone>`), `dryrun_mac.out`, rc 0: both selftests pass and the
  declarations print; B is not there on the Mac. The build, listing and time steps were not run on the Mac: place69b's pad needs
  gcc's ELF `.s`. The reader was also run on job 114's own times: it reads P1 1.247, P4 1.235, P10 0.755, P12 0.074 and P15 1.85 %
  there, and names every cell set it needs.

### Predictions (before the run, with a number each; `pred69w2.tsv`)

| id | cells | predicted | job 114 |
|---|---|---|---|
| L1-L4 | b0022, b0027 | N's loop crosses a 64-byte line at pad 48 only; O's at none | N 2.0 at pad 48 only |
| L5-L9 | b0091, b0246, b0088, b0064, b0219 | N crosses at 0,16 / 0 / 0 / 16 / 16, its slow placements | |
| L10-L12 | b0001, b0025 (controls) | O crosses at pad 16; N at none | O 2.0 at pad 16 |
| P1 | STEP b0022, b0027 | N/O >= 1.20 | 1.247 |
| P2 | the same | NA/O <= 1.03 | |
| P3 | every STEP cell | NA/O <= 1.05 | N/O 1.200 |
| P4, P5 | controls | O/N >= 1.20; OA/N <= 1.03 | O/N 1.235 |
| P6 / P7 | LEVEL | NA/O >= 1.15 / NH/O <= 1.05 (low) | 1.231 |
| P8-P11 | STOP-PATH near | NH/O <= 1.10; NH-O jumps <= 0.20; N-O jumps >= 0.60; NA/O >= 1.15 | 1.277; +0.755 |
| P12, P13 | MISPREDICT | N-O misses >= 0.01 a byte; NH/O <= 1.08 (low) | 1.182; +0.074 |
| P14 | SPLIT | at least 6 of 9 cells N/O <= 1.05 | 1.149 |
| P15 | all cells timed | null <= 3 % | 1.85 % |

## What a fix would have to hold (not proposed as a plan)

The defect class: a text that is answer-identical and does at most today's work, with its instruction order and place left to the
compiler, then measured where today's loop already takes one jump a byte. Each group points at one part of the gcc arm:

- The stop path and the hint (STOP-PATH, MISPREDICT, perhaps LEVEL): NH tests it.
- The place (STEP): this is also today's loss on 88 cells, a property of any byte loop near a line edge and not of R-69.

`wf_loop_define`'s own note binds any change to the loop, its bound or its hint: a new timing is owed first.

## Patterns for the suite

None. Every cell is answer-identical: the timer's match hash is equal across arms (the verdict would read FAILS both otherwise).
No pattern's answer was in question.

## Files

- `docs/dev/lanes/r69w2_report.md` (this file).
- `docs/dev/lanes/r69w2_evidence/`:
  - readers: `cells69w2.py`, `cause69w2.py`;
  - outputs: `cause114.tsv`, `cause114_swap.tsv`, `over110_114.tsv`;
  - the check: `141-kit-r69w2time.job`, `r69w2run.sh`, `mkvar69w2.py`, `loop69w2.py`, `ptime69w2.py`, `ptime_vs_r67time.diff`,
    `check69w2.py`, `pred69w2.tsv`;
  - the Mac dry run: `dryrun_mac.out`.

## STATE AT HANDOFF

OWED: none of this lane's own work. The check job's RUN is the manager's to queue (it names the number and window); it is not queued.

- Analysis COMPLETE from job 114's times and counters: every one of the 105 cells over 1.10 has a group, and none is left without
  one. The SPLIT group's "why twice as often in N" is stated as unexplained. The x86 instruction listing is OWED: it is the check
  job's first step, with the predictions L1 to L12.
- The check job is written, pinned and dry-run in a scratch clone (rc 0). It has NOT been queued: the manager owns the number
  and window. Owed: its run, whose last line is `CHECK69W2 predictions 27 met M missed K`, in
  `/var/tmp/pcrec-pcrec/scratch/r69w2time/run-9b74c5217/check.txt`. It needs job 107's B intact.
- Rulings: `r69w2_rulings.md` is empty; no R-n applied.
- lane/memfn-r69z1 was not touched. Nothing was built on the Mac, and the Mac lock was not taken.

## Manager addendum (2027-01-02): if alignment is the cause, the form it would take in the TEXT

Main asked: NA and OA carry `-falign-loops=64`, a flag for the whole file, but a landing cannot rely on the user's compiler flags. Which form would the emitted text take? These are candidates only: none is built or timed, and 141 tests the flag alone.
- (a) **A per-function gcc attribute** on the function that holds the walk: `__attribute__((optimize("align-loops=64")))`. This is the flag's exact effect, limited to that function, and it sits inside the kit's existing gcc-only arm (D252 allows a compiler `#if`, not a CPU one). Its weakness: gcc documents the `optimize` attribute as meant for debugging, and it resets the other -O options of that function on some versions. It therefore needs a listing check that nothing else in the function moved.
- (b) **An in-body alignment directive** before the loop head: `__asm__ volatile(".p2align 6")`. It aligns the byte where the asm sits. But gcc may place the loop head elsewhere (the loop can be rotated, or the block reordered), and the padding runs once on entry. It therefore needs a listing check that the loop head follows it.
- (c) **`__attribute__((aligned(64)))` on the function** aligns the function's start, not the loop. It fixes the pad-48 case only if the loop's offset inside the function is fixed. That is the same text-pinning the placement proof counts, so it trades four placements for one.
Recommendation: if NA/O confirms the STEP predictions, the next check times (a) against (b) on the STEP rows, as a text change with its own listing proof. (c) is not pursued.
