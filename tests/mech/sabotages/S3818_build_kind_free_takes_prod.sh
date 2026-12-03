# S3818 -- [GRAPH-FORM] U2c-1 BUILD-KIND-ROW (lane u2c1, 2026-12-03; r155 COST-4): the checker-free build kind's row names the PRODUCT make_state instance, so every checker-free build reaches `make_state_prod` with no product opened.
#
# What it certifies: the r155 invariant (`sc->pr != NULL` in make_state_prod) is REACHED and
# DIAGNOSED (an internal-error refusal), never a NULL dereference. Drilled on lane u2c1's tree:
# `a+b` refuses with "a product build kind reached a build that opened no checker product".
# Detector: the corpus (`harness`): every DFA build refuses.
SAB_ID="S3818-build-kind-free-takes-prod"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_DESC='the checker-free build kind names make_state_prod: every checker-free DFA build reaches the product instance without a product and refuses on its invariant (diagnosed, not a segfault)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3818."
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "a+b" && grep -q "RX_ENGINE \"dfa\"" "$REACH_TMP/o.h" "$REACH_TMP/o.c" && echo REACH-DFA-BUILD'
SAB_REACH_EXPECT='REACH-DFA-BUILD'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { "checker-free",     bk_checker_free, make_state_plain, step_plain,'
SAB_AFTER='    { "checker-free",     bk_checker_free, make_state_prod,  step_plain,   /* SABOTAGE S3818 */'
