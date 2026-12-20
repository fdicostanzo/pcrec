# sabfile report

## Summary
scripts/check_sab_after_idents.py no longer flags an AFTER name defined only in the row's own SAB_FILE/SAB_FILE2 (witness: K_RUN in memfn/tests/g2/g2_pctx_gen.c, row S4696). One plan row filed for the arch-vocabulary detector gap.

## Change
- lint_row: a site's names are known if in `known` OR in that site's own file (comments/strings stripped, read once per path via a cache). SRC_DIRS unchanged.
- Header THE RULE paragraph: one sentence added.
- Selftest: two cases (name only in own file: not flagged; same name absent from file: flagged), via an optional per-case known set.
- Added an optional `--root DIR` option (default: the script's own tree) so the lint can read another checkout's tree, used to run S4696 against worktrees/lc1bland2 without editing it.
- Plan row [ARCH-VOCAB-ROWTOKEN] (Backlog): 26 rows were added to tests/memfn/c4_allowlist.tsv in the last 14 days, 23 of them "the sabotage row's" family/REACH token.

## Checks
- `--selftest`: 11 cases, 0 failed.
- Full lint on this tree: 1766 rows, green.
- `--root lc1bland2 --row S4696...`: green.
- make -s test-plan-lint, test-doc-lint: green. test-codegen: green (no make error lines; run_group 23/23).

## STATE AT HANDOFF
Rulings file was empty (no R-n applied). Changes in scripts/ and docs/dev/plan.md only.
OWED: none
