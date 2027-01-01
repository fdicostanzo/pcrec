# tests/memfn/timing — R-64's walk-step census tools (opt-in, never run by `make`)

U2' (the walk macro by default, docs/design/memfn/walk_vector.md rev 4.1 §0.4): the two proofs, tokens and machine code, with the FUNC control. U2's own timing and cause tooling stays on lane/memfn-r64u2 (the record of the rejected default); only the two files the census reads came over, unchanged.

- u2time_lib.py — lane u2time's shared readers (population TSV, pattern escapes, the walk in OLD's text, pcrec-bench rows), kept as written (lane/memfn-r64u2 d2f59a339).
- u2time_pop.tsv — lane u2time's committed population, 606 rows (corpus 407, utf8 120, named 9, new 70), kept as written.
- u2p_census.py — the two proofs of §0.4: OLD (deny), NEW (macro), FUNC (NEW plus §0.5 (b), no level), optionally U2NOW (U2's kit at this tree); the verdict lines.
- u2p_census_job.sh — the box-queue job `300-kit-u2pcensus`: the x86 cells (gcc 15.2, clang 21) on the Linux box; `--dry-run`.

U3 (the walk's vector level rows, rev 4.1 §7.2): the KEEP/DELETE timing by docs/dev/lanes/u3time_rule.md, OWED to a window (lane r64u3). They import u2time_lib.py and u2p_census.py.

- u3time_pop.py — writes u3time_pop.tsv: new patterns per stop-set class and window shape, kept where OFF's walk tests the class's set, plus u2time's 9 `named` rows.
- u3time_pop.tsv — the committed population, 391 rows (382 new, 9 named).
- u3time_bundle.py — OFF / Y (the yardstick, deny-at-T) / ON-at-T / FUNC C per row (FUNC with OFF's header), the tokens, the natural, made and short-call texts, per-text counts.
- u3time_census.py — the timed objects (O Y N F P at equal-length paths), Y vs ON (movers) and OFF vs Y machine code, the vectorized and size columns; a CC may carry arguments (`clang -target ..`).
- u3time_drv.c — u2time's driver with the three short-call texts (short15, short63, short255).
- u3time_run.sh — the five-arm timing loop (35 rounds, rotating); a BAD program is listed, the run goes on.
- u3time_ana.py — the rule carried out per level row (U3T_Q16=judge|report); `--conjoin` the windows' lines; `--selftest`.
- u3time_job.sh — the box-queue job `300-kit-u3time` (x86 per target, or `U3T_BOX=mac`); `--dry-run` refuses a DRAFT rule; `--smoke` the job end to end on 2 rows of this checkout.
- run_u3time_smoke.sh — the job's standing selftest: `u3time_job.sh --smoke` bounded by `$TIMEOUT_BIN` (K37); opt-in, its last line the smoke's VERDICT line (review r424, R-7).
- r67time_job.sh / r67time_prep.py / r67time_ptime.py — R-67's night timing, the box-queue job `300-kit-r67time` (rule docs/dev/lanes/r67time_rule.md at c36d60faf; O, O2, N arms; `N_SHA` at the top is set to the hand-back tip); `--dry-run`, `--ready`; the Mac smoke runs by `R67T_*` env.
- r67time_nb_selftest.sh — R-16: the job's fixed not-before (a past value reads ready, a missing or relative one is refused); `r67time_nb_selftest.sh [JOB]`.
- r67_census.py — R-67 U1's census (walk_loop.md §5, §6): the anchor, nulls, the declared shape, clang tokens and machine code (arm64, x86) equal, gcc's movers and fold scan, the five answer arms on the guard-page driver, the plants p92 and p93 (p94 left with R-69's bit test, unit B); last line `R67CENSUS PASS|STOP`.
- r67_gdriver.c — the two-sided guard-page find-all driver the census's answer leg runs (rev 2's gdriver.c).
