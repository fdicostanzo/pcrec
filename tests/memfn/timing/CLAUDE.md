# tests/memfn/timing — R-64's walk-step census tools (opt-in, never run by `make`)

U2' (the walk macro by default, docs/design/memfn/walk_vector.md rev 4.1 §0.4): the two proofs, tokens and machine code, with the FUNC control. U2's own timing and cause tooling stays on lane/memfn-r64u2 (the record of the rejected default); only the two files the census reads came over, unchanged.

- u2time_lib.py — lane u2time's shared readers (population TSV, pattern escapes, the walk in OLD's text, pcrec-bench rows), kept as written (lane/memfn-r64u2 d2f59a339).
- u2time_pop.tsv — lane u2time's committed population, 606 rows (corpus 407, utf8 120, named 9, new 70), kept as written.
- u2p_census.py — the two proofs of §0.4: OLD (deny), NEW (macro), FUNC (NEW plus §0.5 (b), no level), optionally U2NOW (U2's kit at this tree); the verdict lines.
- u2p_census_job.sh — the box-queue job `300-kit-u2pcensus`: the x86 cells (gcc 15.2, clang 21) on the Linux box; `--dry-run`.
- r67time_job.sh / r67time_prep.py / r67time_ptime.py — R-67's night timing, the box-queue job `300-kit-r67time` (rule docs/dev/lanes/r67time_rule.md at c36d60faf; O, O2, N arms; `N_SHA` at the top is set to the hand-back tip); `--dry-run`, `--ready`; the Mac smoke runs by `R67T_*` env.
- r67time_nb_selftest.sh — R-16: the job's fixed not-before (a past value reads ready, a missing or relative one is refused); `r67time_nb_selftest.sh [JOB]`.
- r67_census.py — R-67 U1's census (walk_loop.md §5, §6): the anchor, nulls, the declared shape, clang tokens and machine code (arm64, x86) equal, gcc's movers and fold scan, the five answer arms on the guard-page driver, the plants p92-p94; last line `R67CENSUS PASS|STOP`.
- r67_gdriver.c — the two-sided guard-page find-all driver the census's answer leg runs (rev 2's gdriver.c).
- r68a_job.sh — R-68 (a)'s timing, the box-queue job `3xx-kit-r68a` (rule docs/dev/lanes/r68time_rule.md rev 3.1, FROZEN at 8243307c3; H W H2 arms; `U_SHA` at the top is set to the hand-back tip); one queue job a leg (`--leg NAME --not-before ISO`, a FIXED date-time, required, R-6; its own verdict line and manifest) and ONE reader (`--read DIR...`, the closing `VERDICT a FACT` line; refuses differing judged sets, R-8); `--drops-x86 OUT.tsv` (Linux) / `--drops-mac OUT.tsv` / `--drops-union X86 MAC OUT` make the ONE committed drop list r68a_drops.tsv (R-9, compile only; a leg refuses without it or at other emitted bytes); `--dry-run` (each leg's wall estimate, measured on a sample of real cells), `--ready`, `--smoke` (the Mac), `--selftest-notbefore`, `--selftest-drops`.
- r68a_prep.py — its rows, natural texts (NEW stretches, pinned in r68a_texts.sha256), bundle (the arms' C, the made texts, (a)'s `near`) and mark F's sizes; the texts manifest (bytes, source stretches, the log DEVIATION, the overlap check against the earlier lanes' committed code).
- r68a_census.py — the rule's census: kept and dropped rows per leg, the per-stratum refill, the floors, the N census FAILURE; `--selftest`.
- r68a_ptime.py — its timer (r67time_ptime.py's, 35 rounds at each of 4 placements, loopmend's driver).
- r68a_ana.py — the rule carried out: result.tsv, slower.tsv, the marks A-F, VOID, INCOMPLETE, RED, vetoes and the verdict lines; `--selftest`.
- r68a_texts.sha256 — the pinned sha256 of the job's five natural texts.
- r68a_drops.tsv — R-68 (a)'s ONE committed drop list (R-9, R-11): the union of every leg's census drops, the bench drops and R-67's list (id, pattern sha256, reason, legs); the header names its U and pcrec-bench commits; made by `r68a_job.sh --drops-union`, read by every leg.
