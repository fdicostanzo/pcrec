# u2time: the rule for the wrapper's timing (R-64 U2), written before any program is timed

STATUS: FROZEN 2026-12-29 kit manager (memfn kit session, after reading lane u2time's draft; every open choice settled as recommended, below). Before the freeze:
settles the open choices at the end, and re-pins `SHA=` in `tests/memfn/timing/u2time_job.sh` to the freeze commit. The job's
`--dry-run` refuses a rule that is not FROZEN.

The design's shape is `docs/design/memfn/walk_vector.md` §7.1; where this file and §7.1 differ, §7.1 holds until the freeze
settles the difference. `tests/memfn/timing/u2time_ana.py` carries the rule out; if the two differ, this file holds.
The texts, the figure and the null are loopmend's (`docs/dev/lanes/loopmend_rule.md` on lane/loopmend, with its amendment 1).

**Seen before it was written.** Only counts, no times: the Mac census of this lane (`u2time_evidence/mac_census.tsv`) and §3.5's
count (52 of 143 gcc-16 -O2 movers on arm64, 9 of 143 under clang). EMIT-1 (review r411): gcc-16 -O3 vectorizes the wrapped
walk on arm64. No x86 figure of OLD, NEW or OLD2 exists. On the Mac, the job's plumbing was run once end to end on 7 rows
(3 rounds, a loaded Mac at load 4.5, `u2time_evidence/mini/`): its figures are not this rule's run, it was VOID on its own null,
and no mark, number or class of pattern here was taken from it.

## Programs

- **OLD:** the default artifact compiled with `--memfn=no-walk-vector` (byte for byte the build before the walk function, by the
  wrap identity check). In branch 1 (R-62 landed, this branch), OLD's search row text is R-62's, in the statement.
- **NEW:** the default artifact (the wrapped walk).
- **OLD2:** OLD's file built again into its own object: the null's arm.
- One shared object a program, `CC -O<l> -w -shared -fPIC`, loaded by loopmend's driver (`tests/memfn/timing/u2time_drv.c`,
  its capture array the one change). **-O2 and -O3, each its own cell.** A cell is (box, compiler, -O level).

## Population

- The rows: `tests/memfn/timing/u2time_pop.tsv` (written by `u2time_pop.py` at the U2 tip, committed) and, on the box that runs,
  every pcrec-bench pattern (`bench/*/patterns/*.rx`, read-only; c-default's argv).
  - `corpus`: the 407 distinct byte c-default movers (`r64u2_evidence/sweep_tip/default.movers`), argv as emit_sweep's c-default
    (`-p rx --features all`, captures kept).
  - `corpus8`: the 120 distinct utf8 movers (`utf8.movers`), the same argv and `-e utf8`.
  - `named`: R-64's six and main's eight, 9 distinct, `--no-captures`.
  - `new`: 70 generated `--no-captures` patterns: 46 classes of every written-compare band (1, 2, 3, 4, 5-8, 9+) in one-position
    windows (`C`, `(?:C)`) and near-miss windows (`C[0-9]{2}`, `C[A-Z][a-z]`, `C{3}`, `Cx[0-9]`, `C(?=[0-9])`); none is in
    findwhy's 143, loopmend's 150 or the corpus; the first 6 of each (band, shape) by sha256 of the pattern (9+ near has 4).
    **The whole list is judged:** no arms, nothing chosen, not halved.
- The BAND is the number of written compares (`<=`, `>=`, `==`) of the walk's test as B-walk writes it (with
  `--memfn=no-byte-table` too, so a B-walk-table site has its band). The FORM is the walk OLD has: `cmp` (B-walk) or `tab`
  (B-walk-table).
- **Census, per box, compiler and -O level** (`u2time_census.py`): the TIMED objects, OLD against NEW,
  `objdump -d --no-show-raw-insn` with addresses cut. A row whose C does not move, or whose machine code does not move, is
  LISTED with its count and not timed. Every machine-code mover of a cell is timed in that cell.
- **The vectorized column (D210; EMIT-1):** in each object, the count of SIMD byte-compare and reduce instructions (x86
  `pcmpeq*`/`pcmpgt*`/`pminu*`/`pmaxu*`/`pmovmskb`/`ptest`/`psubus*`/`vpcmp*b`/`kortest*`, and their `v` forms; arm64
  `cmeq`/`cmhs`/`cmhi`/`cmge`/`cmgt`/`cmtst`/`umaxp`/`umaxv`/`uminp`/`uminv`). The SIMD-off artifact holds no intrinsic, so a
  count is the compiler's vectorizer. A mover is **vectorized** in a cell when NEW's count is over OLD's. It is stated for
  every compiler and -O level, so that a vectorized NEW is never read as the scalar gain.
- **Groups reported, each cell:** all; bands 2 and 3 ([WALK-APART]'s population, §3.5); vectorized and scalar; each src; each
  form. `form tab` with code moved is `vector-loop-r62-inside`'s list (§3.4.5).

## Texts

loopmend's set, made by loopmend's code (`u2time_bundle.py` keeps `build.py`'s text part): the four natural texts (prose, log,
source, records, 256 KB each, from 986adde73), `none`, `late`, `dense`, `near`, `freq` (64 KB, each byte a stop with chance one
half) and `short` (256 subjects of 8 to 40 bytes, a call each). `cold` is not taken (the wrapper moves no table). The made texts
use OLD's walk (its stop bytes) and the trace build's COVERSET (the window's sets); a text a pattern cannot have is missing.

## One figure and the null

- **The figure:** the median over ROUNDS rounds, each a new process and the median of 5 samples of at least 1 ms, of cycles a
  byte on the x86 box (perf counters) or ns a byte on the Mac (a call for `short`). The program that goes first rotates (OLD
  NEW OLD2, NEW OLD2 OLD, OLD2 OLD NEW). Pinned by `taskset -c 6` where taskset exists. **ROUNDS = 35** (open choice 1).
- **A cell** is NEW over OLD for one pattern and text in one (box, compiler, level). `short` is NEW minus OLD, a call.
- **The null,** per cell and text: the 95th percentile over the movers of |log(OLD2 / OLD)|, read as a ratio. For `short`: the
  95th percentile of |OLD2 - OLD| a call (the band). **Over 5 % on any text: the run is VOID and is run once more. The marks
  are not loosened by it.** The x86 box's `290-loopmend-timing`/`291-loopmend-timing2` null (K2 against K, same box and harness:
  at most 1.6 % at 35 rounds) is printed beside this run's own OLD2 null in the report.
- **Incomplete:** a missing round, a shared counter (the driver's flag 1), a broken result line: VOID, no verdict.

## The marks (PROPOSAL until the freeze; main 22:55: "a proposal until the rule file is frozen")

Applied to every cell of the verdict box, each by itself, over all its machine-code movers:

| | mark |
|---|---|
| 1 | no cell over **1.03** (every ratio text: none, late, dense, near, freq, prose, log, source, records) |
| 2 | per text, the geometric mean over the movers **at most 1.00** |
| 3 | **no answer that differs**: the match count and the hash of every pass equal across every program of a pattern on the box (all compilers, levels and arms), and no drift between samples (the driver's flag 2) |
| 4 | **short calls, an ABSOLUTE delta** (D144 add. 1, D147 add. 13): NEW minus OLD a call at most the null's band **+ 5 cycles** (x86) / **+ 2 ns** (Mac) (open choice 3) |

Every cell over 1.03, or past the short-call mark, is named with its cause read from the emitted machine code and checked by one
change (D233), and with whether the same loss exists on another route today. The job records each listed cell's instructions,
jumps taken and misses beside it; the cause is the follow-up lane's.

## Verdict

- **LAND:** every mark holds in every cell of the verdict box, and no run is VOID. **HOLD:** any mark fails. **VOID:** the null is
  over 5 % in a cell, or the run is incomplete.
- **Every NEW cell slower than OLD past the null's band, below the mark or not, is LISTED to main with its pattern, for the owner**
  (D240: "A pattern the wrapper slows goes back to him"; D212's D186 addendum): ratio over 1 + the text's null, or a short delta
  over the band. `slower.tsv`, one row a cell. The marks decide only LAND or HOLD. An exception to D240's rule is a named row with
  its measurement, never an `if` in the function; this rule invents none.
- The job's last line: `VERDICT LAND|HOLD|VOID <why> | slower cells N: <slower.tsv>`.

## Boxes

- **x86, the verdict box** (the Linux dev box, Zen 4: gcc 15.2 and clang, D144 item 1): cells gcc-O2, gcc-O3, clang-O2, clang-O3.
  The job is `tests/memfn/timing/u2time_job.sh`, key `300-kit-u2time`, queued by main in a window main clears.
- **The Mac** (gcc-16, Apple clang): the same rule on the kit's box, its readings REPORTED beside the x86 verdict, as loopmend's
  other compilers. It never decides LAND or HOLD.

**Not said by this run.** Any SIMD body (U3); other CPUs (Zen 1); texts learned by the predictor over many passes are cheaper than
in life; -O0 (EMIT-2: not a timed regime).

## Open choices (the design does not fix them; each with the lane's recommendation)

1. **Rounds.** §7.1 copies loopmend's figure as "7 rounds"; loopmend's own run at 7 was VOID on `near` (11.6 % gcc, 9.6 % clang)
   and its amendment 1 took 35 (null at most 1.6 % on the same box). *Recommend 35*, which is what the job does; at 7 the
   wall is about a fifth.
2. **What mark 2's mean is over.** *Recommend:* the geometric mean per text over all machine-code movers of the cell, as written
   (1.00, not 1.00 + null). At an OLD2 null of 0.1-0.3 % a wrapper that changes nothing can read 1.002 and HOLD: the freeze
   either accepts that (a HOLD goes to main with the list, no harm) or writes the mean as "at most 1.00 + the text's null".
   The lane would keep 1.00: the marks are not loosened by the null.
3. **The short-call number.** §7.1 says "an absolute delta per call against the null's band" and names no number. *Recommend*
   band + 5 cycles (x86) / band + 2 ns (Mac): one or two dependent loads, loopmend's `cold` scale was 100 ns.
4. **Which cells decide.** *Recommend:* all four x86 cells (both compilers, both levels) decide; a vectorized mover is judged by
   the same marks (a loss is a loss), and its gain is reported apart from the scalar group (D210), never pooled as the scalar gain.
5. **Population sizes.** §7.1 fixes the sources, not the counts. *Recommend* the committed 606 rows: corpus byte 407, utf8 120
   (`-e utf8`: the default output at that encoding moves too), named 9, new 70 (6 per band and shape), plus the bench patterns
   the box has. Corpus rows keep their captures (c-default's argv); named and new are `--no-captures` as §7.1 says.
6. **The vectorized test** is object-wide (NEW's SIMD-compare count over OLD's), not limited to the walk's own basic blocks.
   *Recommend* it: gcc -O3 also vectorizes other loops of OLD (40 of 99 Mac movers at -O3 hold some in OLD), which the
   comparison cancels. A block-level test needs a CFG reader the house does not have.
7. **Answers across compilers.** *Recommend* one answer per (pattern, text) across every program on the box, stronger than
   loopmend's per-compiler compare.
8. **A VOID run.** *Recommend* loopmend's: run once more; VOID again is not run a third time and goes to main.
9. **Made texts for a pattern without a COVERSET or a readable stop set** (e.g. several walks: the first walk drives them):
   *Recommend* it is timed on the natural texts and `short` only, and its count is printed.
10. **`vector-loop-r62-inside`.** The census lists the `tab` movers (machine code moved inside the function). *Recommend:* this
    run times them under this rule like every mover; re-timing them by R-62's worst-cell marks (loopmend's C and D) is main's
    separate step before landing, read from the same `result.tsv` (no new run).

## Settled at the freeze (kit manager, 2026-12-29)

Every open choice above is settled AS RECOMMENDED, with no change to any mark:
1. 35 rounds. 2. Mark 2's mean is the geometric mean per text over the cell's machine-code movers, at most 1.00; the null does not loosen it (a HOLD at 1.002 goes to main with its list). 3. Short calls: band + 5 cycles (x86), band + 2 ns (Mac). 4. All four x86 cells decide; a vectorized mover is judged by the same marks, and its gain is reported apart from the scalar group, never pooled (D210; main's EMIT-1 ruling). 5. The committed 606 rows plus the box's bench patterns. 6. The object-wide vectorized test (NEW's SIMD-compare count over OLD's), named in every census row as a PROXY for "the timed loop was vectorized": only the walk text differs between OLD and NEW, so the difference is the walk's. 7. One answer per (pattern, text) across every program on the box. 8. VOID: one more run; VOID again goes to main. 9. Patterns without made texts: natural texts and `short` only, their count printed. 10. The `tab` movers are timed here; R-62's worst-cell re-read is main's step, from the same result.tsv.
The -O3 row is in by name (EMIT-1), with the vectorized column per compiler and level.
