# r70time: the reading rule for R-70's rotated landmark walk (DRAFT; the kit freezes it, R-0)

**DRAFT, NOT FROZEN.** Written 2026-12-31 by lane r70, which built the form and the job. No time of any arm on any
pattern below has been read by anyone (the Mac wall run, R-5, printed wall seconds only). SEEN before it: loopstep's
results on the 14 J units (its J2 form is this text) and this lane's static jump counts (`r70_evidence/jumps*.mac.tsv`).
The models are `r67time_rule.md`, `r68time_rule.md` (lane/memfn-r68) and `loopstep_rule.md` (the noise, the loss bars
and Amendment 1's driver). A failed mark is a verdict. The kit freezes it: the freeze commit writes FROZEN on the first
line and pins this file's sha256 and `pop.tsv`'s in the job (`RULE_SHA`, `POP_SHA`); nothing changes after a time is read.

## Under test
The kit's R-70 default text (`lane/memfn-r70`): the DELEG_LMHIT site's byte loop written `if (C) do lo++; while (C);`
(tuning.md §2.66), against the build before (the deny `--memfn=no-walk-rotated`, which is BASE 190e82816's text byte
for byte: the deny census). **gcc 15.2 -O2 on the Linux dev box (x86) decides.** clang 21 -O2 on the same box is
timed and REPORTED (each of its losses listed, R-4), never judged. The Mac is directional and not run by this rule.

## Population (frozen by hash)
`r70_evidence/time/pop.tsv` (`r70t.py units`), **314 rows**, one row a (pattern, arm), columns `id src set enc icase
fill words also pattern_esc`; sha256 `0a017a457ec683a1291359f3e19a7dca1e3b16f7834283d099fcd8dc93585c44` (DRAFT).

| src | rows | what |
|---|---:|---|
| `14` | 14 | loopstep's J units (`units14.tsv`; seen, the premise; their fill and words are loopstep's) |
| `fresh` | 64 | `gen_pop.py`, seed `70_2026_12_31`, flags drawn over default / -i / utf8 / groups off (`fresh.tsv`) |
| `fresh_i` | 64 | `gen_pop.py ... i`, its own seed, -i only, byte and utf8, groups on and off (`fresh_i.tsv`; R-4) |
| `corpus:<arm>` | 172 | EVERY corpus mover of the per-arm census (`movers.tsv`, 183 (pattern, arm) rows; the 11 equal to one of the 14 by (set, enc, -i, pattern) are that row, named in `also`): byte 5, utf8 4, groups-off byte 8, groups-off utf8 5, **-i byte 101, -i utf8 60** |

A fresh row is kept only where the build emits the LMHIT rotated loop once and the deny equals it with the plain loop,
and its pattern is in no tracked file. Every row is judged; the verdict counts by `src`. **No row leaves the list and no
cell is excluded after any time is read.** Cells: 314 rows x the texts each row has (`none` and `dense`/`shdense` are
missing where a pattern has no fill or no words: 51 rows have no words), about 2,600 cells a leg.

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
A cell is (row, text, leg). **Noise** of a cell: the largest difference between the medians of B and B2 over the four
groups of placements (placement j div 4).
**LOSS** (R-70's DONE WHEN, word for word): N minus B is over that cell's own noise AND over 0.10 cycles a byte AND over
5 % of B. A loss must hold (0.10 and 5 %) in at least 3 of the 4 placement groups to be the form's; else it is listed as
`placement`. **GAIN**: the same the other way. **UNDECIDED**: over 0.10 and 5 % but within the noise.

## Marks
1. **gcc: no cell loses**: "no cell loses more than its program's own noise AND 0.10 cycles a byte AND 5 % on gcc", over
   all 314 rows and every judged text. One loss on gcc is a FAIL.
2. **clang: the losses listed** (R-4): every clang cell that meets the LOSS bars is listed; clang decides nothing.
Every LOSS, `placement` and UNDECIDED cell, on each leg, is listed with B's, B2's and N's figures, the noise and the four
groups' medians; each leg prints its counts. A loss goes to the owner only with its cause read from the emitted machine
code (D233).

## VOID and STOP
- **VOID (a text on a leg):** the 95th percentile over its cells of |log(B2/B)| over log 1.03. On the gcc leg that VOIDs
  the verdict: the WHOLE gcc leg is run ONCE more, unchanged; the first file is not pooled. VOID again goes to main. VOID
  is not FAIL. A FAIL is never re-run.
- **STOP:** a census failure or a BAD answer (the leg's `build`); a VOID layout or a crashed program; the rule not FROZEN,
  its sha or the population's not the pinned one, or R70T_STUB set (the job refuses to start); legs whose shared fields
  differ; a leg dir with no times; the reader's selftest failing. A STOP line names its cause.

## What the outcomes do
gcc HOLDS (mark 1, no VOID): the rotated walk stays the default. gcc FAILS: the kit flips the default to the deny's text
(the row stays as a force or is removed, the kit's choice) and the losses go to main with their cause. Different matches
in any arm fail it, whatever the times.

## The job (built; `r70_evidence/time/`)
- **One queue job per leg**: `r70time-gcc.job` and `r70time-clang.job` (one file; the leg is its name), each on the
  Linux dev box from the lane tree at the frozen commit, `boxqueue: not-before` the FREEZE time (R-6: the job's
  `NOT_BEFORE`, pinned in the freeze commit with the two shas; no window), quiet-gated (`--ready`), gcc first, each
  into its own dir `$PCREC_TMPDIR/scratch/r70time/<leg>/`. A leg is `r70t.py build OUT CC 16` then `r70t.py time OUT CC 16`.
- **The reader**: `r70t_read.py LEGDIR..` prints per leg the listing, `COUNT`, `VERDICT r70 <leg> HOLDS | FAILS <n> | VOID
  <texts> | STOP <why>`, then ONE closing line `VERDICT r70 gcc HOLDS|FAILS|VOID|STOP`.
- **Its selftest is built with the REAL writer** (the r429 JOB-1 lesson): `r70t_read.py --selftest DIR` runs `r70t.py
  build` and the real timed path (`stubtime`, the driver's figures replaced by R70T_STUB's) over one row into TWO per-leg
  dirs with their own per-leg lines (`leg.txt`), and reads them: HOLDS; a gcc loss FAILS; a clang loss HOLDS with the clang
  loss listed; a null of 10 % VOID; a planted BAD answer STOP; a leg with no times and legs whose shared fields differ STOP
  that leg. 7 of 7 on the Mac (gcc-16, clang). Fields compared across legs: `shared.txt` only (rule sha, population sha,
  text shas, every row's three arm-text shas), never a per-leg line.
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

## Open for the kit's freeze
1. Whether `pop.tsv` is re-made against the frozen build (`gen_pop.py` and `movers.py` are deterministic) or kept as pinned.
2. Whether the VM hat seek (R-3: CANDIDATE, untimed) gets rows here; this draft says no.
3. The freeze time (the jobs' not-before, R-6).
