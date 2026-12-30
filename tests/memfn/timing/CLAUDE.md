# tests/memfn/timing — R-64's walk-step census tools (opt-in, never run by `make`)

U2' (the walk macro by default, docs/design/memfn/walk_vector.md rev 4.1 §0.4): the two proofs, tokens and machine code, with the FUNC control. U2's own timing and cause tooling stays on lane/memfn-r64u2 (the record of the rejected default); only the two files the census reads came over, unchanged.

- u2time_lib.py — lane u2time's shared readers (population TSV, pattern escapes, the walk in OLD's text, pcrec-bench rows), kept as written (lane/memfn-r64u2 d2f59a339).
- u2time_pop.tsv — lane u2time's committed population, 606 rows (corpus 407, utf8 120, named 9, new 70), kept as written.
- u2p_census.py — the two proofs of §0.4: OLD (deny), NEW (macro), FUNC (NEW plus §0.5 (b), no level), optionally U2NOW (U2's kit at this tree); the verdict lines.
- u2p_census_job.sh — the box-queue job `300-kit-u2pcensus`: the x86 cells (gcc 15.2, clang 21) on the Linux box; `--dry-run`.
