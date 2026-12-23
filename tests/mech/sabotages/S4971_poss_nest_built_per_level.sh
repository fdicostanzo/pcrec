#!/usr/bin/env bash
# S4971 (lane possquad) -- a quantifier around an ambiguous nest builds the whole nest again instead of taking the answer from the inner one: same verdicts, quadratic work in the depth; tests/resource Section 1i counts it (K206).
SAB_ID='S4971-poss_nest_built_per_level'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='resource'
SAB_DESC='a quantifier around an ambiguous nest builds the whole nest again instead of taking the answer from the inner one: same verdicts, quadratic work in the depth; tests/resource Section 1i counts it (K206)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4971.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case possess '"'"'nested|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!P->hard) {
        uniq    ='
SAB_AFTER='    if (true) {   /* SABOTAGE S4971 */
        uniq    ='
