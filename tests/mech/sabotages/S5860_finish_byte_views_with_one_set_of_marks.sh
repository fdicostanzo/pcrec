# S5860 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- The views by the next byte share the marks of the plain one where all accept (design plant `atomview`).
# Meant for `a(?:\b()|)` (tests/captures/finish_pops.py).
SAB_ID="S5860-finish-byte-views-with-one-set-of-marks"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='the views by the next byte share the marks of the plain one where all accept (design plant `atomview`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5860"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "a(?:\\b()|)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='org_view(sc, &n, &sc->vb[V_BASE * a + u], &vw[V_BASE][u], true);'
SAB_AFTER=$'org_view(sc, &n, &sc->vb[V_BASE * a + (view_same(&vw[V_BASE][u], &vw[V_BASE][UPC_PLAIN])   /* SABOTAGE S5860 */\n                                            ? UPC_PLAIN : u)], &vw[V_BASE][u], true);'
