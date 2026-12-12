# docs/design/memfn/neon_v/ — NEON V's probe sources (evidence for ../neon_v.md)

Committed under review r209 C-1 (rev 1's numbers lived only in a lane scratch; one did not reproduce, MEAS-2).
Probes, not checks: never built or run by `make`; every number is MEASURED, directional (Mac M1 Max, gcc-16
16.2 `-O2 -march=armv8-a`, D144 add. 1). Build into a scratch dir under `$PCREC_TMPDIR`, never here. Each
command and its output is quoted in ../neon_v.md §13 (the item number is in brackets below).

REV 1 (lane neonvd): the per-call probe

- `bench.c` — scalar `__body` vs the bitmap / nibble NEON blocks at B 16/32/64, `minv`/`shrn`; regimes pass,
  uniform, fail0, random; `check` mode compares every variant with the scalar body [§13 items 2-3].
- `kern.h` — the probe's two block tests (bitmap `bm_ok`, nibble `nib_ok`) and the two reductions.
- `tables.h` — hex and word bitmaps, nibble tables, membership; written by `gentab.py`.
- `bodies_hex.h`, `bodies_word.h` — pcrec's own `rx_mf1_vs0__body` text lifted by `extract.py` from
  `-fmemfn-simd=armv8-a` artifacts of `[0-9a-f]{n}` / `[0-9A-Za-z_]{n}` [§13 item 1].
- `exh.c` — the exhaustive (set, byte, lane) check of both block tests [§13 item 4].
- `emitted.c`, `one.c` — rev 1's §3.3 text and the probe kernel, for the instruction-stream comparison [§13 item 5].
- `run1.tsv`, `run2_pass.tsv` — rev 1's outputs, as recorded.

REV 2 (lane neonvd2): the re-runs r209 asked for

- `f0.c` — MEAS-2's re-run: every arm wrapped the SAME way (`-DARM_INL=1` all inlined, `=0` all noinline),
  two harness shapes (`-DHARN=1` rev 1's `asm("+r")`, `=2` the critic's `"memory"` clobber); arms: scalar
  `__body`, rev 1 §3.3 text, rev 2 §3.3 text (SOUND-1 hoist), rev 1's bench kernel; K 31 and K 1000 [§13 item 7].
- `f0_run.txt` — its output, 4 builds x 4 regimes, `uptime` before and after.
- `hoist_s.c` — SOUND-1's instruction-shape check: rev 1 vs rev 2 text at K 1000 under `-S` [§13 item 8].
- `drv.c` — the r209 measurement critic's whole-search driver (find-first over 1 MiB, 7 x >= 30 ms, median ns/B),
  kept as the critic wrote it.
- `dig_on.c`, `dig_on.h` — pcrec's `-fmemfn-simd=armv8-a --emit-main` artifact of `\d{32}` (abi 115, review tree
  363235e87; its `PCREC_FEATURE_SET` reads `std1`, the program text is the `--features all` one: r212 C-3): today's
  V-body arm at the scan site.
- `dig_neon.c` — the critic's splice of rev 1's §3.3 text into `dig_on.c` (selector calls `__q`).
- `splice.py DIR` — writes `dig_neon2.c` (rev 2 text), `dig_neonpre.c` (+ the first-byte pre-test) and
  `dig_neonni.c` (`__q` out of line) from `dig_neon.c` [§13 item 9].
- `ws_run.txt`, `ws_run2.txt` — the whole-search outputs [§13 item 9].

REV 2.1 (lane neonvd3): the drills r212 asked for, run BEFORE the rules were written into the note

- `c6n_drill.py [TREE]` — c6n_rule.md's ADDED clauses (TRIGGER, extended RE-TIME, FIRES, POPULATION,
  NARROW-OR-BLOCK, ACCEPTANCE) on constructed outcomes over C6's own functions imported read-only from
  `memfn/tests/span_forms/cards.py`; exit 0 iff every drill reads its stated word [§13 item 10].
- `c6n_drill_run.txt` — its output.
- `n0_drill.sh SCRATCHDIR` — check_targets.sh's arm64 rules with gcc-16: the no-needs compiler control, admission's
  floor cell, needs-suffice at floor + enable(need) and its needs-`""` plant (RED) [§13 item 11].
- `n0_drill_run.txt` — its output.

REV 2.2 (lane neonvd4): r214's re-drills, run BEFORE the changed rules were written

- `c6n_drill.py` — extended: READ (V-body short = UNREAD), the four-arm re-time, the re-read, NARROW-OR-BLOCK
  k range first and without the TRUNCATED prefix, ARM ADOPTION, the spin VOID/REFUSED, drill A on measured numbers;
  then a MUTANT pass (each modelled branch's mutant must turn a row FAIL, or is declared EQUIVALENT) [§13 item 10].
- `n0_drill.sh` — rows (4)-(5): needs-suffice and the name grammar on the GENERATOR-RENDERED text (g2_vspan_gen and
  g2_simd_gen built against the tree's library, rule 5's extraction with instantiation), gcc-16 and Apple clang;
  needs `LIBPCREC` or `TREE/build/libpcrec.a` [§13 item 11].
- `n4ws/` — the r214 n4 critic's whole-search instruments in C6's own regimes, kept as the critic wrote them:
  `drvall.c`, `subj.py`, `splice_n4.py`, outputs `run1.txt`, `run2.txt` [§13 item 12].

N0 BUILD (lane neonn0): the rules re-run against the BUILT check

- `n0_built_drill.sh SCRATCHDIR` — §8.4 rules 1-3 and 4-5 on memfn/tests/check_targets.sh itself (planted copies of
  the check or its tables; a prototype arm64 q16 row with N2's §3.3 helpers spliced into g2_vspan_gen's real armv8-a
  text via G2_TEXT_DIR; the x86 cells by Apple clang -target x86_64): each plant RED, the tree GREEN; Mac only.
