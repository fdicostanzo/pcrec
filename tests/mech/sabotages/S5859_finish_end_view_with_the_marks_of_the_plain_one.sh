# S5859 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- The end of the text reads the marks of the view before a byte, whose threads came another way (design plant `posview`).
# Meant for `a(?:$()|)` (tests/captures/finish_pops.py).
SAB_ID="S5859-finish-end-view-with-the-marks-of-the-plain-one"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='the end of the text reads the marks of the view before a byte, whose threads came another way (design plant `posview`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5859"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "a(?:\$()|)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='org_view(sc, &n, &sc->vb[end * a + UPC_PLAIN], &vw[V_END]'
SAB_AFTER=$'org_view(sc, &n, &sc->vb[(vw[V_BASE][UPC_PLAIN].accept ? V_BASE : end) * a   /* SABOTAGE S5859 */\n                                 + UPC_PLAIN], &vw[V_END]'
