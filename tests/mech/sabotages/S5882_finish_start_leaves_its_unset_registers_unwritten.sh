# S5882 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- A start does not write unset to the registers its state holds.
# Red on `(a)??` (tests/captures/finish_pops.py).
SAB_ID="S5882-finish-start-leaves-its-unset-registers-unwritten"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a start does not write unset to the registers its state holds'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5882"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(a)??" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            memcpy(op + PCREC_MO_CELLS * n++, o, sizeof o);'
SAB_AFTER='            if (e->from < 0 && o[1] == PCREC_MO_CONST) continue;   /* SABOTAGE S5882 */
            memcpy(op + PCREC_MO_CELLS * n++, o, sizeof o);'
