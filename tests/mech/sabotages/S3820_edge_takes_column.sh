# S3820 -- [CHECKERS] U2c-1 CAND-NAMED-WALKER (lane u2c1, 2026-12-03; r147 FIT-6): AXIS H's `scan-edge` row says false in its `takes` column, the column that replaced the by-name lookup `dfa_edge_taken` made, so no state is read as taking its scan edge.
#
# Detector: tests/codegen/run_scan_edge_census.sh (scanedge). Drilled on lane u2c1's tree:
# 22 checks failed ("expected 1 scan edge(s) on the forward machine, found 0").
SAB_ID="S3820-edge-takes-column"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="scanedge"
SAB_DESC='AXIS H'\''s scan-edge row says false in its takes column: dfa_edge_taken reads no state as taking its edge, so the emitted scan loops and the entry dispatch lose every edge the pass annotated'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3820."
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern "\\b\\w+\\b" && grep -q "scan-edge" "$REACH_TMP/o.h" "$REACH_TMP/o.c" && echo REACH-SCAN-EDGE'
SAB_REACH_EXPECT='REACH-SCAN-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { { "scan-edge",  PCREC_NO_SCAN_EDGE, edge_applies, NULL }, true  },'
SAB_AFTER='    { { "scan-edge",  PCREC_NO_SCAN_EDGE, edge_applies, NULL }, false }, /* SABOTAGE S3820 */'
