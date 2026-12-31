# S6024 ([ENG-TDFA] U4d-iv, lane capu4d7; D257, TEMPORARY: goes with the row it guards) -- the pattern without groups keeps the forward scan too.
# Detector: tests/captures/run_split.sh (the group-free twin of a kept scan then takes no window search, so the count of kept scans falls below its floor).
SAB_ID="S6024-kept-scan-without-groups"
SAB_FILE="src/gen/known.c"
SAB_SUITES="vmfree"
SAB_DESC='the pattern without groups keeps the forward scan too'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6024."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "([abc])[cde]" | grep "^#define RX_DFA_SCAN \"unanchored\"" >/dev/null && echo REACH-KEPT; "$PCREC" --features all -p rx -o - --pattern "[abc][cde]" | grep "^#define RX_DFA_SCAN \"cover\"" >/dev/null && echo REACH-GROUPLESS'
SAB_REACH_EXPECT="REACH-KEPT
REACH-GROUPLESS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!pcrec_fit_split(&st->cx->job->fit)) return true;
    for (int d'
SAB_AFTER='    for (int d'
