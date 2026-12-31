# S6012 -- a pattern whose machines admit no match keeps its VM, because the row that takes it is gone.
SAB_ID="S6012-empty-row-deleted"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="dfastamps"
SAB_DESC='a pattern whose machines admit no match keeps its VM, because the row that takes it is gone'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6012."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(a)\b(b)" | grep "^#define RX_DFA_SCAN \"empty\"" >/dev/null && echo REACH-NEVER-MATCHES'
SAB_REACH_EXPECT="REACH-NEVER-MATCHES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { "empty",            FE_BOTH,   fin_empty,'
SAB_AFTER='    { "empty",            0,         fin_empty,   /* SABOTAGE S6012 */'
