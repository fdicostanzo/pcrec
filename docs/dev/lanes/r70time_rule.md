# r70time: the reading rule for R-70's rotated landmark walk (DRAFT; the kit freezes it, R-0)

**DRAFT, NOT FROZEN.** Written 2026-12-31 by lane r70, which built the form. No time of any arm on any pattern below
has been read by anyone. SEEN before it: loopstep's results on the 14 J units (its J2 form is this text) and this lane's
static jump counts (`r70_evidence/jumps14.mac.tsv`, `jumps_fresh.mac.tsv`). The models are `r67time_rule.md`,
`r68time_rule.md` (lane/memfn-r68) and `loopstep_rule.md` (the noise, the loss bars and Amendment 1's driver). A failed
mark is a verdict. When the kit freezes it, the freeze commit writes FROZEN on the first line, pins this file's sha in
the job, and records the population sha below; nothing else changes after a time is read.

## Under test
The kit's R-70 default text (`lane/memfn-r70`): the DELEG_LMHIT site's byte loop written `if (C) do lo++; while (C);`
(tuning.md §2.66), against the build before (the deny `--memfn=no-walk-rotated`, which is BASE 190e82816's text byte
for byte: the deny sweep). **gcc 15.2 -O2 on the Linux dev box (x86) decides.** clang 21 -O2 on the same box is
timed and REPORTED (its losses listed), never judged. The Mac (gcc-16 arm64) is directional, not run by this rule.

## Population (frozen by hash)
- **The 14**: `r70_evidence/units14.tsv`, loopstep's J units (seen; they show the premise, they do not prove it alone).
- **Fresh**: `r70_evidence/fresh.tsv`, 64 rows made by `r70_evidence/gen_pop.py` (seed `70_2026_12_31`, a fixed grammar;
  kept only where the build emits the LMHIT rotated loop once and the deny equals it with the plain loop, and the
  pattern is in no tracked file). sha256 `cbb8f693cada3150da12bd1e80f43a969f52a072153902263cb76f609df72aa6` (DRAFT;
  re-pinned at the freeze if the kit re-generates it against the frozen build).
- Both sets are judged, each by itself and together (marks below). **No row leaves the list and no cell is excluded after
  any time is read.** A row whose text the census (below) finds different from this page's claim stays, is judged, and is
  named.

## Arms
- **B**: the lane tip built once, compiled with `--memfn=no-walk-rotated` (= BASE's text; the census checks it).
- **N**: the same build, its default (the rotated loop).
- **B2**: B again, a second copy of every timed function (the null; loopstep's `tb` twin).
One pcrec binary for all arms, so nothing but the one line differs.

## Before the timing (no time is read)
For every row: B's text equals BASE 190e82816's text byte for byte; N's text differs from B's in exactly the one walk line
(rotated for plain); the static count (`r70_evidence/jumps.py`) on the box's gcc 15.2 -O2 gives N one taken jump a byte on
the walk line; answers are equal in all arms and both compilers (`r70_evidence/answers.sh`: guard page, every subject of 0
to 3 tokens, 300 seeded longer ones). A row that fails any of these is a finding to the kit and main BEFORE the run; the
run does not start, and the list does not change.

## Texts
Loopstep's judged texts, unchanged, for comparability with its J rows: the first 128 KB of `prose`, `log`, `source`,
`records` (find-all); `none` 4 KB of one byte without a match (one search); `dense` 4 KB of the pattern's own matches
(find-all); `shfox`, `shmix`, `shdense` (subjects of 8 to 40 bytes, find-all in each). Made by loopstep's own text maker
at its pinned commit; the job prints each text's sha256 and its cell count. A text a pattern cannot have is missing and is
not replaced.

## Figure
User cycles a byte of text. Core 6, one process at a time; each program holds all three arms; 16 code placements; a figure
is the median over the 16. A layout during which thread 14 was over 10 % busy is run again, three times at most, then that
cell is VOID.

**Each arm is called DIRECTLY.** The driver gives every arm its own copy of each timed loop and calls it with a direct
call (loopstep Amendment 1, `run.py relink .. y`), never through one indirect call: capnight's `drv.c` favoured the first
arm by up to 3 cycles a call on short subjects (loopstep's first run, VOID for it). The job's selftest builds one program
with two identical arms and requires their figures within the null below on `shfox`.

## Noise, a loss
A cell is (row, text, compiler). **Noise** of a cell: the largest difference between the medians of B and B2 over the four
groups of placements (placement j div 4).
**LOSS** (R-70's DONE WHEN, word for word): N minus B is over that cell's own noise AND over 0.10 cycles a byte AND over
5 % of B. A loss must hold in at least 3 of the 4 placement groups to be the form's; else it is listed as `placement`.
**GAIN**: the same the other way. **UNDECIDED**: over 0.10 and 5 % but within the noise.

## Marks (gcc 15.2 -O2 decides)
1. **No cell of gcc loses**: "no cell loses more than its program's own noise AND 0.10 cycles a byte AND 5 % on gcc".
   Read over all rows (the 14 and fresh) and all judged texts. One loss on gcc is a FAIL.
2. **The clang losses listed**: every clang cell that meets the LOSS bars is listed with its size; clang decides nothing.
Every loss and every UNDECIDED cell is listed with B's, N's and B2's figures and the four groups' medians. No mean stands
without the count and the worst beside it. A loss goes to the owner only with its cause read from the emitted machine code
(D233).

## VOID and STOP
- **VOID (a text on gcc):** the 95th percentile over its cells of |log(B2/B)| over 3 %. That text's cells are not read;
  the WHOLE gcc leg is run ONCE more, unchanged; the first file is not pooled. VOID again goes to main. VOID is not FAIL.
  A FAIL is never re-run.
- **STOP (the run never reads a time):** a census failure (above); any answer that differs between arms; the rule not
  FROZEN or its sha not the one pinned; the box not quiet at the start (the quiet gate); the reader's selftests failing.
  A STOP line names its cause: `VERDICT r70 STOP <why>`.

## What the outcomes do
gcc HOLDS (mark 1, no VOID left): the rotated walk stays the default. gcc FAILS: the kit flips the default to the deny's
text (the row stays as a force or is removed, the kit's choice) and the losses go to main with their cause. Different
matches in any arm fail it, whatever the times.

## The job (its shape only; not built by this lane)
- **One queue job per leg**: `3xx-kit-r70time-gcc` and `3xx-kit-r70time-clang` on the Linux dev box, each with a fixed
  `--not-before 2026-12-31T19:00` (R-1's slot: 19:00, ending before 20:00; if the slot is missed, both re-queued with
  `--not-before 2027-01-01T01:00`), quiet-gated, one leg per job, gcc first, each into its own dir.
- **A reader** (`r70time_ana.py LEGDIR..`) reads both leg dirs and prints, per leg, the listing and `VERDICT r70 <leg>
  HOLDS | FAILS <n> | VOID <text> | STOP <why>`, then ONE closing line `VERDICT r70 gcc HOLDS|FAILS|VOID|STOP`.
- **Its selftests are built with the REAL writer** (the r429 JOB-1 lesson: a reader whose selftests wrote `same` into every
  manifest could never return LAND on real leg dirs): the selftest runs the job's own writer over two tiny fake legs (one
  row, two texts, a stub timer) into SEPARATE per-leg dirs, with per-leg manifest lines, and expects HOLDS; then plants one
  gcc loss, one VOID null and one answer difference, and expects FAILS, VOID and STOP. Fields compared across legs are the
  shared ones only (rule sha, population sha, text shas, the three arms' text shas), never a per-leg line.
- Leg minutes (R-1; an ESTIMATE, not a promise): loopstep's first job (`loopstep-timing`, 07:51 to 08:01, about 230
  units, both compilers, the same driver, texts and 16 placements) took 10 minutes, so a leg of 78 rows is about 5
  minutes and both legs, with the census and answers before them, fit 19:00 to 20:00 with room for the one VOID re-run.
  The job's `--dry-run` prints its own figure; if it says over 25 minutes a leg, the clang leg moves after 01:00.
## Open for the kit's freeze
1. Whether the fresh 64 are re-generated against the frozen build (same seed) or kept as pinned here.
2. Whether the VM hat seek (R-3: CANDIDATE, untimed) gets a stratum here; this draft says no.
3. The not-before slot, by main's queue.
