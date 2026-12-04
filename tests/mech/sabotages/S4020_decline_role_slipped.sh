# S4020 -- [CHECKERS] r170 CHECKSNEW-3 (lane u2e2b1fix, 2026-12-04): the `pinned` decline column's ROLE slipped to CDR_NONE (cand_select asks no machine)
#
# Witness: tests/core/ (start_readers_check.py's "decline roles" line, the
# hand-stated EXPECT_ROLE table: `FAIL: decline roles: PCREC_DSITE_PINNED
# CDR_NONE (want CDR_SEL)`). Before r170 this plant was green in every check
# the step carried: `pinned` has no lever decline-set row, and product_check
# asks pcrec_dfa_site_declines on machines directly, never via cand_select.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4020
SAB_ID="S4020-decline-role-slipped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC='the `.decline` role of the run-pinned row set to CDR_NONE: cand_decline_machine returns NULL, so the pinned decline is never asked (R7 role slip)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4020."
SAB_REACH_POP='tests/core/start_readers_check.py|"PCREC_DSITE_PINNED": "CDR_SEL"|1'
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_PINNED, CDR_SEL },'
SAB_AFTER='      .decline = { PCREC_DSITE_PINNED, CDR_NONE },   /* SABOTAGE S4020 */'
