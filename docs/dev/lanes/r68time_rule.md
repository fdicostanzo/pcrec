# r68time: the rule for R-68's two limits, written before any data

STATUS: DRAFT (lane r68design, 2026-12-30). Freezes when main settles the open choices at the end; the freeze commit is
pinned in the job (`tests/memfn/timing/r68_job.sh`, built in U1 of `docs/design/memfn/hop_limits.md`), whose `--dry-run`
refuses a rule that is not FROZEN. `r68_ana.py` carries the rule out; if the two differ, this file holds. Where it and
hop_limits.md (its sections 2.4 and 3) differ, this file holds after the freeze.

**Seen before it was written.** Counts only, no time of any pattern below: the Mac census of every D-hors site of the corpus
(`r68design_evidence/hors_sites.tsv`), the Mac hot-loop counts of nine classes and of the 30 corpus hop sites (`kern.txt`,
`hop.txt`), and earlier nights' figures on other patterns (losswhy cause 7, capnight's cure, loopmend's x86 verdict). No
pattern of the population was compiled to object code, run or timed. The population was made by a script and frozen with
this file.

## The two questions

- **(a) the hop.** Does a D-hors window search whose expected shift E[sh] is below a value v run faster when D-hors
  declines (the row below renders it)? v is chosen from {1.5, 2, 3, 4, 6} by the verdict below; PROVISIONAL 2.
- **(b) the floor.** From how many written compares (kit_set_cmps) does the window search's byte walk run faster by a
  256-byte table than by its compares, on the loop each compiler runs (gcc: R-67's one loop; clang: today's)?
  Chosen from {3, 4, 5, 6} per compiler; PROVISIONAL gcc 4, clang 6.

## Population (`r68design_evidence/r68_pop.tsv`, sha256 e7b41987f2ffe7aed46a6f4689cd6c5c669adb686caa10aab88f45b518692b5f)

Written by `r68design_evidence/gen_pop.py` at 129b49c1d, all `--no-captures`, first N of each band by sha256 of the pattern.
- **(a):** 84 generated windows, 12 in each E[sh] band (default byte-rate): E0 [1, 1.5), E1 [1.5, 2), E2 [2, 3), E3 [3, 4),
  E4 [4, 6), E5 [6, 10), E6 10 and over; each takes D-hors at 129b49c1d (its text holds `<H>sh[256]`). Shapes: `C{k}`,
  `\bC{k}\b`, `C{k}(?=[;:])`, `(?<![0-9])C{k}`, `C{k}x?`, `[A-Z]C{k-1}`, and two-class pairs; 30 dense classes; k 2 to 40.
- **(b):** 140 generated one-stop windows whose walk is B-walk at 129b49c1d (B-walk-table at 6): 30 each at 3, 4, 5 and 6
  written compares, 20 controls at 2. Classes drawn from printable ASCII (seed 68); shapes `C`, `C[0-9]{2}`, `C[A-Z][a-z]`,
  `C(?=[0-9])`, `C\b`, `\bC`, `(?<![a-z])C`, `Cx[0-9]`.
- **Excluded, by pattern and by search text:** every pattern of findwhy (`pop.tsv`, `man.tsv`), loopmend (`man.tsv`,
  `pop_all.tsv`, `sel.tsv`), loopwhy (`fresh.tsv`, `fresh2.tsv`), capnight (`manifest.tsv`, `set.tsv`), u2time, the
  wrapper's timing (`u2time_pop.tsv` on lane/u2time-x86; r67design's prototype population is the same list), and this
  lane's own design evidence (`kern.py`'s nine classes, the corpus windows of `hors_sites.tsv`): 3,258 patterns. A
  candidate whose search text (the kit's file-scope tables and macro lines and the scan statement, prefix `rx`) equals an
  excluded pattern's was dropped too (2,060 such texts). The bench is not on the Mac: **the job's dry run drops every row
  equal to a bench pattern of the box, and every row of R-67's own frozen list, and prints them; it never adds a row.**
- **The judged rows are read from the census, not assumed** (r424 MEASURE-5): before any timing the job compiles each row
  at the job's commit and keeps a row in its band only if (a) H's text holds `<H>sh[256]` and W's does not, or (b) C's walk
  has the band's compares and T's walk reads `<H>st`; and the two arms' machine code differs in the cell. The census file
  lists every dropped row with its reason. **Floor:** at least 10 of 12 rows in every (a) band, 25 of 30 in every (b)
  band and 16 of 20 controls, per cell; under it the cell is INCOMPLETE (VOID).

## Programs (each one shared object, `CC -O<l> -w -shared -fPIC`, loopmend's driver)

- (a) **H** the hop: the U1 build with `--memfn=no-skip-floor` (D-hors as at 129b49c1d). **W** the decline: `--memfn=no-window-skip`
  (the row below D-hors), checked by U1's shape check to equal the new row's own declined text. **H2** H built again (the null).
- (b) **C** compares: the U1 build with `--memfn=no-byte-table-low` (floor 6 everywhere, R-67's loop on gcc). **T** the table:
  at 4 and up the U1 build's own text for gcc; at 3 for gcc, and at 3 to 5 for clang, T is made from C by the job's maker,
  which is first checked equal to the kit's own table text on EVERY row where the kit writes the table (a maker that
  differs on one row: the run is VOID). **C2** C built again (the null).
- Four code placements a program (16-byte steps, loopwhy's), so a loss that follows placement is seen as one.

## Texts and the figure

loopmend's text kinds, made by u2time's bundle code (`u2time_bundle.py`): natural (prose, log, source, records; 256 KB each,
NEW stretches: none used by loopmend, loopwhy, u2time or capnight, chosen by offset from the same sources and listed by
sha256 in the bundle), and made: `none`, `late`, `dense`, `near` (failing windows packed: for (a), k-1 window bytes then
a breaker), `freq`, `short` (256 subjects of 8 to 40 bytes, a call each), `cold` ((b) only: the table thrown out of every
cache before each call). A text a pattern cannot have is missing and counted.

**The figure:** cycles a byte (a call for `short`, `cold`), x86 perf counters; for each placement the median over 35
rounds (each a new process and the median of 5 samples of at least 1 ms, the first program rotating), then the mean of the
four placements. **A cell** is one pattern, text, cell (box, compiler, -O level): W over H for (a), T over C for (b).
**The null,** per cell and text: the 95th percentile over the rows of |log(H2 / H)| (resp. C2 / C), as a ratio; `short`
and `cold` the 95th percentile of the absolute difference (the band). **Every reported figure carries its text's null
beside it** (`0.62 (null 0.9 %)`).

## VOID and INCOMPLETE

- **VOID:** a cell's null over 5 % on any ratio text; the T maker differing from the kit (above). Its marks are not read and
  not loosened; a VOID cell is run once more; VOID again goes to main. A mark that fails in a cell whose null holds is a
  measured loss, which another cell's noise cannot clear.
- **INCOMPLETE (whole run VOID, no verdict):** a band under its floor; any (row, text, arm, placement) of a judged cell
  without its 35 rounds, read against the census's row list and the bundle's `texts.tsv`, never against what the result
  holds; two programs of a pattern that disagree on any answer (match count and hash of every pass, across every arm,
  compiler and level); a shared counter; a broken result line.

## The marks (loopmend's, word for word, applied per band and cell; "R" is W for (a), T for (b))

| | mark |
|---|---|
| A | gain where promised: mean `none` at most 0.85 AND mean `natural` at most 0.95 |
| B | no kind of text loses: the mean of each text at most 1.03 (under 4 rows: printed, not judged) |
| C | worst natural cell: at most 2 % of the band's natural cells over 1.10 (one always allowed), none over 1.20 |
| D | worst made cell: at most 5 % of the cells of dense, near, freq, short over 1.25 (one always allowed), none over 1.50 |
| E | (b) only, cold table: T minus C, median at most 100 ns a call, worst at most 250 |
| F | size: printed per band (median and worst bytes added), not judged (loopmend's amendment 1) |

A band PASSES when every mark holds. Every cell over 1.10 of its arm is listed with its cause read from the machine code
and checked by one change (D233), and whether the same loss exists on another route today; every cell over 1 + its null
goes to main in `slower.tsv`, for the owner, whatever the verdict.

## Verdict (one line per limit and compiler; gcc 15.2 -O2 and clang 21 -O2 on the x86 box decide, -O3 read beside)

- **(a), per compiler:** v = the lower edge of the first band, from E0 up, that does not PASS, capped at 6 (hex8's band keeps
  the jump). If E0 does not pass: **DROP** (no decline). If every band below 6 passes AND E5 or E6 passes too: **LAND AT 6,
  and a word to main**: the decline wins where the owner said the jump stays. A pass above a failed band does not lift v.
  `VERDICT a <compiler> LAND AT v | DROP <why> | VOID <why>`.
- **(b), per compiler, loopmend's shape:** bands 4, 5 and 6 all pass: **LAND AT 4**; if 3 also passes on each half of its
  rows by sha256 (two halves, each judged alone): **LAND AT 3**. Else the least n in 5, 6 such that every band from n up
  passes: **LAND AT n**. Else **DROP** (the row is not built for that compiler). At 6 for clang this is today's floor (no
  move). `VERDICT b <compiler> LAND AT n | DROP | VOID <why>`.
- **The Mac** (gcc-16, Apple clang; the same programs and marks): REPORTED beside, a veto only, loopmend's: mean `none` over
  1.00, or any text's mean over 1.05, or more than 5 % of natural cells over 1.15, or a wrong answer; a veto stops that
  limit's landing for that compiler and goes to main with its cause; it never picks another value.
- If the two compilers' lines differ, the job's last line says so and the split is main's (`r68-floor-split`, `r68-hop-split`).

**Not said by this run.** Patterns with groups; SIMD levels; other CPUs (Zen 1); the compare chains outside the byte loop
([TABLE-FLOOR]'s remainder); texts passed over many times are kinder to the predictor than life.

## The job (U1 builds it; its shape only)

`tests/memfn/timing/r68_job.sh` (`--dry-run`: rule FROZEN, sha pinned, population sha256, the drops), `r68_census.py` (the
judged rows per cell, the T maker's control, the floors), `r68_ana.py` (this rule, one `result.tsv`, `slower.tsv`, the
verdict lines), loopmend's driver. Key `3xx-kit-r68time` queued by main, x86 after 01:00 in a window main clears; the
Mac's run takes the Mac suite lock. About 224 rows x 3 arms x 4 placements x 11 texts x 35 rounds a cell: the wall is
the job's first estimate, printed by `--dry-run`.

## Open choices (each with the lane's recommendation)

1. **(a)'s candidate set** {1.5, 2, 3, 4, 6} and the cap at 6. *Recommend* as written: the corpus gap (1.31 to 2.61) holds
   the provisional 2; 6 is hex8's floor.
2. **Does -O3 decide?** *Recommend* no: read beside, as loopwhy did; R-67's own cells were -O2.
3. **One verdict for both arms of (a) and (b) on one night, or two nights.** *Recommend* one job and one night, two verdict
   families: the arms do not share a program.
4. **The (b) T maker below the provisional floor** (by text), not a test-only kit option. *Recommend* the maker: no new
   option (R-67 NOT ASKED a flag), and its control is exact (kit text equal on every row the kit writes).
5. **Bench rows.** *Recommend* drop, never add (the population stays the frozen one minus overlaps).
6. **The null's limit 5 %** (loopmend, u2time) rather than loopwhy's 3 %. *Recommend* 5 %: 35 rounds held loopmend's null
   under 1.6 % on this box.
7. **The judged half for (b)'s LAND AT 3.** *Recommend* loopmend's halves by sha256 of the pattern.
