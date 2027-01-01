# r69pl: which timing verdicts the padding held still, and why z0071 and g0060 lose after another text

Lane r69pl (opus, reading only, nothing timed, no code). Rulings: `r69pl_rulings.md`, R-3 items (d) and (e), and R-4.
Evidence: `r69pl_evidence/` (the scripts, their outputs, and how to re-run them). All of this is DIRECTIONAL. The Mac has no
x86 gcc, so the x86 facts come from the lanes' committed Linux gcc 15.2 `.s` tarballs, assembled here by Apple clang's
assembler (`-target x86_64-linux-gnu`), and from the per-placement figures of the timed runs.

## Answers

**(d) The mechanism. There are two padding schemes, and gcc 15.2 on x86 defeats both, in different ways.**

- gcc 15.2 on x86 writes `.p2align 6` and `.p2align 5` with no skip limit before small hot loops (its tight-loop alignment).
  So an arm's ELF `.text` has `sh_addralign` 64, 32 or 16 (`r69pl_evidence/r*_?.txt`):

  | objects read | 64 | 32 | 16 |
  |---|---|---|---|
  | R-70 (66) | 58 | 8 | 0 |
  | R-67 (27) | 24 | 2 | 1 |
  | R-68 (17) | 17 | 0 | 0 |

  Clang 21 writes nothing above `.p2align 4` (66 of 66 R-70 clang objects).
- **Scheme A (mkso: R-67, R-68 (a), R-69, R-69z and r69why's hand timing).** The pad is a top-level `__asm__` in the
  arm's own C file, so it lands at the head of that file's `.text`. It moves only the code that comes before the FIRST
  unskipped `.p2align 5` or `6` in gcc's output order. Everything after that point is pinned.
  - Which function gcc writes first decides which arm is pinned. R-4 reads this through the section alignment, and in this
    scheme that alignment is needed but is not enough. R-67's O objects have `.text` aligned to 64 and still take four
    placements, because their first `.p2align 6` comes after `rx__search`. This was checked against the night's own Z=0
    objects: g0018 O, heads at 24 and 32; g0034 O, heads at 0 and 32.
  - **N is pinned because the walk's `__builtin_expect` hint changes gcc's FUNCTION ORDER.** With the hint, gcc writes
    `rx__match` before `rx__search`. `rx__match` holds a tight-loop `.p2align 6`, and that pins N's walk. The counts are in
    `order.txt`, gcc-16, where the order comes from gcc's middle end:
    - N: `rx__match` first in 23 of 24 texts (z0108 is the one exception);
    - N with the hint defined away (`Nnoexp`): `rx__search` first in 24 of 24;
    - O: `rx__search` first in 20 of 24. The other 4 (z0067, z0069, z0070, z0071) inline the walk into `rx_search`, which
      comes late, so O is pinned in those rows too. This matches R-3's "z0071 O: 32 in all four".
  - The x86 side agrees:
    - In all 9 of R-67's night N objects, `rx__search` is not the first function. It sits at 0x11d0 to 0x1270, where O's is
      at 0x1140, the start of the file's `.text`.
    - R-67's `O.exp` (O with the hint) takes one placement in 8 of 9 rows, and `N.noexp` takes four in 8 of 9.
- **Scheme B (R-66, R-70, R-71, and so R-72).** The pad is its own `.s` object, linked in front of the arm's whole `.o`.
  The linker starts the arm's `.text` at the next multiple of that section's `sh_addralign`, so it absorbs the pad's 16-byte
  steps completely at 64, and half of them at 32. Only the `64 * r` part survives, and it moves the 4 KB page offset, not the
  position in the 64-byte line.
  - Under gcc this pins BOTH arms. In R-70's sample, 29 of 33 rows take one placement and 4 take two, in both arms
    (`tally.txt`).
  - Clang arms move.
- **Read from the timed figures** (`spread.txt`: a row counts as flat when its four placement minima on `none` agree within
  2 %). In every scheme-A run, N is flat about twice as often as O:

  | run | N flat | O flat |
  |---|---|---|
  | R-69, job 111 | 173 of 190 | 114 of 190 |
  | R-69z, job 113 void1 | 119 of 133 | 76 of 133 |
  | R-69z, job 113 void2 | 120 of 133 | 79 of 133 |

  In R-67's cells on `none`, 16 % of N's rows spread more than 2 %, against 43 % of O's. z0108, the one N text gcc did not
  reorder, is also the one N row that moves in job 113: 2.61 / 2.75 / 2.61 / 2.75.

**(e) z0071 and g0060: the cause is not settled. This is what the texts allow, and the check that decides it.**

- **What carries over from one text to the next** (`u2time_drv.c` at 6ca3c31b9; `r69z_drv.c` changes only `short`): the
  process, the loaded `.so` and the function pointer. Nothing in the driver is reset between texts: the branch predictor and
  BTB, the op cache and the caches all carry over. Each text is a fresh `malloc(n+1)` and is freed after its text.
  - glibc's dynamic mmap threshold is a state that does carry over. The first text over 128 KB is mmapped, so it sits 16
    bytes past a page start. Freeing it raises the threshold, so a later buffer of the same size comes from the heap at
    another address.
  - The warm-up (one pass, then doubling passes) runs on the same text, so a text run alone never sees another text's
    branch behaviour.
- **The loops** (arm64 listings `r69zwhy_evidence/listings/`; main's x86 jumps listing at ce851baf1): O and N have the same
  count in both rows (z0071 `O j=1 i=9 b=cond`, N the same; g0060 the same). Each loop has two branches, the end test and the
  back edge, and one of them is taken per byte.
  - N differs in three ways: it walks a pointer bound (`p < s+n`, loads `[p]`/`[p-1]`) where O walks an index; its
    `rx__search` is a separate function reached from `rx_search`, where O inlines it for z0071; and, in g0060, the failed
    window test comes back into the loop by a second edge, where O re-enters through its walk step.
  - So the difference is not more branches or another branch direction in the byte loop.
- **The size of the loss is a clue.** 1.51 cycles a byte is 9 instructions on a 6-wide dispatch, so it is the dispatch
  limit. 2.01 is exactly one taken branch every two cycles: the rate at which Zen 4 follows a taken branch that is not
  predicted by its zero-bubble first-level BTB. (The job's 3.01 at the pinned, line-crossing placement adds one more fetch
  cycle.)
- **The leading hypothesis (H1):** after another text, N's back edge is predicted from the slower second-level BTB, not the
  zero-bubble one. Its BTB entry would have been shared, or split, by a branch that only the other text trains: N's pointer
  loop and its second entry sit in one fetch block where O's do not. This is a hypothesis, not a reading.
- **The alternative (H2):** the buffer's address (the glibc threshold above). I rank it lower: both arms read the same bytes
  one at a time and store nothing in the loop, and an address would be expected to move O too.

**THE LINUX CHECK (one command, no timing rule).** Run it on the box's quiet core, with main's equal-position objects from
`position_test2.py` and the job's driver and texts:

    D=/var/tmp/pcrec-pcrec/scratch/r69ztime/build-2e68a0b40 T=/var/tmp/pcrec-pcrec/scratch/main-land/shift P=$D/bundle/t/prose Z=$D/bundle/b/z0071/none
    for k in 0 16 32 48; do for a in O N; do for run in "- $Z $Z" "- $P $Z" "MALLOC_MMAP_THRESHOLD_=131072 $P $Z"; do set -- $run; e=$1; shift
      echo "== z0071 $a $k env=$e texts=$*"; env ${e#-} taskset -c 6 perf stat -x, -e cycles,bp_l1_btb_correct,bp_l2_btb_correct,bp_de_redirect $D/drv $T/z0071.$a.$k.so 3 300000 "$@" 2>&1 | cut -f1,7
    done; done; done

(Repeat it with g0060 from `$D` of r69time. If `perf` does not know an event name, `perf list | grep -i btb` gives this
box's names.) Read the last text's cycles column and the counters:

- **none-then-none is fast, prose-then-none is slow, and the `MALLOC_MMAP_THRESHOLD_` run is still slow.** Then it is not
  the buffer. If `bp_l2_btb_correct` in the slow N run is about one per byte of the timed `none` passes, while the fast runs
  and O show about zero, H1 holds: the predictor's second level, trained by the earlier text.
- **The `MALLOC_MMAP_THRESHOLD_` run brings N back to 1.51.** Then it is H2, the text's address: an instrument fact, mended
  in the driver (a fixed-address, page-aligned text buffer), not in N.
- **none-then-none is already slow.** Then it is neither the other text nor its branches: some process state left by the
  first text's own passes. Neither hypothesis holds, and the cause is still open.
- **Slow, with no BTB counter moving.** Then the state is in the op cache or fetch: read `op_cache_hit_miss` next.

## (d) The list: which verdicts used a pad, and what it held

"Pinned" means the pad did not move the arm's walk loop within its 64-byte line. Every row is DIRECTIONAL.

| verdict | job / script (commit) | rule | verdict as recorded | pad scheme | N (new) | O (old) | could it have moved the verdict? |
|---|---|---|---|---|---|---|---|
| R-62 loopmend (`byte-table`, tuning §2.65) | loopmend `290/291-loopmend-timing.job` (origin/lane/memfn-r66) | loopmend rule | lands (§2.65) | NONE found (no `.skip`/`.p2align` in its evidence) | one unvaried placement | one unvaried placement | not by this pad; each arm was read at one place anyway |
| R-66 (`pf-own-byte`) | `r66time_evidence/build.py` (gcc -O2) | `r66time_rule.md` | `verdict_20261228.txt` (origin/lane/memfn-r67): ordinary 42 SLOWER, 22 SAME, 8 FASTER of 72, 67 HELD | B (pad `.s` per arm) | pinned wherever the `.o` holds a tight `.p2align 6` (about 29 in 33 by R-70's sample; R-66's own objects NOT read) | same | yes: each arm at one place; direction per row unknown |
| R-67 (gcc one-loop walk) | `tests/memfn/timing/r67time_job.sh` mkso; N 40810e1a3, O a8c7020f0 | `r67time_rule.md` (c36d60faf) | c=FAILS (natural 0.875; 7.9 % of cells over 1.10) | A (mkso) | PINNED (the hint's function order: all 9 night N objects have `rx__search` after `rx__match`; `none` spread >2 % in 16 % of rows) | MOVES (9 of 9 Linux O `.s`: 4 placements; 43 % of rows spread) | yes: N at one place per row, good or bad, against O's four. The loser list (g0075 1.53, O's range 6908..8899) mixes a placement effect with the form effect |
| R-68 (a) (hop window) | `tests/memfn/timing/r68a_job.sh` mkso (origin/lane/memfn-r68a), gcc and clang -O2 | R-68 (a)'s frozen rule | FAIL B C D, both compilers | A (mkso) | W (new) moves (4 placements) or halves (2) in the 8 Linux `.s` read (r68why) | H moves (4) | unlikely: the cause read (r68why) is wrong branch guesses on `freq`, not place. Clang moves both arms |
| R-69 (walk-loop one loop, §2.67) | job 111, `r69job_evidence/r69run.sh` mkso ("R-67's job's, unchanged") | `r69time_rule.md` | FAILS (recorded; R-3: stays recorded, nothing lands from it) | A (mkso) | PINNED (173 of 190 rows flat on `none`; R-3: loop at 48/44, crossing the line) | moves in 76 of 190 (114 flat) | YES (R-3 already says so) |
| R-69z (second population) | job 113, `r69zero_evidence/r69zrun.sh` mkso | `r69ztime_rule.md` | VOID, VOID (two runs) | A (mkso) | PINNED (119 and 120 of 133 flat; z0108, not reordered, moves) | moves in 57 and 54 | YES (R-3) |
| r69why hand timing (the cause sentences of tuning §2.67¶2) | `r69why_evidence/timing_cmd.sh` mkso | none (a diagnosis) | "the bound back on the stop path removed all of it on the 13 cells" | A | N and N.bnd keep the hint, so both pinned (summary.txt: N's four minima agree, e.g. g0018.N none 1.008 ×4); N.noexp moves | moves (g0018.O records 1.689/1.394/1.690/1.689) | N against N.bnd: probably a fair pair (same order, same first `.p2align 6`), NOT checked; any N against O line: yes |
| R-70 (the rotated walk, unhinted) | `r70_evidence/time/r70t.py` (gcc 15.2 + clang 21.1.8) | `r70time_rule.md` | FINAL FAILS: 32 gcc cells | B | gcc: PINNED in 29 of 33 sampled rows, halved in 4 (`r70_B.txt`, section align 64/32); clang: moves | gcc: the same, pinned; clang: moves | gcc: both arms at one place each, so the 32 cells could have moved. The cause (the loop behind `ret`, a jump count) is structural and checked by one change, so unlikely. Clang: no |
| R-71 (exp1, the hinted rotated walk, tuning §2.66) | `r71_evidence/time/r71t.py` (jobs 110 gcc, 111 clang) | `r71time_rule.md` | gcc gains 4,607 of 5,902 cells and loses 27 (owner accepts, D258); clang 326 gains against 274 losses (clang keeps `while`) | B | gcc: pinned (same scheme and texts as R-70 plus one line; exp1's own objects NOT read here); clang: moves | gcc: pinned; clang: moves | gcc: yes in principle (one place per arm). 4,607 against 27 is too wide to flip, but single cells (the 27) can be place effects. Clang: no |
| R-72 (the `#if` as a file-scope macro, abi 124) | no timing of its own: object code equal to R-71's timed arm, 684 of 684 (`r72_evidence/objcheck72.py`) | none | rides R-71 | via R-71 | as R-71 | as R-71 | only through R-71 |

Not found by grep (`\.skip`, `p2align`), so no pad: u2time, u3time (`tests/memfn/timing/u3time_job.sh`) and loopmend.
Older studies that do pad in scheme B (capwhy, caretwhy, pairwhy, loopwhy, loopstep, covchoice, capnight, losswhy, jitsteps,
onewriter) are outside R-66..R-72 and were not read.

## Method, and what was not done

- `place.py A|B SFILE`:
  - it turns a Linux gcc `.s` into an object with clang's assembler (it rewrites `.base64` data as `.byte` and drops `-g`'s
    `.loc` lines and debug sections);
  - it reads the ELF `.text` `sh_addralign` (R-4);
  - for each Z in 0, 16, 32 and 48, it prints every loop head of the search function modulo 64, under scheme A (the
    prelude in the file) or scheme B (the linker's alignment).
- `tally.py` counts the distinct placements. `spread.py` and `spread69.py` read the timed runs' per-placement minima. In
  ptime's rounds, round k is at placement k//4 % 4. `order.sh` prints gcc-16's function order for O, N and Nnoexp.
- The clang assembler and GNU as agree at Z=0 on the two O rows checked against the night's objects. Other instruction
  sizes can differ by a byte, which is why this is directional.
- NOT READ: R-66's own objects; R-71's exp1 objects; today's R-69 N objects on x86 (main's R-3 reading stands for them).
  The x86 loops of z0071 and g0060 in N, and whether O and N put their two branches in one fetch block, were read on arm64
  only. Main can `objdump` them on Linux.

## STATE AT HANDOFF

- STATE: delivered. Rulings file `r69pl_rulings.md`, re-read before each commit; the last entry applied is R-4 (section
  alignment read per object; the scheme-A nuance above is this lane's finding against R-4's wording).
- Branch `lane/memfn-r69pl`, pushed. Changed: this report, `r69pl_evidence/`, the rulings file (added with `-f`) and the
  history-index line. No job file, nothing under `src/` or `memfn/src/`, and no other evidence directory changed. Nothing
  was timed. The Mac suite lock was not taken.
- Scratch: `/var/tmp/pcrec-claude/scratch/r69pl/`, holding the extracted tarballs and the arm64 `.s`, all regenerable. It is
  for `scripts/scratchprune`.

OWED: none from this lane. Main holds one open item: (e)'s Linux check above. Its outcome decides H1 or H2 for z0071 and
g0060.
