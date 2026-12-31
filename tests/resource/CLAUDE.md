# tests/resource — what compiling a pattern COSTS

Every other suite in this tree asserts something about the LANGUAGE: what a
pattern matches, which diagnostic it draws, which engine it routes to. This one
asserts something about the PROCESS — peak memory, wall and CPU time, and the
manner of failure — because K7 was a bug that no assertion about the language
could see.

## Files

- **altnf_bucket.c** — prints 1g's `bucket` witness: classes built to share one bucket of a hash table.
- **heap_peak.c** — 1f's driver: the most heap one compile holds at once, in bytes (K260).
- **mf_begin_work.c** — 1f's driver: the strcmp calls one kit `mf_art_begin` makes over N measured rows (K223, R-61).
- **strstr_work.c** — 1f's driver: the bytes one compile hands to `strstr` and `strlen` (K158).
- **run_resource_tests.sh** — the [M4.7b] K7 pin, now THIRTEEN sections (this list itself was stale — missing 1b — until [SIZECAP-CPU]; 1c is [K67]'s; 1d is [DFA-MIN-FAST]'s minimization witnesses, 1 s of CPU each, reach proof S3664; 1e is [VLOOKBEHIND] stage 2's two compile-time growth witnesses, review r146, budget `VLBGROW_CPU` default 1 s; 1f counts the work four walks do and the intervals the code-point set builders compare, no clock, reach proofs S4821/S3505/S4881, S4882, S4889-S4891, and the names, files and shared member lists of K215, K216 and K220, S5111-S5121, and the closure walk of the call graph, K219: S5126-S5129, S5132, S5133, S5171-S5178, S5180, and the finished VM text read once and a cycle's widths, K158/K164: S5383-S5386, S5397, S5398; 1g is K197/K198's, the alternation owner's memory, CPU and work limit, budgets `ALTNF_CPU` default 4 s and `ALTNF_MEM` default 320 MB, sabotage S4813-S4817, S4793, S4852-S4856, S4897-S4899, and the counts of K203: S4934, S4981-S4984, and of K211: S5022, S5023, S5028; 1h is K193/K200's, the subset construction's work as COUNTS from `PCREC_DFA_BUILD_TRACE` and the patterns that must keep their DFA, reach proofs S4827, S4828, S4901-S4903; 1i counts the possessify pass's steps, no clock, K206/K210, sabotage S4971, S4977, S4978, S5033-S5036, S5039, S5040; 1j counts the class kit's steps, K212: S5026, S5027; 1k compares the closure steps of a one-pass `^` search that gives up with the compile that ships, K271: S5774, S5776): 0. **[REVW.U** ...

## Env

`RESOURCE_ONLY="clskit walk"` runs those groups alone (`GROUPS_ALL` in the script; each was run alone and the passes sum to the whole run's); an unknown name or no check run fails. A helper one group takes from another stays outside both guards. `PCREC_WALK_TRACE` (read by the compiler; sections 1f, 1g and 1h set it to 1; unset or `0` prints nothing). `PCREC` (default `build/pcrec`), `K7_MEM`, `K7_SECS`, `K7_CPU` (section 1's
own bound; see the script's own header for its current defaults, which have
moved since this paragraph was written and are not re-copied here per this
file's own K35 lesson). `MINFAST_CPU` is section 1d's bound. `SIZECAP_CPU`/
`SIZECAP_SECS` ([SIZECAP-CPU]) were DELETED at [DFA-MIN-FAST] B2: section 1b
uses K7_CPU again (record: NOTES.md). Same revisit-when as D45's budgets: a LEGITIMATE case measured needing
more raises the default with the measurement recorded, never silently.

Maintenance: update this file when files are added/removed or their roles change.

History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__resource.md`.
