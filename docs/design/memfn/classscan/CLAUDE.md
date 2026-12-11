# docs/design/memfn/classscan/ — the class-run scan study's sources (evidence for ../classscan.md)

NON-BINDING study (lane classscan, 2026-12-10). Probes, not checks: never built or run by `make`; every number is
MEASURED, directional (Mac M1 Max, gcc-16 16.2 `-O2 -march=armv8-a` and Apple clang 21 `-O2`, D144 add. 1). Build
into a scratch dir under `$PCREC_TMPDIR`, never here. Each command and its output is quoted in ../classscan.md.

Versions and splicing
- `classscan.h` — versions A (shape reference), B (scalar jump), C (NEON stride blocks), C2 (lane-mask jump) and
  REF (A + NEON V verify); one text, parameterized by `CS_K`, `CS_IN`, `CS_TAB`, so the tested text is the timed text.
- `render.sh TREE OUT` — renders every grid cell with TREE/build/pcrec (default, cover with D-hors denied, cover
  with D-hors) and runs `splice.py`; copies neon_v's `dig_on.c`/`dig_neon2.c` arms.
- `splice.py DIR CELL K CLASS` — writes b0t (D-hors transplanted), b, c, c2, ref (and bt, ct for multi-range
  classes) by replacing ONLY the rendered A artifact's scan statement.
- `build.sh RDIR CC TAG` — compiles every arm into a timing binary (`csdrv.c`) and a checking binary (`artcheck.c`).

Correctness
- `oracle_gen.py OUT [SEED]` — the cases, expectations from python3 `re` only.
- `oracle_test.c` — the versions against the cases, two guard-page layouts (or `CS_HEAP=1`, exact-size heap copies
  for ASan). Output `oracle_run.txt`.
- `mutants.sh CASES SCRATCH` — one-line mutants of classscan.h that the oracle test must kill. Output `mutants_run.txt`.
- `artcheck.c`, `artcheck_all.sh` — every TIMED binary against the cases. Outputs `artcheck_g16.txt`, `artcheck_clang.txt`.

Timing
- `csdrv.c` — the whole-search find-all driver (neon_v drv.c's subjects plus hitdense and nearmiss).
- `time.sh RDIR TAG ROUND [premise|grid]` — one batch (run under the Mac suite lock).
- `tables.py OUT...` — ratio tables, the match-count agreement check, the round-to-round spread.
- `out/` — raw outputs: `premise1.txt`, `grid_g16_1.txt`, `grid_g16_2.txt`, `grid_clang_1.txt`, `tables.txt`, and
  gcc-16's `rx__search` asm of five `\d{32}` arms (`*_d32.rx__search.s`).
