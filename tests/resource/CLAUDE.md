# tests/resource — what compiling a pattern COSTS

Every other suite in this tree asserts something about the LANGUAGE: what a
pattern matches, which diagnostic it draws, which engine it routes to. This one
asserts something about the PROCESS — peak memory, wall and CPU time, and the
manner of failure — because K7 was a bug that no assertion about the language
could see.

## Files

- **run_resource_tests.sh** — the [M4.7b] K7 pin, now TEN sections (this list itself was stale — missing 1b — until [SIZECAP-CPU]; 1c is [K67]'s; 1d is [DFA-MIN-FAST]'s minimization witnesses, 1 s of CPU each, reach proof S3664; 1e is [VLOOKBEHIND] stage 2's two compile-time growth witnesses, review r146, budget `VLBGROW_CPU` default 1 s; 1f is K193/K200's, the subset construction's work as COUNTS from `PCREC_DFA_BUILD_TRACE` and the patterns that must keep their DFA, reach proofs S4827, S4828, S4901-S4903): 0. **[REVW.U** ...

## Env

`PCREC` (default `build/pcrec`), `K7_MEM`, `K7_SECS`, `K7_CPU` (section 1's
own bound; see the script's own header for its current defaults, which have
moved since this paragraph was written and are not re-copied here per this
file's own K35 lesson). `MINFAST_CPU` is section 1d's bound. `SIZECAP_CPU`/
`SIZECAP_SECS` ([SIZECAP-CPU]) were DELETED at [DFA-MIN-FAST] B2: section 1b
uses K7_CPU again (record: NOTES.md). Same revisit-when as D45's budgets: a LEGITIMATE case measured needing
more raises the default with the measurement recorded, never silently.

Maintenance: update this file when files are added/removed or their roles change.

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__resource.md`.
