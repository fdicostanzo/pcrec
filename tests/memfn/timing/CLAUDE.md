# tests/memfn/timing — R-64's walk-step census tools (opt-in, never run by `make`)

U2' (the walk macro by default, docs/design/memfn/walk_vector.md rev 4.1 §0.4): the two proofs, tokens and machine code, with the FUNC control. U2's own timing and cause tooling stays on lane/memfn-r64u2 (the record of the rejected default); only the two files the census reads came over, unchanged.

- u2time_lib.py — lane u2time's shared readers (population TSV, pattern escapes, the walk in OLD's text, pcrec-bench rows), kept as written (lane/memfn-r64u2 d2f59a339).
- u2time_pop.tsv — lane u2time's committed population, 606 rows (corpus 407, utf8 120, named 9, new 70), kept as written.
- u2p_census.py — the two proofs of §0.4: OLD (deny), NEW (macro), FUNC (NEW plus §0.5 (b), no level), optionally U2NOW (U2's kit at this tree); the verdict lines.
- u2p_census_job.sh — the box-queue job `300-kit-u2pcensus`: the x86 cells (gcc 15.2, clang 21) on the Linux box; `--dry-run`.
- r68a_job.sh — R-68 (a)'s timing, the box-queue job `3xx-kit-r68a` (rule docs/dev/lanes/r68time_rule.md rev 3.1, FROZEN at 8243307c3; H W H2 arms; `U_SHA` at the top is the commit that holds r68a_drops.tsv); one queue job a leg (`--leg NAME --not-before ISO`, a FIXED date-time, required, R-6; its own verdict line, the SHARED manifest.txt and its own leg.txt, R-12) and ONE reader (`--read DIR...`, the closing `VERDICT a FACT` line; refuses differing judged sets or manifests); `--drops-x86 OUT.tsv` (Linux) / `--drops-mac OUT.tsv` / `--drops-union X86 MAC OUT` make the ONE committed drop list r68a_drops.tsv (R-9, compile only); `--dry-run`, `--ready`, `--smoke` (the Mac), `--selftest-notbefore`, `--selftest-drops`, `--selftest-leg`, `--selftest-manifest`, `--selftest-selfline` (the U exemption: a tree whose only change from U_SHA is this job's U_SHA line). Built without R-67 by lane r68b.
- r68a_prep.py — its rows, natural texts (NEW stretches, pinned in r68a_texts.sha256), bundle (the arms' C, the made texts, (a)'s `near`) and mark F's sizes; the texts manifest (bytes, source stretches, the log DEVIATION, the overlap check against the earlier lanes' committed code).
- r68a_census.py — the rule's census: kept and dropped rows per leg, the per-stratum refill, the floors, the N census FAILURE, the box drops and their union; `--selftest`.
- r68a_ptime.py — its timer (35 rounds at each of 4 placements, loopmend's driver).
- r68a_ana.py — the rule carried out: result.tsv, slower.tsv, the marks A-F (and each stratum's A-D, printed), VOID, INCOMPLETE, RED, vetoes and the verdict lines; `--selftest`.
- r68a_texts.sha256 — the pinned sha256 of the job's five natural texts.
- r68a_drops.tsv — R-68 (a)'s ONE committed drop list (R-9, R-11): the union of every leg's census drops and the bench drops (id, pattern sha256, reason, legs); the header names its U and pcrec-bench commits; made by `r68a_job.sh --drops-union`, read by every leg.
- r68a_corpus.py — R-68 (a)'s build census over the byte corpus (BASE, NEW, DENY: the deny restores BASE byte for byte) and its answer leg (six guard-page arms, BASE/NEW/DENY x gcc/clang; `R68ACORPUS`, `R68AANSWERS` lines).
- r68a_gdriver.c — the answer leg's two-sided guard-page find-all driver (modes end, start, poison BYTE).
