# S6023 ([ENG-TDFA] U4d-iv, lane capu4d7; D257, TEMPORARY: goes with the row it guards) -- a place with two byte values no longer counts as one the window search can look for.
# Detector: tests/captures/run_split.sh (its text part asks libpcre2 how many byte values each place admits, and holds the scan to the answer).
SAB_ID="S6023-kept-scan-edge-at-one"
SAB_FILE="src/gen/known.c"
SAB_SUITES="vmfree"
SAB_DESC='a place with two byte values no longer counts as one the window search can look for'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6023."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "([abc])[cde]" | grep "^#define RX_DFA_SCAN \"unanchored\"" >/dev/null && echo REACH-KEPT'
SAB_REACH_EXPECT="REACH-KEPT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='enum { NARROW_PLACE_BYTES = 2 };'
SAB_AFTER='enum { NARROW_PLACE_BYTES = 1 };   /* SABOTAGE S6023 */'
