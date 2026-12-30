# u3time: the rule for the walk's vector rows (R-64 U3), written before any program is timed

STATUS: DRAFT 2026-12-30 lane r64u3; review r424's fixes applied 2026-12-30 by lane r64u3fix (the kit manager's R-6 and R-7). The
open choices are SETTLED by R-6 apart from choice 4, which stays OPEN with both readings. The FREEZE commit (STATUS: FROZEN) re-pins
`SHA=` in `tests/memfn/timing/u3time_job.sh` to itself, so the timed code is the reviewed code. The job's `--dry-run` refuses a rule
that is not FROZEN; its `--smoke` (bounded by `tests/memfn/timing/run_u3time_smoke.sh`) runs the whole job on 2 rows, with no gate.

The design's shape is `docs/design/memfn/walk_vector.md` rev 4.1 §7.2; where this file and §7.2 differ, §7.2 holds until the
freeze settles the difference. `tests/memfn/timing/u3time_ana.py` carries the rule out; if the two differ, this file holds.
The figure, the null and the texts' code are u2time's (`docs/dev/lanes/u2time_rule.md` on lane/memfn-r64u2, FROZEN 2026-12-29),
which are loopmend's.

**What it decides (§7.2, r395 R27).** KEEP or DELETE for each CANDIDATE walk level row (`walk-vector-w32`, `walk-vector-w16`,
`walk-vector-q16`; D155 Q-R9-2, D144 item 1's tier), before landing. It is not their acceptance: that is a later pcrec-bench
request through main on every bench box that runs the level (Zen 4 and Zen 1 for x86, the Mac for q16; D144 add. 4).

**Seen before it was written.** No time of any walk level body, on any box. Only answers and counts: G2-WV (0 mismatches over
52,827,390 cells per target, `r64u3_evidence/g2wv/`), the guarded-byte worsts per row, and r395's and r414's prototype
answer counts the design quotes. No mark, number or class of pattern here was taken from a timing.

## Programs (per pattern, per target T)

- **Y, THE YARDSTICK (judged; review r424 MEASURE-2, main's words in the kit manager's R-8):** T WITHOUT the rows, the pattern
  at `-fmemfn-simd=T --memfn=no-walk-vector`, so the rows are the one variable. "Today's loop" is D239's wording: the loop the
  default ships (R-62's table row included where it is chosen), compiled at T (rev 4: "U3 is timed against TODAY'S loop, so the
  function's own cost is inside its verdict"; D210). The choice the verdict
  makes is "at T, with or without the walk rows", and this text holds the file's target pragma constant: at an x86 target the
  pragma (`#pragma GCC target` / `clang attribute push`) recompiles EVERY function of the matcher, and it stays when the walk
  rows are denied, so OFF (no pragma) against ON would credit or blame the walk rows for the retarget of the rest of the matcher.
  At `armv8-a` the pragma question does not arise (the target has no region, `match_api.md` §6.3.10¶15): Y differs from OFF
  there only where another form renders at the target, and r424 found none in the population (the census's `y_moved` counts it).
- **ON:** the same pattern at `-fmemfn-simd=T`, T = `x86-64` (w16), `x86-64-v3` (w32 over w16, or w32 alone) or `armv8-a` (q16).
- **OFF (timed; never judges the rows):** the default artifact (`-fno-memfn-simd`), today's inline walk in machine code (§0.4).
  Main's two conditions (R-8), part of this rule before its freeze:
  (a) OFF is TIMED, and the gain is STATED against it (D210's last sentence): every group line gives ON / OFF beside ON / Y,
  and each level row prints a `gain vs OFF (stated, never judged)` line;
  (b) every pattern slower at T than with SIMD off (ON over OFF past the cell's null, or a short call past its band) is LISTED
  BY NAME in its own file, `slower_than_off.tsv` beside `slower.tsv`, for main. That list judges the OPTION
  (`-fmemfn-simd=T`), not the rows; it never changes a row's KEEP or DELETE. OFF / Y is the pragma's own term.
- **FUNC (reported, never judged):** OFF plus §0.5 (b) with no level rendered: the floor `<H>wv__body`, the selector `<H>wv`
  calling it and the `#undef`/`#define` pair (the ON shape minus the vector rows, §0.4's FUNC arm; built by
  `u2p_census.func_text` of OFF, R-6 item 6, the FUNC U2''s census proved; read against OFF, whose text it is), so a losing
  cell's cause splits into the function's own cost (FUNC / OFF), the pragma's (OFF / Y) and the vector body's (D233). It decides
  nothing; its readings go to main for [WALK-GAIN].
- **Y2:** Y's file built again into its own object: the null's arm (the noise of the judged yardstick).
- One shared object a program, `CC -O<l> -w -shared -fPIC`, loaded by u2time's driver (`u3time_drv.c`, its copy). **-O2 and -O3,
  each its own cell.** A cell is (box, compiler, -O level, target).

## Arms (§7.2: "the rule picks between arms before the run by a stated criterion, never after")

The kit renders ONE arm today, **V-L0** (§3.4.4's kernel: no lead-in, the tables set up in the level body). §7.2 also names
**V-L1** (a scalar lead-in of the first bytes before the vector entry) and a **hoisted-tables twin** ([MEMFN-ENTRYSINK]).
Neither is built (open choice 1). With one arm there is nothing to choose and no choosing half: the whole population is judged.

## Population

- **New patterns** (§7.2), none in findwhy's 143, loopmend's 150, u2time's 606 or the corpus, `--no-captures`, written by
  `u3time_pop.py` from this paragraph: stop sets of every class the levels split on (corrected to the generator by r424
  MEASURE-7): EQ-OR at its edge (`eq3`, 3 members), past it (`eq4`, `eq6`), ranges (`r1`-`r4`, and `r5` = R_MAX + 1, where w16
  declines), dense (over 128 members) and high (members in 128..255); the generator writes no 1- or 2-member class, so of the
  walk's WRITTEN-COMPARE bands (1, 2, 3, 4, 5-8, 9+) band 1 has no row (the counts below); in one-position windows (`C`, `(?:C)`) and near-miss
  windows (`C[0-9]{2}`, `C[A-Z][a-z]`, `C{3}`, `Cx[0-9]`, `C(?=[0-9])`) and at d > 0 (`[a-z]{2}C`); the first 6 of each (class,
  shape) by sha256 of the pattern, among 16 seeded candidates, KEPT only where OFF's walk tests exactly C's bytes (the window
  search may walk another position: `Cx[0-9]` walks `x`, most dense sets walk the window's other positions; such a (class,
  shape) has fewer rows, and its count is printed). The committed population is `tests/memfn/timing/u3time_pop.tsv` (391
  rows: 382 new (band 2 42, 3 85, 4 83, 5-8 126, 9+ 46; dense 12 rows, `Cx[0-9]` none) and 9 `named`, R-64's six and main's
  eight, u2time's `named` rows as they are). Plus, on the box
  that runs, every pcrec-bench pattern (read-only; c-default's argv) whose ON artifact names a walk token: REPORTED, never
  judged (§7.2; r424 MEASURE-6, R-7).
- **Census, per (box, compiler, -O level, target)** (`u3time_census.py`): Y against ON (the movers; OFF against Y is reported
  as `y_moved`, the pragma's own move), `objdump -d --no-show-raw-insn` with
  addresses cut. A row whose ON text names no walk token at T, or whose machine code does not move, is LISTED with its count and
  not timed. Every machine-code mover of a cell is timed in that cell.
- **The vectorized column (D210):** in each object, the count of SIMD byte-compare and reduce instructions (x86 `pcmpeq*`,
  `pcmpgt*`, `pminu*`, `pmaxu*`, `pmovmskb`, `ptest`, `psubus*`, `pshufb`, `vpcmp*b`, `kortest*` and `v` forms; arm64 `cmeq`,
  `cmhs`, `cmhi`, `cmtst`, `tbl`, `shrn`, `umaxp`/`umaxv`/`uminp`/`uminv`), for OFF, Y and ON. The walk in OFF and Y holds no
  intrinsic, so their count is the compiler's vectorizer: a Y that gcc -O3 vectorized is a different yardstick, and is stated
  per row (`yardstick-vectorized`), never pooled with a scalar Y.
- **Groups reported, each cell:** all; per level row (the ON token's top level; the `+w16` rung's short calls beside w16); per
  stop-set class; per band; per shape; d > 0; Y vectorized; the rows whose OFF and Y machine code differ (`pragma-moved`); the
  bench rows. Each group line gives ON/Y (the judged figure), ON/OFF, FUNC/OFF and OFF/Y per text kind, the short calls' ON - Y,
  and the size column.

## Texts (§7.2)

u2time's set made by its code (`u3time_bundle.py` keeps `u2time_bundle.py`'s text part): `none` (no match), the four natural
texts (prose, C source, records (CSV), log), `dense` (packed matches), `near` (packed near misses), `alt` (alternating stops),
`gap8`, `gap24`, `gap100` (a stop every 8, 24, 100 bytes, no match), and three short-call texts `short15` (0-15 bytes),
`short63` (16-63), `short255` (64-255), 256 subjects each, a fresh call a subject. The made texts use OFF's walk (its stop
bytes) and the trace build's COVERSET; a text a pattern cannot have is missing, and counted.

## One figure and the null

- **The figure:** u2time's: the median over ROUNDS rounds, each a new process and the median of 5 samples of at least 1 ms, of
  cycles a byte on x86 (perf counters) or ns a byte on the Mac (a call for the short texts). The program that goes first rotates
  (OFF Y ON FUNC Y2, then each of its five rotations). Pinned by `taskset -c 6` where taskset exists. **ROUNDS = 35** (u2time's, open
  choice 2).
- **A cell** is ON over Y for one pattern and text in one (box, compiler, level, target). A short text's cell is ON minus Y,
  a call.
- **The null,** per cell (box, compiler, level, target) and text: the 95th percentile over the cell's movers of |log(Y2 / Y)|,
  as a ratio; for a short text the 95th percentile of |Y2 - Y| a call (the band).
- **VOID, its scope and its precedence (review r424 MEASURE-3).** A cell whose null is over 5 % on any RATIO text is VOID: its
  marks are not read (its figures are within its noise), and the marks are not loosened by it. A short text never voids a cell:
  its null is the band, which the S marks add to their slack. For a level row, across its verdict cells: a mark that fails in a
  cell whose null holds is a measured loss, which no other cell's noise can clear, so **DELETE wins over VOID**; the row is VOID
  only when no such loss stands and some verdict cell is VOID. A VOID row is run once more (R-6 item 7); VOID again goes to main.
- **Incomplete (review r424 MEASURE-5):** completeness is read from the census's movers and the bundle's `texts.tsv`, never
  from what the result holds: every (mover, text, arm) of every cell must have ROUNDS figures. A missing round, a missing text
  or mover, a BAD program, a shared counter or a broken result line makes the whole run VOID, no verdict, its first reasons
  printed. A BAD program does not end the job: ana runs and prints the VOID line.

## The marks (settled by R-6; frozen with the rule)

Applied per LEVEL ROW, over the cells of its verdict box, each cell by itself, over that row's JUDGED machine-code movers: a
population row (the `new` and `named` ones) whose ON token names the row at the top. `w32+w16` belongs to `walk-vector-w32`;
its `+w16` short-tail calls are REPORTED beside `walk-vector-w16` (a group line), never judged (R-7, MEASURE-4). pcrec-bench
rows are REPORTED, never judged (§7.2: "new ones, not used by the findwhy, loopmend or wrapper nights"; findwhy and u2time used
them; R-7, MEASURE-6): a group line per row and cell.

| | mark (G-names are §7.2's) |
|---|---|
| G1 | **pooled, per text kind** (no match `none`; natural; packed `dense`/`near`/`alt`; gaps `gap8`/`gap24`/`gap100`): the geometric mean of ON / OFF over the row's movers **at most 1.00** |
| G2a | **worst cell:** no cell over **1.10** on any ratio text |
| G2b | **near-miss mean:** on `near`, the geometric mean **at most 1.02** |
| S | **short calls, an ABSOLUTE delta per call** (D144 add. 1): on each of `short15`, `short63`, `short255`, the row's median ON minus OFF a call at most the null's band **+ 5 cycles** (x86) / **+ 2 ns** (Mac), and no single cell over band **+ 20 cycles** / **+ 8 ns** |
| A | **no answer that differs**: the match count and the hash of every pass equal across OFF, ON, FUNC and OFF2 of a pattern on the box (all compilers, levels and targets), and no drift between samples |

Every cell over its mark is named with its cause read from the emitted machine code and checked by one change (D233), with the
FUNC arm's reading beside it (the function's own cost or the body's) and whether the same loss exists on another route today.

## Verdict, per level row

- **KEEP:** every mark holds in every cell of the row's verdict box, and no verdict cell is VOID. **DELETE:** a mark fails in a
  verdict cell whose null holds, or mark A fails anywhere (the row and its deny are removed by a follow-up change; its token values
  leave the spec). **VOID:** no DELETE stands and a verdict cell is VOID, or the run is incomplete. **NONE:** the row's verdict box
  ran and holds no judged mover (a population nobody counted, K35: a broken token read or mover census reads NONE, never KEEP).
- **The size column (review r424 EMIT-4), reported beside every group line:** the median of ON's text-section bytes minus Y's,
  and the median ratio (the census's `size_off`, `size_y`, `size_on`). It decides nothing; the marks judge time only (D210).
- **Every ON cell slower than THE YARDSTICK past the null's band, below the mark or not, is LISTED to main with its pattern**
  (D240, D212's D186 addendum): `slower.tsv`, one row a cell (its FUNC / OFF beside it); ON slower than OFF is condition (b)'s
  own file, `slower_than_off.tsv`. The marks decide only KEEP or DELETE.
- The job's last line: `VERDICT w32=KEEP|DELETE|VOID|NONE w16=... q16=... | slower cells N: <slower.tsv> | slower than OFF M:
  <slower_than_off.tsv>` (a row its window does not run reads `-`). verdict.txt's first line names the q16 mode (`U3T_Q16=judge|report`).
- **The windows' conjunction (R-6 item 8, r424 MEASURE-4).** Each window prints its own VERDICT line; a row's verdict is the
  conjunction of its windows' values, the first that holds of: any DELETE -> DELETE; else any VOID -> VOID; else any NONE ->
  NONE; else any KEEP -> KEEP; else `-` (`-` is the identity). The tool: `u3time_ana.py --conjoin W1/verdict.txt W2/verdict.txt`.
  Each row is judged in ONE window today (w32 at `x86-64-v3`, w16 at `x86-64`, q16 at `armv8-a`), so the table is what holds
  when a row's verdict box spans windows.

## Boxes

- **x86, the verdict box for `walk-vector-w32` and `walk-vector-w16`** (the Linux dev box, Zen 4: gcc 15.2 and clang, D144 item
  1): cells gcc-O2, gcc-O3, clang-O2, clang-O3; `walk-vector-w32`'s at `x86-64-v3`, `walk-vector-w16`'s at `x86-64` (at
  `x86-64-v3` no population row has w16 at the top: r424 counted `w32+w16` 158, `w32` 45, none 1). The job is `tests/memfn/timing/u3time_job.sh`,
  key `300-kit-u3time`, queued by main in a window main clears.
- **The Mac, for `walk-vector-q16`** (gcc-16 and Apple clang at `armv8-a`): whether the gcc-16 cells judge is OPEN (open choice
  4, both readings written there); an Apple-clang cell is a REPORTED reading that never blocks (D147 add. 8.2's split for
  NEON V). The Mac run is the same job with `U3T_BOX=mac`.

**Not said by this run.** Zen 1 (AVX2 as 2 x 128 uops: w32's verdict can differ there; acceptance's); predictor-learned texts are
cheaper than in life; -O0 (not a timed regime); the arms V-L1 and the hoisted twin (not built).

## The choices (the design does not fix them): SETTLED by the kit manager's R-6, apart from choice 4

1. **The arms.** §7.2 names V-L0, V-L1 and a hoisted-tables twin, and a choosing half. Only V-L0 is built. **Settled:** this run
   times V-L0 alone and judges the whole population (no choosing half); a V-L1 or hoisted row is a later CANDIDATE with its own
   run, triggered by a DELETE whose cause (D233) is the entry or the table setup.
2. **Rounds.** **Settled: 35**, u2time's frozen number (its null at most 1.6 % on the same box).
3. **G2a's cap.** **Settled: 1.10**: a vector body on a one-position window pays an entry test and a table setup per call; the
   wrapper's 1.03 was for a change that moved no instruction class. The freeze does not tighten it (R-6 item 3).
4. **The Mac's standing: OPEN** (the kit's rulings R-2, R-3: the item `vector-loop-mac-verdict` is the OWNER's, D147 add.
   8.1 "no other aarch64 form"; the rest of the rule freezes without it). Both readings, written before any data:
   - **(yes)** the Mac P-core judges walk-vector-q16: its gcc-16 cells at `armv8-a` are the row's verdict cells, Apple clang
     reported (D147 add. 8.2's split), and the q16 verdict is KEEP, DELETE or VOID by the marks above.
   - **(no)** the Mac's q16 cells are REPORTED and judged by nothing: the verdict line reads `q16=-` until a non-Mac aarch64
     box exists, and walk-vector-q16 stays CANDIDATE with no timing verdict.
   Both readings are CODE, reviewed before the freeze (r424 MEASURE-8): `U3T_Q16=judge` is (yes), `U3T_Q16=report` (no), the
   default until the owner's answer; the mode is printed on verdict.txt's first line, and `u3time_ana.py --selftest` runs both.
   The freeze edits no timed code for either. `tests/memfn/rows_check.py` holds the row at CANDIDATE either way (GRANT_OPEN).
5. **Population sizes.** **Settled:** 6 per (class, band, shape) as written; the generator prints its count, and a class the
   levels cannot reach (e.g. R_MAX + 1 at x86-64) is counted as LISTED, not dropped.
6. **FUNC's text.** **Settled:** `u2p_census.func_text` of OFF (U2''s proven FUNC: §0.5 (b) with no level), not a cut of ON's
   text: it is the same function shape, and its answers are checked with every arm's by mark A.
7. **A VOID run.** **Settled:** u2time's: run once more; VOID again goes to main.
8. **The wall.** **Settled:** two windows, `U3T_TARGETS=x86-64-v3` then `x86-64`, at `U3T_PER=3` (~204 rows), each printing its
   own VERDICT line, the row verdict their conjunction (the table under "Verdict"). At 5 arms (the yardstick added by r424
   MEASURE-2) the arithmetic is ~7.1 h (v3, 203 walk-token rows) and ~5.5 h (x86-64, 158) before bench rows; EST and CAP are
   re-derived on the Linux box at the job's first run (R-7, MEASURE-6). Each level row is judged over the cells of its own
   window: w32 at `x86-64-v3`, w16 at `x86-64`; the `+w16` rows' short calls at `x86-64-v3` are reported (R-7).
