# S3953 -- [CHECKERS] r164 R-8 (lane u2efix, 2026-12-04): `--list-axes` lists the test-only lever's spelling WITHOUT its `harness-only:` mark, so the public listing advertises a spelling build/pcrec refuses
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness: tests/registry/ (axes_registry_check.sh runs every dumped cli_flag against build/pcrec: `--harness=product`
# is refused there; before r164 R-8 a row with no deny/force macro was not run at all).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3953
SAB_ID="S3953-lever-listed-unmarked"
SAB_FILE="src/dump/axes_dump.c"
SAB_SUITES="axesreg"
SAB_DESC='--list-axes lists the test-only lever without its harness-only: mark (r164 R-8)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3953."
SAB_REACH_POP='tests/registry/axes_registry_check.sh|^ +harness-only:\*\)|1'
SAB_COUNT=1
SAB_BEFORE='                snprintf(lever, sizeof lever, "harness-only:--harness=%s",'
SAB_AFTER='                snprintf(lever, sizeof lever, "--harness=%s",   /* SABOTAGE S3953 */'
# re-anchored by u2e2b1 (U2e-2 R3, 2026-12-04): the lever table's readers
