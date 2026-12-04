# S3953 -- [CHECKERS] r164 R-8 (lane u2efix, 2026-12-04): `--list-axes` lists the test-only lever's spelling WITHOUT its `harness-only:` mark, so the public listing advertises a spelling build/pcrec refuses
#
# [r165 R-8] SAB_REACH_POP aims at the witness itself (its case text or runner line), never a message or comment.
# Witness: tests/registry/ (axes_registry_check.sh runs every dumped cli_flag against build/pcrec: `--harness=product`
# is refused there; before r164 R-8 a row with no deny/force macro was not run at all).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3953
SAB_ID="S3953-lever-listed-unmarked"
SAB_FILE="src/dump/axes_dump.c"
SAB_SUITES="registry"
SAB_DESC='--list-axes lists the test-only lever without its harness-only: mark (r164 R-8)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3953."
SAB_REACH_POP='tests/registry/axes_registry_check.sh|^ +harness-only:\*\)|1'
SAB_COUNT=1
SAB_BEFORE='                snprintf(lever, sizeof lever, "harness-only:%s", pcrec_look_rows[i].lever);'
SAB_AFTER='                snprintf(lever, sizeof lever, "%s", pcrec_look_rows[i].lever);   /* SABOTAGE S3953 */'
