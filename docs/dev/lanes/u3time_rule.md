# u3time: the rule for the walk's vector rows (R-64 U3), written before any program is timed

STATUS: DRAFT 2026-12-30 lane r64u3. The kit manager settles the open choices at the end and freezes it; the freeze re-pins `SHA=`
in `tests/memfn/timing/u3time_job.sh` to the freeze commit. The job's `--dry-run` refuses a rule that is not FROZEN.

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

- **OFF:** the default artifact (`-fno-memfn-simd`), today's inline walk in machine code (§0.4), the YARDSTICK (rev 4: "U3 is
  timed against TODAY'S loop, so the function's own cost is inside its verdict"; D210).
- **ON:** the same pattern at `-fmemfn-simd=T`, T = `x86-64` (w16), `x86-64-v3` (w32 over w16, or w32 alone) or `armv8-a` (q16).
- **FUNC (reported, never judged):** OFF plus §0.5 (b) with no level rendered: the floor `<H>wv__body`, the selector `<H>wv`
  calling it and the `#undef`/`#define` pair (the ON shape minus the vector rows, §0.4's FUNC arm; built by
  `u2p_census.func_text`, the FUNC U2''s census proved), so a losing cell's cause splits into the function's own cost and the
  vector body's (D233). It decides nothing; its readings go to main for [WALK-GAIN].
- **OFF2:** OFF's file built again into its own object: the null's arm.
- One shared object a program, `CC -O<l> -w -shared -fPIC`, loaded by u2time's driver (`u3time_drv.c`, its copy). **-O2 and -O3,
  each its own cell.** A cell is (box, compiler, -O level, target).

## Arms (§7.2: "the rule picks between arms before the run by a stated criterion, never after")

The kit renders ONE arm today, **V-L0** (§3.4.4's kernel: no lead-in, the tables set up in the level body). §7.2 also names
**V-L1** (a scalar lead-in of the first bytes before the vector entry) and a **hoisted-tables twin** ([MEMFN-ENTRYSINK]).
Neither is built (open choice 1). With one arm there is nothing to choose and no choosing half: the whole population is judged.

## Population

- **New patterns** (§7.2), none in findwhy's 143, loopmend's 150, u2time's 606 or the corpus, `--no-captures`, written by
  `u3time_pop.py` from this paragraph: stop sets of every class the levels split on, each at every WRITTEN-COMPARE band of the
  walk's test (1, 2, 3, 4, 5-8, 9+): EQ-OR (1, 2, 3 members), past it (4 members), ranges (1-4, and 5 = R_MAX + 1, where w16
  declines), dense (over 128 members) and high (members in 128..255); in one-position windows (`C`, `(?:C)`) and near-miss
  windows (`C[0-9]{2}`, `C[A-Z][a-z]`, `C{3}`, `Cx[0-9]`, `C(?=[0-9])`) and at d > 0 (`[a-z]{2}C`); the first 6 of each (class,
  shape) by sha256 of the pattern, among 16 seeded candidates, KEPT only where OFF's walk tests exactly C's bytes (the window
  search may walk another position: `Cx[0-9]` walks `x`, most dense sets walk the window's other positions; such a (class,
  shape) has fewer rows, and its count is printed). The committed population is `tests/memfn/timing/u3time_pop.tsv` (391
  rows: 382 new (band 2 42, 3 85, 4 83, 5-8 126, 9+ 46; dense 12 rows, `Cx[0-9]` none) and 9 `named`, R-64's six and main's
  eight, u2time's `named` rows as they are). Plus, on the box
  that runs, every pcrec-bench pattern (read-only; c-default's argv) whose ON artifact names a walk token.
- **Census, per (box, compiler, -O level, target)** (`u3time_census.py`): OFF against ON, `objdump -d --no-show-raw-insn` with
  addresses cut. A row whose ON text names no walk token at T, or whose machine code does not move, is LISTED with its count and
  not timed. Every machine-code mover of a cell is timed in that cell.
- **The vectorized column (D210):** in each object, the count of SIMD byte-compare and reduce instructions (x86 `pcmpeq*`,
  `pcmpgt*`, `pminu*`, `pmaxu*`, `pmovmskb`, `ptest`, `psubus*`, `pshufb`, `vpcmp*b`, `kortest*` and `v` forms; arm64 `cmeq`,
  `cmhs`, `cmhi`, `cmtst`, `tbl`, `shrn`, `umaxp`/`umaxv`/`uminp`/`uminv`). OFF holds no intrinsic, so OFF's count is the
  compiler's vectorizer: an OFF that gcc -O3 vectorized is a different yardstick, and is stated per row, never pooled with a
  scalar OFF.
- **Groups reported, each cell:** all; per level row (the ON token's top level, and `w32+w16` apart from `w32`); per stop-set
  class; per band; one-position and near-miss; d = 0 and d > 0; OFF vectorized and OFF scalar.

## Texts (§7.2)

u2time's set made by its code (`u3time_bundle.py` keeps `u2time_bundle.py`'s text part): `none` (no match), the four natural
texts (prose, C source, records (CSV), log), `dense` (packed matches), `near` (packed near misses), `alt` (alternating stops),
`gap8`, `gap24`, `gap100` (a stop every 8, 24, 100 bytes, no match), and three short-call texts `short15` (0-15 bytes),
`short63` (16-63), `short255` (64-255), 256 subjects each, a fresh call a subject. The made texts use OFF's walk (its stop
bytes) and the trace build's COVERSET; a text a pattern cannot have is missing, and counted.

## One figure and the null

- **The figure:** u2time's: the median over ROUNDS rounds, each a new process and the median of 5 samples of at least 1 ms, of
  cycles a byte on x86 (perf counters) or ns a byte on the Mac (a call for the short texts). The program that goes first rotates
  (OFF ON FUNC OFF2, then each of its four rotations). Pinned by `taskset -c 6` where taskset exists. **ROUNDS = 35** (u2time's, open
  choice 2).
- **A cell** is ON over OFF for one pattern and text in one (box, compiler, level, target). A short text's cell is ON minus OFF,
  a call.
- **The null,** per cell and text: the 95th percentile over the movers of |log(OFF2 / OFF)|, as a ratio; for a short text the
  95th percentile of |OFF2 - OFF| a call (the band). **Over 5 % on any text: the run is VOID and is run once more. The marks are
  not loosened by it.**
- **Incomplete:** a missing round, a shared counter, a broken result line: VOID, no verdict.

## The marks (PROPOSAL until the freeze)

Applied per LEVEL ROW, over the cells of its verdict box, each cell by itself, over that row's machine-code movers (a mover
belongs to the row its ON token names at the top; `w32+w16` belongs to `walk-vector-w32` and, for its short-tail calls, is
reported beside `walk-vector-w16`):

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

- **KEEP:** every mark holds in every cell of the row's verdict box, and no run is VOID. **DELETE:** a mark fails (the row and
  its deny are removed by a follow-up change; its token values leave the spec). **VOID:** the null is over 5 % in a cell, or the
  run is incomplete.
- **Every ON cell slower than OFF past the null's band, below the mark or not, is LISTED to main with its pattern** (D240,
  D212's D186 addendum): `slower.tsv`, one row a cell. The marks decide only KEEP or DELETE.
- The job's last line: `VERDICT w32=KEEP|DELETE|VOID w16=... q16=... | slower cells N: <slower.tsv>` (a row its box does not run
  reads `-`).

## Boxes

- **x86, the verdict box for `walk-vector-w32` and `walk-vector-w16`** (the Linux dev box, Zen 4: gcc 15.2 and clang, D144 item
  1): cells gcc-O2, gcc-O3, clang-O2, clang-O3 at `x86-64` and at `x86-64-v3`. The job is `tests/memfn/timing/u3time_job.sh`,
  key `300-kit-u3time`, queued by main in a window main clears.
- **The Mac, for `walk-vector-q16`** (gcc-16 and Apple clang at `armv8-a`): whether the gcc-16 cells judge is OPEN (open choice
  4, both readings written there); an Apple-clang cell is a REPORTED reading that never blocks (D147 add. 8.2's split for
  NEON V). The Mac run is the same job with `U3T_BOX=mac`.

**Not said by this run.** Zen 1 (AVX2 as 2 x 128 uops: w32's verdict can differ there; acceptance's); predictor-learned texts are
cheaper than in life; -O0 (not a timed regime); the arms V-L1 and the hoisted twin (not built).

## Open choices (the design does not fix them; each with the lane's recommendation)

1. **The arms.** §7.2 names V-L0, V-L1 and a hoisted-tables twin, and a choosing half. Only V-L0 is built. *Recommend:* this run
   times V-L0 alone and judges the whole population (no choosing half); a V-L1 or hoisted row is a later CANDIDATE with its own
   run, triggered by a DELETE whose cause (D233) is the entry or the table setup.
2. **Rounds.** *Recommend 35*, u2time's frozen number (its null at most 1.6 % on the same box).
3. **G2a's cap.** *Recommend 1.10*: a vector body on a one-position window pays an entry test and a table setup per call; the
   wrapper's 1.03 was for a change that moved no instruction class. The freeze may tighten it.
4. **The Mac's standing: OPEN** (the kit's rulings R-2, R-3: the item `vector-loop-mac-verdict` is the OWNER's, D147 add.
   8.1 "no other aarch64 form"; the rest of the rule freezes without it). Both readings, written before any data:
   - **(yes)** the Mac P-core judges walk-vector-q16: its gcc-16 cells at `armv8-a` are the row's verdict cells, Apple clang
     reported (D147 add. 8.2's split), and the q16 verdict is KEEP, DELETE or VOID by the marks above.
   - **(no)** the Mac's q16 cells are REPORTED and judged by nothing: the verdict line reads `q16=-` until a non-Mac aarch64
     box exists, and walk-vector-q16 stays CANDIDATE with no timing verdict.
   `u3time_ana.py` implements (yes) (`verdict_cell`); under (no) its q16 field is read as reported and the line edited to `-`
   by the freeze. `tests/memfn/rows_check.py` holds the row at CANDIDATE either way (GRANT_OPEN).
5. **Population sizes.** *Recommend* 6 per (class, band, shape) as written; the generator prints its count, and a class the
   levels cannot reach (e.g. R_MAX + 1 at x86-64) is counted as LISTED, not dropped.
6. **FUNC's text.** *Recommend* `u2p_census.func_text` of OFF (U2''s proven FUNC: §0.5 (b) with no level), not a cut of ON's
   text: it is the same function shape, and its answers are checked with every arm's by mark A.
7. **A VOID run.** *Recommend* u2time's: run once more; VOID again goes to main.
8. **The wall.** At 6 rows per (class, shape), both x86 targets, 4 cells, 4 arms and 35 rounds, the run is ~300k programs,
   ~15 h: not one window. *Recommend* one window per target (`U3T_TARGETS=x86-64-v3`, then `x86-64`) at 3 rows per (class,
   shape) (`U3T_PER=3`, ~191 rows): ~5.3 h and ~3.7 h (the job's header and `--dry-run` print the figure). The marks are not
   changed by the split: each level row is judged over the cells of its own window (w32 at `x86-64-v3`; w16 at both, its
   `x86-64` cells and the `+w16` rows' short calls).
