# ci1213tri report

## Failing check
`test-doc-lint` (Makefile:1944), step `python3 -I scripts/doc_census.py --check`, in shard 15/18 of CI run 49134197097 on e2b0a8d53 (13 problems).

## Cause
e2b0a8d53 added the `D206 addendum 5` line to docs/dev/decisions.md (line 10415). That is a new marker with no row in docs/dev/doc_index/decisions_owners.tsv, and it shifted every later line by one, so the D208 Addendum 1-6 rows had stale old_line/old_end. The owner table is a committed derivation and was not regenerated in the same change. This is a doc-format slip, not a check defect. Same class as 93638daa2, which fixed the same slip. The D208 addendum commits of the last 14 days (2b104258a..a1f888264) did not trip it, so it is not a repeated allowlist cause. No allowlist or ruling row was added.

## Fix
Regenerated the table with `scripts/doc_census.py --emit` (240 rows; the census_rev column re-stamps every row, as in 93638daa2).

## Validation
`doc_census.py --check` now prints 0 problems, rc=0. `make test-doc-lint` is green locally. Commits 744329a27, ec63202b8 and 013e8419c edit no decisions.md lines (checked via the check on this worktree, which is cut at 013e8419c). The only failure is the one above, so they inherit it and the same fix covers them. Re-check the census after any later decisions.md edit.

## STATE AT HANDOFF
Branch lane/ci1213tri has one commit, the regenerated decisions_owners.tsv plus this report. Not merged and not pushed. Merge it (or re-emit on main) before the next push. Rule for the future: any decisions.md line add or remove needs `--emit` in the same commit.
OWED: none
