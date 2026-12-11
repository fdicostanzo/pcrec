# docs/design/memfn/class_jump/ — evidence for ../class_jump.md (R-52 [KIT-CLASSJUMP])

DIRECTIONAL evidence (lane classjump, 2026-12-10; Mac M1 Max, gcc-16 16.2 `-O2 -march=armv8-a`; D144 add. 1:
verdicts are Linux's). Probes, not checks: never built or run by `make`. Build into a scratch dir under
`$PCREC_TMPDIR`, never here. Reuses `../classscan/` by path (its classscan.h, render.sh, splice.py, csdrv.c,
artcheck.c, oracle_test.c, oracle_gen.py) and never edits it.

Sources
- `cj.h` — arm 4's variants over classscan.h: `cs_B4` (B's probe, SIMD back walk and SIMD forward confirm),
  `cs_B4b` (back only), `cs_B4f` (forward only), `cs_B4h` (a scalar head of `CJ_HEAD` bytes, then B4).
- `splice.py` — B's unrolled-verify variants on the rendered cover site: `bf` (front chain, resume past the first
  failure), `bu` (reverse chain), `bft`/`but` (a 256-byte membership table).
- `splice.sh` — arm-4 timed arms from classscan's spliced `b_`/`bt_` files (`b4*`, `b4h2`, `b4h4`).
- `cjdrv.c` — classscan's csdrv.c plus the pass-dominated regimes `exactk` and `solid`.
- `count.c` — per-probe counts of A, B0 (D-hors) and B per regime (box-independent).
- `build.sh`, `time.sh` (`grid` | `pass` | `unroll`), `tables.py` — build, one timing batch (under the Mac suite
  lock, owner classjump), the ratio tables with the match-count agreement check.
- `cj_avx2.h` — arm 4 at x86 AVX2 (`cs_B4`, `cs_B4h`), the kit's x86 V block test returning its fail mask; cj.h
  includes it on x86_64. `oracle_x86.sh` — its oracle (Rosetta 2 on the Mac: correctness only).
- `linux_job.sh` — the Linux-first directional queue job `300-classjump-dirtime` (class_jump.md §4.2 L0); rehearsed
  on the Mac with `CLASSJUMP_REHEARSE=1` (`rehearse_run.txt`).
- `oracle.sh` — cj.h's versions against classscan's python3-`re` cases (both guard layouts) and the mutants.

Outputs
- `oracle_run.txt` (cj.h's versions and 14 mutants), `oracle_x86_run.txt`, `artcheck_b4.txt`, `artcheck_unroll.txt` (every timed arm
  against the cases), `count_run.txt`, `out/grid_g16_{1,2}.txt`, `out/pass_g16_{1,2}.txt`,
  `out/unroll_g16_{1,2}.txt`, `out/tables.txt`, `out/tables_unroll.txt`.
