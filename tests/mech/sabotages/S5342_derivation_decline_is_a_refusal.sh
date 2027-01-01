# S5342 -- [K235] a derivation that does not apply is a refusal and not a decline, so every pattern it does not apply to is refused.
# Witness: tests/compound/check_declines.py (`(?m)^a|b$` recorded refused) and group k184.
SAB_ID="S5342-derivation-decline-is-a-refusal"
SAB_FILE="src/opt/derive.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:declines,k184"
SAB_DESC='a derivation that does not apply is a refusal and not a decline, so every pattern it does not apply to is refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5342."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|^python3 "\$SCRIPT_DIR/check_declines\.py"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_ctx_decline(cx, 0, "compound part: the derivation declines'
SAB_AFTER='pcrec_ctx_fail(cx, 0, "compound part: the derivation declines'
