# r224 verify (coordinator, inline: every CONFIRMED finding is a quote claim or a one-call repro)

## COND-B (CONTRACT-1, SLOT-7, CHECK-1) — HOLDS
`grep -rln -e no-span-vector tests memfn/tests` (review tree): span_vector_identity.py (docstring :60-63: "a DELIVERY
step ..., not a make target"), g1_span_vector.py (LAYERS off / x86-64-v3 only, :49), S3531 (default flags),
simd_bounds.tsv/NOTES.md/cloud_axes_shards.tsv (data/prose), cards.py/c6_rule.md/c6n_rule.md (timing arms).
No make-tier runner compiles `--memfn=no-span-vector` at `-fmemfn-simd=armv8-a`.
## CHECK-2 — HOLDS
`grep -rn no-span-vector-q16 tests memfn/tests --include=*.py --include=*.sh --include=*.c | grep -v comment`: 0 code
lines. memfn_arm.py :237-243: both q16 rows ASSERT_ZERO at off / x86-64-v3 (cannot see V2). Plant V2 kit probe
(coordinator, before briefing): SUBJECT armv8-a+deny vs V2 armv8-a+deny DIFFER.
## CHECK-3 — HOLDS (by design N3)
`gcc-16 -c` of `__builtin_cpu_supports("ssse3")` on the Mac: "implicit declaration of function
'__builtin_cpu_supports'"; memfn/tests/g2/g2_vspan_drv.c:104 calls it.
## CONTRACT-2 — HOLDS
registry.md §6¶8a (the span-vector-q16 row) "(`-fmemfn-simd=armv8-a`, R-48)"; D174 (decisions.md:9974): caller-facing spec prose names
behaviour, never "lane or row ids"; new sentences from 2026-10-22.
## CONTRACT-3 — HOLDS (PARTLY: the string is design §5's verbatim text)
`build/pcrec --list-axes`: all five vrun-* simd rows end "-fmemfn-simd only"; span-vector-q16 ends "as at
-fno-memfn-simd". neon_v.md §5's MF_OPT block is the same text, so the omission is the design's.
## SLOT-1 — HOLDS
`grep -n 'static inline __attribute__' memfn/src/*.c`: window_vform.c:48 (vs_head) and :153 (vs_tbl_b), 2 hits.
## SLOT-2 — HOLDS
vrun.c: `vrun_levels` read only at :355; mfind_render :670 indexes `mfind_simd[d->level]` with no guard;
vrun_render is reached only via the decls at :453/:460 (w16, w32).
## SLOT-3 — HOLDS
gate.c target_classes: NO_<lv> for every level not admitted, else NONE; levels admit per family, so no target
admits all three levels; fields.def:145 "NONE: the target admits every level". No gate row reads target NONE (grep).
## SLOT-4 — HOLDS
New spellings: simd_floor_check.py:235 (dict), libc_census.py:135 (lower()), run_g2_pres.sh:473 (case),
run_targets.sh:364/:388 (test pair).
## CHECK-6 — HOLDS
Makefile:13 `CC := gcc`; :1560 `CC="$(CC)" bash tests/memfn/run_targets.sh`; run_targets.sh:373
`arm_cc_gcc="${CC:-gcc}"; arm_cc_clang=/usr/bin/clang`: on the Mac plain `gcc` is Apple clang.
## CHECK-7 / MEASURE-7 — HOLDS
rows_check.py :783 `lv = sorted({c[1] for c in lines})` (levels from the TSV under check); :400
SIMD_LEVEL_CLASSES keyed by level, q16 -> m1max-p for any row.
## MEASURE-4 — HOLDS (code read; the critic's stub repro not re-run)
scripts/emit_sweep.py: `ok = rc == 0` at :1106, :1117, :1245.
## Not verified (SUSPECTED, no code change proposed now): EMITTED-1, CHECK-4, CHECK-5, MEASURE-1/2/3/5/6/8, SLOT-6, SLOT-9.

VERIFY COMPLETE
