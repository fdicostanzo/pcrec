# docs/design/memfn/class_jump/ — evidence for ../class_jump.md (R-52 [KIT-CLASSJUMP])

DIRECTIONAL evidence (lane classjump, 2026-12-10; rev 2 additions lane classjump2, 2026-12-11, marked [rev2]; Mac M1 Max, gcc-16 16.2 `-O2 -march=armv8-a`; D144 add. 1:
verdicts are Linux's). Probes, not checks: never built or run by `make`. Build into a scratch dir under
`$PCREC_TMPDIR`, never here. Reuses `../classscan/` by path (its classscan.h, render.sh, splice.py, csdrv.c,
artcheck.c, oracle_test.c, oracle_gen.py) and never edits it.

Sources
- `cj.h` — arm 4's variants over classscan.h: `cs_B4` (B's probe, SIMD back walk and SIMD forward confirm),
  `cs_B4b` (back only), `cs_B4f` (forward only), `cs_B4h` (a scalar head of `CJ_HEAD` bytes, then B4; `splice.sh` makes heads 2, 4, 8, 22).
- `cj_comp.h` — R-6's three compositions of arm 4, width-generic (`cs_C4a` back-first, `cs_C4b` forward-first,
  `cs_C4c` jump-back-full-width; [rev2] `cs_C4av`, `cs_C4cv` with the `F-v` forward resume), included by cj.h (NEON W 16)
  and cj_avx2.h (AVX2 W 32).
- `cjcount.c` — scalar loads and block tests of B, 4a, 4b, 4c per regime (per libc: `rand()` subjects, so the job re-runs them on the box [rev2, r216 F30]; `cjcount_run.txt`).
- [rev2] `jsplice.py`, `jsplice.sh`, `jsplice_one.sh`, `jdrv.c` — the REAL-ARTIFACT splice battery (class_jump.md §5.6):
  splices class_jump.md's own `splice-text` block into W's `build/pcrec -p rj` artifact and compares find-all answers
  with the unmodified `-p ro` artifact at every resume, guard pages; parts A (holes: rev 2 declines, rev 1 bites), B
  (admitted sites), C (re-based wlo < 0 / REST shapes), D (doc-text mutants), [rev2] P (R-11 POS-HEAD + its mutants). Output `jsplice_run.txt`.
- [rev2] `premise.sh` + `r216_sound/` (r216 SOUND's bj.py/drv.c, as written) — the F1 premise re-run, `premise_run.txt`.
- [rev2] `decide.py` — the DECISIONS from a `time.sh ... rev2` batch by rules written before the data (Q-1, Q-2, arm 4
  vs J-front, JUMP_V_K_MIN measured and solved, JUMP_HEAD, composition, F-v); exit 1 on an incomplete manifest.
- [rev2] `poshead.py` — R-11's POS-HEAD reading from a `time.sh ... poshead` batch (Q-2 moot?, cost, wins every
  regime?); exit 1 on an incomplete manifest. The L0 job runs it after decide.py.
- [rev2] `render_extra.sh` — the d128 / d256 cells (classscan/render.sh's three calls, unchanged reuse).
- `splice.py` — B's unrolled-verify variants on the rendered cover site: `bf` (front chain, resume past the first
  failure), `bu` (reverse chain), [rev2] `bp` (R-11's POS-HEAD, then `bf`), `bft`/`but`/`bpt` (a 256-byte membership table), and `bt_d*` (R-8's table cell at `\d`).
- `splice.sh` — arm-4 timed arms from classscan's spliced `b_`/`bt_` files (`b4*`, `b4hH`, and `c4VhH` for R-6).
- `cjdrv.c` — classscan's csdrv.c plus the pass-dominated regimes `exactk` and `solid`.
- `count.c` — per-probe counts of A, B0 (D-hors) and B per regime, and B's back-walk distance histogram (R-5,
  class_jump.md §2.5); per libc (`rand()`), re-run on the box by linux_job.sh [rev2, r216 F30].
- `build.sh`, `time.sh` (`grid` | `pass` | `unroll` | `heads` | `comp` | `dtab` | [rev2] `rev2`, `poshead`), `tables.py` — build, one
  timing batch (under the Mac suite lock), the ratio tables with the match-count agreement check. [rev2] time.sh prints
  MISSING / FAILED and exits 1; build.sh builds `c4*`; splice.py caps the unrolled rows at WF_SPAN_HEAD 64.
- `cj_avx2.h` — arm 4 at x86 AVX2 (`cs_B4`, `cs_B4h`, [rev2] `cs_B4b`), the kit's x86 V block test returning its fail mask; cj.h
  includes it on x86_64. `oracle_x86.sh` — its oracle (Rosetta 2 on the Mac: correctness only).
- `linux_job.sh` — the Linux-first directional queue job `300-classjump-dirtime` (class_jump.md §4.2 L0); rehearsed
  on the Mac with `CLASSJUMP_REHEARSE=1` (`rehearse_run.txt`).
- [cjl0fix] `l0fix_drills.sh` (+ `l0fix_drills_run.txt`) — the drills of the r217 L0 job fixes (FLOOR's three terms, no cut-over, counts manifest, HEAD refusal, DONE on every failure path, artcheck K 128 and `cases 0` FAIL); `out/decide_g16_floor.txt` — decide.py over the Mac batch under the corrected FLOOR.
- `oracle.sh` — cj.h's versions against classscan's python3-`re` cases (both guard layouts) and the mutants.

Outputs
- [rev2] `jsplice_run.txt`, `premise_run.txt`, `out/rev2_g16_{1,2}.txt` + `out/rev2h64_g16_{1,2}.txt` (the rev2 batch),
  `out/decide_g16.txt` (decide.py over the four), `artcheck_rev2.txt`, `out/load_rev2.txt`; `oracle_run.txt`,
  `oracle_x86_run.txt` and `rehearse_run.txt` re-run for rev 2; R-11: `out/poshead_g16_{1,2}.txt`, `out/poshead_g16.txt`
  (poshead.py's reading), `artcheck_poshead.txt` (rev 1's are in git history); `cjcount_run.txt` gains
  the `\w{1000}` cells.
- `oracle_run.txt` (cj.h's versions and the mutants), `oracle_x86_run.txt`, `artcheck_b4.txt`, `artcheck_unroll.txt`, `artcheck_heads.txt`, `artcheck_comp.txt`, `artcheck_dtab.txt` (every timed arm
  against the cases), `count_run.txt`, `out/grid_g16_{1,2}.txt`, `out/pass_g16_{1,2}.txt`,
  `out/unroll_g16_{1,2}.txt`, `out/heads_g16_{1,2}.txt` (§2.5's head sweep), `out/comp_g16_{1,2}.txt` (§2.6),
  `out/dtab_g16_{1,2}.txt` (§3.2, MAC table vs range at `\d`), `cjcount_run.txt`, `out/tables.txt`, `out/tables_unroll.txt`.
