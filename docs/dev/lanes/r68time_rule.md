# r68time: the rule for R-68's two limits, written before any data

STATUS: DRAFT rev 2 (lane r68rev2, 2026-12-30, after review r428; rev 1 lane r68design). Freezes when main settles the
open choices at the end (R-1: settled at the freeze); the freeze commit is pinned in the job
(`tests/memfn/timing/r68_job.sh`, built in U1 of `docs/design/memfn/hop_limits.md`), whose `--dry-run` refuses a rule
that is not FROZEN. `r68_ana.py` carries the rule out; if the two differ, this file holds. Where it and hop_limits.md (its
sections 2.4, 3 and 3.5) differ, this file holds after the freeze. The two limits are R-68's, given go by D251 (the
owner: "two-byte-hop: go ahead").

**Seen before it was written** (RULE-2). The population is unseen BY PATTERN, not by question: no pattern of it was
compiled to object code, run, replayed or timed, and none is in any earlier list (below). The QUESTION was seen:
- times: job 588 (`s3_evidence/esh_588.tsv`, s3_report.md 6.5), D-hors against D-one at 12 sites by E[sh] under the rate:
  the hop won at every cell from E[sh] 3.15 up (gmean ratios 0.512 at 3.15 to 0.235 at 6.01), was mixed at 2.68 (0.605,
  interval 0.252 to 1.100) and lost at 1.00 to 1.03 (2.13, 1.77); losswhy cause 7 and main's reading of `\b(\w\w)\b`
  (today 5,506 cycles, the jump 20,517, today's table loop 4,130, R-67's loop with the table 4,134; R-3); capnight's cure;
  loopmend's x86 verdict (the floor at 6, its clang cells);
- counts: the Mac census of every corpus D-hors site (`r68rev2_evidence/hors_sites.tsv`), rev 1's hot-loop counts
  (`r68design_evidence/kern.txt`, `hop.txt`), and the replay of the emitted hop loop on six texts over rev 1's 84 (a) rows
  and the 30 corpus windows (`r68rev2_evidence/replay.tsv`, advance and verify reads a failing probe, no time);
- review r428's critics compiled rev 1's whole population and replayed its (a) rows: that population is therefore an
  EARLIER LIST and excluded here like every other.
The candidate values, the bands and the cap were drawn with all of that in view.

## The two questions

- **(a) the hop.** Does a D-hors window search whose expected shift on a failing probe, E_fail (hop_limits.md, section 2.1), is
  below a value v run faster when D-hors declines (the row below renders it)? v is chosen from **{1.4, 2, 3}** by the
  verdict below, capped at 3; PROVISIONAL 1.4. (One list, the same in hop_limits.md sections 0 and 2.4: RULE-11.)
- **(b) the floor.** From how many written compares (kit_set_cmps) does the window search's byte walk run faster by a
  256-byte table than by its compares, on the loop each compiler runs (gcc: R-67's one loop; clang: today's)? Chosen
  from {3, 4, 5} per compiler, or 6 (today's, no move); PROVISIONAL gcc 4, clang 6.

## Population (`r68rev2_evidence/r68_pop.tsv`, sha256 f41e87498f65d7127154e93dac7b9a9d532877b2183422b53b9d43ec1e661879)

Written by `r68rev2_evidence/gen_pop.py` at 129b49c1d's source, all `--no-captures`, ordered by sha256 of the pattern
inside each band.
- **(a):** 16 generated windows in each E_fail band (default analysis): E0 [1, 1.4), E1 [1.4, 2), E2 [2, 3), E3 [3, 4),
  E4 [4, 6), E5 [6, 10), E6 10 and over; each takes D-hors at 129b49c1d (one `<H>sh[256]` site). Inside a band the rows
  alternate the strata W (M >= 0.5: the window fails by its own common tests) and R (M < 0.5: it fails by a rare test).
  Per row the file holds E_fail, E_rate, m(STOP), M, k, whether a test reads a context byte, the stratum, and the
  declined walk's kind (`w_walk`: `table` or `B<n>`). Shapes: `C{k}`, `\bC{k}\b`, `C{k}(?=[;:])`, `(?<![0-9])C{k}`,
  `C{k}x?`, `[A-Z]C{k-1}`, two-class pairs; 30 dense classes; k 2 to 40 (R-68: windows of 2 to 8 bytes among them).
- **(b):** generated one-stop windows whose walk is B-walk at 129b49c1d (B-walk-table at 6): 36 each at 3, 4 and 5
  written compares, 16 at 6 (the null band), 24 controls at 2. Classes from printable ASCII (seed 68); shapes `C`,
  `C[0-9]{2}`, `C[A-Z][a-z]`, `C(?=[0-9])`, `C\b`, `\bC`, `(?<![a-z])C`, `Cx[0-9]`.
- **Spares (RULE-9):** `rank` is a row's place in its band. The judged rows are the FIRST 12 of an (a) band, 30 of a (b)
  band (3 to 5), 12 of C6 and 20 of C2 LEFT AFTER THE DRY RUN'S DROPS (bench rows, below, and the census's own drops), in
  rank order; the rest are never timed. The floors below are counted on the rows left.
- **Excluded, by a checked census, not a hand list (RULE-1):** `r68rev2_evidence/earlier.py` takes as SEEN every TAB
  field of every `.tsv` under docs/dev/lanes/ and tests/memfn/timing/ (every lane's evidence: job 588's s3_evidence, r27b's
  job-581 cells, r66time, walkrun, findwhy, loopmend, loopwhy, capnight, rev 1's population and design evidence), every
  string literal of every `.py` there (pick_esh_588.py's HAND and FORCED lists among them), every backtick span of every
  `.md` there (losswhy's, the cure's and every report's named patterns) and of review r428's files, u2time's list
  (lane/u2time-x86) and every file of R-67's frozen list (`r67list_evidence/` at c36d60faf, fresh3.tsv among them). Its
  check fails if any source r428 named contributes nothing or if `[0-9a-f]{7}`, `[a-z]{6}`, `[0-9a-f]{8}`, `[a-z]{4}`,
  `\b(\w\w)\b`, `([^a-z ])` are not seen. A candidate equal to a seen string, or whose search text (the kit's file-scope
  tables and macro lines and the scan statement, prefix `rx`) equals the text of a seen pattern-like string, is dropped:
  330,697 seen strings from 2,680 sources; 24,425 of them pattern-like, compiled, giving 7,960 search texts. The generator then CHECKS the frozen rows against fresh3.tsv and job 588's three tables by pattern: zero.
- **At the dry run:** the job drops every row whose pattern OR SEARCH TEXT equals a bench pattern's on the box (RULE-9
  part 2), and every row of R-67's frozen list (none by construction, r68-pop-r67 accepted), and prints them; it never
  adds a row beyond the spares.
- **The judged rows are read from the census, not assumed** (r424 MEASURE-5): before any timing the job compiles each
  row at the job's commit and keeps it only if (a) H's text holds `<H>sh[256]` and W's does not, or (b) at 3 to 5 C's walk
  has the band's compares and T's walk reads `<H>st`, at 2 the same with the maker's T, at 6 C's and T's machine code is
  EQUAL in the leg (the null band, below); and, at 2 to 5 and for (a), the two arms' machine code differs in the leg. The census
  file lists every dropped row with its reason. **Floors:** 12 judged rows in every (a) band, 30 in every (b) band at 3
  to 5, 12 at C6, 20 at C2, per leg; under one, that leg is INCOMPLETE.

## Programs (each one shared object, `CC -O<l> -w -shared -fPIC`, loopmend's driver)

- (a) **H** the hop: the U1 build with `--memfn=no-skip-floor --memfn=no-byte-table-low`. **W** the decline:
  `--memfn=no-window-skip --memfn=no-byte-table-low` (the row below D-hors), checked by U1's shape check to equal the
  new row's own declined text. **H2** H built again (the null). Both arms carry the floor's deny (FLOOR-4): at a row whose
  declined walk has 4 or 5 compares W is R-67's one loop over compares on gcc, never (b)'s table, so (a)'s verdict does
  not ride on (b)'s. Both denies together are R-67 landed's build.
- (b) **C** compares: the U1 build with `--memfn=no-byte-table-low` (R-67's text: the compares to 5, the table from 6,
  every compiler). **T** the table: the U1 build's own text (hop_limits.md, section 3.3: both stop tests and the count at
  3 to 8 compares, each compiler's limit a number in the macro's lines) with the DECIDING compiler's limit number set to
  the band's count (one number, edited by the job; for gcc at 4 that is the text unedited); at 2 (outside the row) T is
  made from C by the job's maker, first checked equal to the kit's own table text on EVERY row where the kit writes the
  table (a maker that differs on one row: the run is INCOMPLETE). **C2** C built again (the null). **At 6** C and T pick
  the same test on every compiler (their machine code is equal): the band is timed as a null of nulls and judged by no
  mark (FLOOR-1). **At 5 on gcc** C is today's two-step loop (R-67
  admits five compares only with the table) and T is R-67's one loop with the table: band 5 judges the pair as the row
  ships it, not the table alone (RULE-4).
- Four code placements a program (16-byte steps, loopwhy's), so a loss that follows placement is seen as one.

## Texts, the units and the figure

loopmend's text kinds, made by u2time's bundle code (`u2time_bundle.py`): natural (prose, log, source, records; 256 KB each,
NEW stretches: none used by loopmend, loopwhy, u2time, capnight or r67list, chosen by offset from the same sources and
listed by sha256 in the bundle), and made: `none`, `late`, `dense`, `near` (failing windows packed: for (a), k-1 window
bytes then a breaker), `freq`, `short` (256 subjects of 8 to 40 bytes, a call each), `cold` ((b) only: the table thrown
out of every cache before each call). A text a pattern cannot have is missing and counted.

**The units (RULE-5):** a **leg** is (box, compiler, -O level); a **cell** is (row, text, leg); a **band-leg** is (band,
leg). **The figure:** cycles a byte (a call for `short`, `cold`), x86 perf counters; for each placement the median over 35
rounds (each a new process and the median of 5 samples of at least 1 ms, the first program rotating), then the mean of
the four placements. A cell's ratio is W over H for (a), T over C for (b). **The null,** per leg and text: the 95th
percentile over that limit's judged rows of |log(H2 / H)| (resp. C2 / C), as a ratio; for `short` and `cold` the 95th
percentile of |H2 - H| a call, as a fraction of the median H a call.

**What is reported (RULE-10, R-68's "cycles for each text before and after with the noise beside"):** `result.tsv` holds
per cell EACH ARM'S CYCLES (H, W, H2; C, T, C2) a byte or a call, each with its spread over the four placements (min..max)
beside it, the ratio, and the leg-text null both in cycles and in percent. The report prints cycles first, then the ratio
(`H 5,506 (5,505..5,507) W 4,130 (4,129..4,131) 0.75; null 0.9 %, 49 cycles`). Per (a) row it prints E_fail, E_rate,
m(STOP), M, k, context, stratum and w_walk beside its cells (ESH-2), and each (a) band's marks once over its W stratum
and once over its R stratum, so a mixed band is not read as a property of E_fail alone (printed, not judged).

## VOID and INCOMPLETE

- **VOID (a leg and text):** its null over 5 %; for `short`, `cold` over 5 % of the median call. In that leg no mark
  reading that text is read, and none is loosened. A VOID leg is run ONCE more, whole; the first run's file is not pooled
  with it, and there is no third run: VOID again goes to main. A band-leg with a VOID text is VOID. **A VOID band at or
  below the first failing band makes that limit's line VOID**, never a value. A mark that fails in a cell whose null
  holds is a measured loss, which another cell's noise cannot clear.
- **INCOMPLETE (that leg VOID, no line from it):** a band under its floor after the drops; any (row, text, arm,
  placement) of a judged cell without its 35 rounds, read against the census's row list and the bundle's `texts.tsv`,
  never against what the result holds; the T maker differing from the kit on one row; a counter shared with another
  process during the leg (perf reports multiplexing below 100 % for any program); a result line `r68_ana.py` cannot parse.
- **RED (the whole run, every leg, no verdict):** two programs of a pattern that disagree on any answer (match count and
  hash of every pass, across every arm, compiler and level).
- **Which stops what:** a deciding leg (x86 gcc -O2 or clang -O2) VOID or INCOMPLETE leaves that compiler's line VOID; a
  veto leg (the Mac, -O3) VOID or INCOMPLETE leaves that veto unread, and the limit cannot land for that compiler until it
  is read.

## The marks (loopmend's, applied per band-leg; "R" is W for (a), T for (b))

Definitions (RULE-6): a **mean** is the geometric mean over the band's judged rows of the cell ratios on that text;
**`natural`** for a row is the geometric mean of its four natural cells, and "mean `natural`" the geometric mean of those;
"natural cells" are the four a row times the rows (48 for an (a) band, 120 for a (b) band); an allowance "p % (one always
allowed)" is max(1, floor(p x cells)) cells.

| | mark |
|---|---|
| A | gain where promised: mean `none` at most 0.85 AND mean `natural` at most 0.95 (for (a) the decline must win by 15 % on `none`: a tie fails) |
| B | no kind of text loses: the mean of each of none, late, dense, near, freq, short, prose, log, source, records at most 1.03 (`cold` is E's alone; a text with under 4 rows: printed, not judged) |
| C | worst natural cell: at most max(1, floor(0.02 x natural cells)) over 1.10, none over 1.20 |
| D | worst made cell: at most max(1, floor(0.05 x the cells of dense, near, freq, short)) over 1.25, none over 1.50 |
| E | (b) only, cold table: T minus C, median at most 100 ns a call, worst at most 250 |
| F | size: printed per band (median and worst bytes added), not judged (loopmend's amendment 1) |

A band PASSES in a leg when every mark holds. **The controls (C2):** T is the maker's at 2; the marks are applied; if C2
passes every mark, "the marks are weak" is printed beside the (b) verdict (loopmend's); it moves no line. **The null band
(C6):** its T/C ratio is printed beside the leg's null; it is in no mark and no verdict clause. Every cell over 1.10 is
listed with its cause read from the machine code and checked by one change (D233), and whether the same loss exists on
another route today; every cell over 1 + its null goes to main in `slower.tsv`, for the owner, whatever the verdict.

## Verdict (one line per limit and compiler; gcc 15.2 -O2 and clang 21 -O2 on the x86 box decide)

- **(a), per compiler:** v = the lower edge of the first band, from E0 up, that does not PASS, **capped at 3**. E0 does
  not pass: **DROP** (no decline). E0, E1 and E2 all pass: **LAND AT 3**. A pass above a failed band does not lift v.
  **A word to main whenever any band from E3 up passes**, whatever v is (the decline won where the owner said the jump
  stays; ESH-4 case 5). `VERDICT a <compiler> LAND AT v | DROP <why> | VOID <why>`.
- **(a) lands only on one value:** it is one constant in compiler-agnostic C, so it lands at v only if gcc's and clang's
  lines are the same `LAND AT v` and no veto stands on either compiler; lines that differ, a DROP or VOID on either, or a
  veto on either stop (a)'s landing and go to main (`r68-hop-split`; R-68: "do not split by compiler without asking").
- **(b), per compiler** (C6 is not a band here): bands 4 and 5 both pass: **LAND AT 4**; if 3 also passes on each half
  of its rows by sha256 (two halves, each judged alone): **LAND AT 3**. Else band 5 passes: **LAND AT 5**. Else **6** (no
  move: the row is not built for that compiler). `VERDICT b <compiler> LAND AT n | KEEP 6 | VOID <why>`.
- **(b) and the two numbers:** a line moves only its own compiler's number in the macro (R-D252: no compiler in the
  kit's tables). Any clang line other than KEEP 6 goes to main with its cells (clang's code would move; FLOOR-6); lines
  that differ ship only on the owner's answer `table-by-compiler`.
- **Vetoes, which can only say no (RULE-7):** the Mac (gcc-16, Apple clang; the same programs and marks) and **-O3 on
  the x86 box, both compilers**, each read by itself over the rows the verdict WOULD MOVE: for (a) the judged rows of the
  bands below v; for (b) the judged rows of the bands from n up to 5. A veto: mean `none` over 1.00, or any text's mean
  over 1.05, or more than 5 % of natural cells over 1.15, or a wrong answer. A veto stops that limit's landing for that
  compiler ((a): for both, above) and goes to main with its cause; it never picks another value. (Clang may already make
  a good loop of the compares: no gain is no veto.)

**Not said by this run.** Patterns with groups; SIMD levels; other CPUs (Zen 1); the compare chains outside the byte loop
([TABLE-FLOOR]'s remainder); texts passed over many times are kinder to the predictor than life; E_fail's bias on
common-test windows (it reads them low; the W stratum is where that shows).

## The job (U1 builds it; its shape only)

`tests/memfn/timing/r68_job.sh` (`--dry-run`: rule FROZEN, sha pinned, population sha256, the drops, the judged rows),
`r68_census.py` (the judged rows per leg, the T maker's control, the floors), `r68_ana.py` (this rule, one `result.tsv`,
`slower.tsv`, the verdict lines), loopmend's driver. Key `3xx-kit-r68time` queued by main, x86 after 01:00 in a window main
clears; the Mac's run takes the Mac suite lock. About 206 judged rows x 3 arms x 4 placements x 11 texts x 35 rounds a
leg, four deciding and veto legs on x86 (gcc, clang at -O2 and -O3): the wall is the job's first estimate, printed by
`--dry-run`.

## Open choices (each with the lane's recommendation; R-1: settled at the freeze)

1. **(a)'s candidates {1.4, 2, 3} and the cap at 3.** *Recommend* as written: 1.4 sits in the corpus gap under every
   shipped analysis (1.335 to 1.501); 3 is 0.8 times hex8-class's least E_fail (4.25).
2. **-O3:** decided by r428 (RULE-7): a no-only veto. Not open.
3. **One night for both limits.** *Recommend* one job, two verdict families: with the floor denied in (a)'s arms they share
   no program.
4. **The (b) T maker below the floor** (by text), not a test-only kit option. *Recommend* the maker (R-67 NOT ASKED a
   flag); the code round r429 also runs its control at 3 (RULE-8).
5. **Bench rows.** *Recommend* drop by pattern and by search text, never add beyond the spares.
6. **The null's limit 5 %.** *Recommend* 5 % (loopmend's 35 rounds held under 1.6 % on this box); a null over 2 % is
   printed as a caveat beside mark B.
7. **The judged halves for (b)'s LAND AT 3.** *Recommend* loopmend's halves by sha256 of the pattern (15 rows each).
