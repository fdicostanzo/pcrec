# r70time: the reading rule for R-70's rotated landmark walk (FROZEN 2026-12-31T17:36 by the kit manager)

**FROZEN 2026-12-31T17:36 by the kit manager (review r444 fixes applied, lane r70fix fcf5702cd).** Written 2026-12-31 by lane r70, which built the form and the job. No time of any arm on any
pattern below has been read by anyone (the Mac wall run, R-5, printed wall seconds only). SEEN before it: loopstep's
results on the 14 J units (its J2 form is this text) and this lane's static jump counts (`r70_evidence/jumps*.mac.tsv`).
The models are `r67time_rule.md`, `r68time_rule.md` (lane/memfn-r68) and `loopstep_rule.md` (the noise, the loss bars
and Amendment 1's driver). A failed mark is a verdict. The kit freezes it: the freeze commit writes FROZEN on the first
line and pins this file's sha256 and `pop.tsv`'s in the job (`RULE_SHA`, `POP_SHA`); nothing changes after a time is read.
The job's FROZEN test is a whole token on the first line: it holds `FROZEN` and none of `NOT`, `DRAFT`, `UNFROZEN` as a
token (review r444 TIMING-10), so the freeze REWRITES the first line (e.g. `... (FROZEN 2026-12-31THH:MM, the kit)`).
Revised 2026-12-31 by lane r70fix for review r444's rulings (R-9..R-11): TIMING-1 and -3..-10, DOC TIMING-2.

## Under test
The kit's R-70 default text (`lane/memfn-r70`): the DELEG_LMHIT site's byte loop written `if (C) do lo++; while (C);`
(tuning.md §2.66), against the build before (the deny `--memfn=no-walk-rotated`, which is BASE 190e82816's text byte
for byte: the deny census). **gcc 15.2 -O2 on the Linux dev box (x86) decides.** clang 21 -O2 on the same box is
timed and REPORTED (each of its losses listed, R-4), never judged. The Mac is directional and not run by this rule.

## Population (frozen by hash)
`r70_evidence/time/pop.tsv` (`r70t.py units`), **556 rows**, one row a (pattern, arm), columns `id src set enc icase
fill words also pattern_esc`; sha256 `8d1a30129ffb6f0513f900e6b2b8bd1972e565a789a86fe669785bd8613cbc1b` (DRAFT; re-made
by lane r70fix for review r444 TIMING-1 with `timing1.sh`: the 314 rows before come back unchanged, three of the 14
gain an `also` name, 242 rows are added; was 314 rows, `0a017a45...c44`).

| src | rows | what |
|---|---:|---|
| `14` | 14 | loopstep's J units (`units14.tsv`; seen, the premise; their fill and words are loopstep's) |
| `fresh` | 64 | `gen_pop.py`, seed `70_2026_12_31`, flags drawn over default / -i / utf8 / groups off (`fresh.tsv`) |
| `fresh_i` | 64 | `gen_pop.py ... i`, its own seed, -i only, byte and utf8, groups on and off (`fresh_i.tsv`; R-4) |
| `corpus:<arm>` | 414 | EVERY corpus mover of the per-arm census over ALL EIGHT arms (`movers.tsv`, 428 (pattern, arm) rows over 7386 distinct corpus patterns; the 14 equal to one of the 14 by (set, enc, -i, pattern) are that row, named in `also`). movers.tsv by arm: byte 5, utf8 4, groups-off byte 8, groups-off utf8 5, -i byte 101, -i utf8 60, **groups-off -i byte 165, groups-off -i utf8 80** (review r444 TIMING-1: the last two arms were missing from the first census). pop rows by arm: 1, 2, 5, 4, 100, 60, 162, 80 |

A fresh row is kept only where the build emits the LMHIT rotated loop once and the deny equals it with the plain loop,
and its pattern is in no tracked file AT THE DRAW COMMIT (review r444 TIMING-2): `fresh.tsv` was drawn against
`9a30f1b95^` and `fresh_i.tsv` against `890c63c1e^` (the lane tips before the commits that added them; checked: 0 of
64 and 0 of 64 patterns in any tracked file there). Today every fresh pattern IS in tracked files (this lane's own
evidence, review r444's text), so `gen_pop.py` re-run at a later commit draws a DIFFERENT set: the draw is reproduced
only with REPO = a checkout at its draw commit. The fresh rows are therefore KEPT AS PINNED, never re-drawn. Every row is judged; the verdict counts by `src`. **No row leaves the list and no
cell is excluded after any time is read.** Cells: 556 rows x the texts each row has (`none` and `dense`/`shdense` are
missing where a pattern has no fill or no words: 126 rows have no words, none lacks a fill), 4,752 cells a leg.
The 242 rows TIMING-1 added passed, before the freeze, the same checks as the rest: answers equal in both arms under
gcc-16, clang and clang x86-64 with guard pages and every subject of 0 to 3 tokens, and the static jump count, NEW one
taken jump a byte under every compiler (`timing1.sh`, its summary `r70_evidence/fix/timing1.mac.txt`).

## Arms
- **ta (B)**: the job's pcrec with `--memfn=no-walk-rotated` (= BASE's text; the census proved it).
- **tn (N)**: the same pcrec, its default (the rotated loop).
- **tb (B2)**: B again, its own copy of every timed function (the null; loopstep's twin).
One pcrec binary for all arms, so nothing but the one line differs.

## Before the timing (in the job, per row; no time is read)
`r70t.py build`: N holds the rotated walk line exactly once, and N with it written back plain equals B byte for byte
(`census` in args.json); every arm's answers against libpcre2 on every text (the driver's `check`, every group; a BAD is a
STOP). Before the job (the lane, the Mac; main's compile-only command on Linux): the static count (`jumps.py`) gives N one
taken jump a byte; answers equal in all arms under every compiler with guard pages and every subject of 0 to 3 tokens
(`answers.sh`). A row that fails is a STOP and a finding to the kit and main; the list does not change.

## Texts
Natural (find-all, the first 128 KB): `prose log source records`, made by r67list's `texts3.py` at its pinned commit
`dec1063a3` (the same bytes on every box: its `texts3.sha256`). Made per row (loopstep's makers): `none` 4 KB of the row's
fill (one search); `dense` 4 KB of its words, fill between (find-all); `shfox` (loopstep's fox words), `shmix` (texts3's
`short`, 4 KB), `shdense` (`dense`): subjects of 8 to 40 bytes, find-all in each. Words: up to 8 distinct matches found by
libpcre2 in the natural texts, else in seeded random strings (`r70t.py fill_words`). A text a row cannot have is missing
and is not replaced. `shared.txt` names each text's sha256.

## Figure
Cycles a byte of text (the driver's median of 5 rounds a placement over the text's bytes). Core 6, one process at a time;
every program holds all three arms; 16 code placements (loopstep's padding); a figure is the median over the 16. A layout
during which thread 14 was over 10 % busy is run again, three times at most, then that layout is VOID (the leg STOPs).

**Each arm is called DIRECTLY.** The driver (loopstep's `drv2.c`, capnight's `drv.c` patched) gives every arm its own copy
of each timed loop and calls it with a direct call, never through one indirect call: capnight's `drv.c` favoured the first
arm by up to 3 cycles a call on short subjects (loopstep's first run, VOID for it). ta and tb are two identical arms in
every program, so the null below is the check that the driver does not favour one.

## Noise, a loss
A cell is (row, text, leg). Every figure the reader compares is a median ROUNDED TO 3 DECIMALS (the printed precision)
and compared in whole thousandths (review r444 TIMING-8): a difference exactly at 0.10 or exactly at 5 % is not "more
than" it. **Noise** of a cell: the largest difference between the medians of B and B2 over the four groups of placements
(group = placement x 4 div the placement count: placements 0-3, 4-7, 8-11, 12-15; by index, never by position).
**LOSS** (R-70's DONE WHEN, LITERALLY; review r444 TIMING-5, ruled by the kit and agreed by main, R-10): N minus B is
over that cell's own noise AND over 0.10 cycles a byte AND over 5 % of B. There is NO placement-group clause (loopstep's
"3 of 4 groups" is not added): the listing gives `groups k/4`, the groups whose medians meet the 0.10 and 5 % bars, and a
loss held in fewer than 3 names `suspected placement` as its cause to be read (D233); it is a LOSS all the same.
**GAIN**: the same the other way. **UNDECIDED**: over 0.10 and 5 % but within the noise.

## Marks
1. **gcc: no cell loses**: "no cell loses more than its program's own noise AND 0.10 cycles a byte AND 5 % on gcc", over
   all 556 rows and every judged text. One loss on gcc (on a text that is not VOID) is a FAIL.
2. **clang: the losses listed** (R-4): every clang cell that meets the LOSS bars is listed; clang decides nothing.
Every LOSS, `placement` and UNDECIDED cell, on each leg, is listed with B's, B2's and N's figures, the noise and the four
groups' medians; each leg prints its counts. A loss goes to the owner only with its cause read from the emitted machine
code (D233).

## Completeness (review r444 TIMING-4)
The reader reads completeness from the EXPECTED key set, never from the keys present: every row of `pop.tsv` x the texts
that row has BY ITS pop.tsv COLUMNS (`prose log source records shfox shmix` always; `none` where `fill` is not `-`;
`dense` and `shdense` where `words` is not `-`) x the arms ta, tb, tn x the 16 placements. A missing row, a missing key, a
row or key outside that set, a duplicate key, or a leg that ran another placement count is a STOP naming it.

## VOID, STOP and their order
- **VOID (a text on a leg):** the 95th percentile over its cells of |log(B2/B)| over log 1.03. VOID is not FAIL. A VOID
  leg (gcc or clang) is run ONCE more, unchanged; the first file is not pooled. VOID again goes to main.
- **STOP:** a census failure or a BAD answer (the leg's `build`, named as such even though the job stops before `time`); a
  VOID layout or a crashed program; the rule not FROZEN, its sha or the population's not the pinned one, or R70T_STUB set
  (the job refuses to start); an incomplete leg (above); a leg dir with no times; legs whose shared fields differ, which
  STOPs EVERY leg whatever the order they are named in; not exactly one gcc leg and one clang leg; the reader's selftest
  failing. A STOP line names its cause.
- **PRECEDENCE (review r444 TIMING-6, the kit's ruling): STOP > FAIL > VOID > HOLDS**, on each leg and on the closing
  line. FAIL is a LOSS on a text that is NOT VOID: such a FAIL stands although another text is VOID, and it is never
  re-run. A loss on a VOID text is listed (`on a VOID text`) and that text is VOID, not a FAIL.
- **BOTH LEGS (review r444 TIMING-7):** HOLDS needs both legs read and the clang losses listed. The closing line is
  `VERDICT r70 FINAL HOLDS | FAILS <n> | VOID <leg>:<texts>.. | STOP <why>`: STOP if any leg STOPs; else gcc's FAILS;
  else VOID if either leg has a VOID text (that leg is re-run once); else HOLDS. clang decides nothing else.

## What the outcomes do
FINAL HOLDS (mark 1, no VOID, both legs read): the rotated walk stays the default. gcc FAILS: the kit flips the default to the deny's text
(the row stays as a force or is removed, the kit's choice) and the losses go to main with their cause. Different matches
in any arm fail it, whatever the times.

## The job (built; `r70_evidence/time/`)
- **One queue job per leg, each a LITERAL file** (review r444 TIMING-3): `r70time-gcc.job` and `r70time-clang.job`, two
  real files that differ in their first header line and the `LEG=` line only. boxqueue runs a COPY (`$Q/.incoming/NAME.PID`
  for the add-time `--dry-run`, `$Q/running/NAME/job` for the run), so nothing comes from `$0` or the environment: the
  tree `T=/home/pcrec/projects/pcrec/worktrees/r70` (main creates it at the frozen sha, R-11), the out dir
  `O=/var/tmp/pcrec-pcrec/scratch/r70time` and the compiler are literals. Each runs on the Linux dev box, `boxqueue:
  not-before` the FREEZE time (R-6: the job's `NOT_BEFORE`, pinned in the freeze commit with the two shas; no window),
  quiet-gated (`--ready`), gcc first, each into `O/<leg>/`. A leg is `r70t.py build O CC 16` then `r70t.py time O CC 16`.
  `--smoke` (read by no queue) prints every path and tool the leg reads, without the freeze checks.
- **The copy proof** (TIMING-3; R-11 (b), under a minute, reads no clock and no figure, runs no program):
  `bash T/docs/dev/lanes/r70_evidence/time/copyrun.sh DIR` copies each job where boxqueue puts it and runs it from
  `$Q/.work`: `--smoke` finds everything, `--dry-run` refuses for the freeze only, a freeze SIMULATED in the copy prints
  the declarations, and on Linux the REAL `boxqueue add --no-start` into a scratch queue accepts each copy (boxqueue is
  Linux-only: on the Mac that stage prints SKIP); then the FROZEN token test. `copyrun: PASS` (Mac: `copyrun.mac.txt`).
- **Build of T on Linux** (R-11 (a)): `scripts/boxlock run -- make -C /home/pcrec/projects/pcrec/worktrees/r70 -j16`
  (plain `gcc`, GNU gcc 15.2), then the copy proof.
- **The reader**: `r70t_read.py LEGDIR LEGDIR` prints per leg the listing, `COUNT`, `VERDICT r70 <leg> HOLDS | FAILS <n> |
  VOID <texts> | STOP <why>`, then ONE closing line `VERDICT r70 FINAL ...` (above); exit 0 only on FINAL HOLDS.
- **Its selftest is built with the REAL writer** (the r429 JOB-1 lesson; review r444 TIMING-9): `r70t_read.py --selftest
  DIR` runs `r70t.py build` over TWO rows (`[0-9]*aa[bc]`, every text; a groups-off -i row with no words) for both
  compilers, then the real timed path (`stubtime`) per case with R70T_STUB's figures PER (arm, text, placement), and reads
  one case per rule and per precedence pair: HOLDS; a gcc loss; a clang loss (listed, HOLDS); VOID on each leg; a loss in
  2 of 4 groups (FAILS, `suspected placement`); exactly at both bars (HOLDS) and just over them (FAILS); within the noise
  (UNDECIDED); a deleted row, a row outside the population, a deleted cell line (STOP naming it); the BAD state a real leg
  reaches (no times; STOP names the answers) and a census failure; a leg with no times; shared fields differing in either
  argv order (every leg STOPs); one leg only; STOP>FAIL, STOP>VOID, a clang STOP over a gcc FAIL, FAIL>VOID on gcc and
  over a clang VOID; a loss on a VOID text (VOID). **24 of 24 on the Mac (gcc-16, clang), `selftest.mac.txt`.** Fields
  compared across legs: `shared.txt` only (rule sha, population sha, text shas, every row's three arm-text shas).
- **Leg minutes** (R-1, R-5): MEASURED on the Mac by `r70t.py wall` (the full timed path, wall seconds only; its figures
  file deleted unread): see "Leg minutes" below. Linux SCALED from loopstep's measured job (about 230 units, both
  compilers, the same driver and 16 placements, 10 minutes: 1.3 s a unit-leg), marked ESTIMATE until main's first leg.

## Leg minutes
MEASURED on the Mac (lane r70, 2026-12-31, `r70t.py wall`, the full timed path of all 314 rows x 16 placements, the box
held by the Mac suite lock and nothing else running; only wall seconds printed, the figures files deleted unread by their
literal paths): **gcc-16 leg 645 s, clang leg 641 s** (bad 0, void 0); the legs' builds (`r70t.py build`, J=6) 134 s and
129 s. Linux, ESTIMATE until main's first leg: loopstep's measured job ran 1.3 s a (unit, leg) against the Mac's 2.05 s
here, so about **7 minutes of timing and 3 of building a leg, about 10 minutes a leg, 20 for both** (the job declares
`est 1200`, `cap 3600` a leg). One VOID re-run of the gcc leg adds 10.
**For the 556 rows (TIMING-1), SCALED from that dry run by rows (not re-run; ESTIMATE):** Mac about 1140 s a leg timed
(645 x 556/314) and 235 s built; Linux about **12 minutes of timing (556 x 1.3 s) and 5 of building a leg, about 17
minutes a leg, 35 for both**; the declared `est 1200` and `cap 3600` a leg still hold. One VOID re-run adds 17.

## Open for the kit's freeze
1. ANSWERED by review r444 TIMING-2 (above): the fresh draws are KEPT AS PINNED (they are not reproducible at a later
   commit); `movers.py` is re-run only by a ruling (lane r70fix re-made pop.tsv for TIMING-1's two new arms).
2. Whether the VM hat seek (R-3: CANDIDATE, untimed) gets rows here; this draft says no.
3. The freeze time (the jobs' not-before, R-6).
