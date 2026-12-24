# S5250 — K231's CLASS: A POINTER KEPT PAST THE LIFE OF WHAT IT NAMES.
# The bundle's shard text points into a block that has ended when it is printed.
# The plain binary may well print the right bytes.
#
# Detector: run_findings_tests.sh §16 (analyzer_forms.py), the sanitized run beside every analyzer run.
SAB_ID="S5250-dead-stack-text"
SAB_FILE="analyze/main.c"
SAB_SUITES="findings"
SAB_DESC="pcrec-analyze --shard prints its K/N from a stack buffer whose scope has ended (K231's class)"
SAB_DOC_FIGURE="findings red on §16. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5250."
SAB_REACH='printf "abcd" > "$REACH_TMP/t" && "$TREE/build/pcrec-analyze" --name r --retrieved d --shard 1/2 "$REACH_TMP/t" | grep -q "^        analyzer " && echo REACH-ANALYZER-SHARD'
SAB_REACH_EXPECT="REACH-ANALYZER-SHARD"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (has_shard) bd.shard = shard_text;'
SAB_AFTER='    if (has_shard) {   /* SABOTAGE S5250 */
        char dead[48];
        memcpy(dead, shard_text, sizeof(dead));
        bd.shard = dead;
    }'
