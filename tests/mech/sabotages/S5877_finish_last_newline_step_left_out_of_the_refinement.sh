# S5877 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- The refinement does not follow the step over the last newline.
# Red on `(?:(?:b$\n|(?s:.)|(a)$))??a$\n` (tests/captures/finish_pops.py).
SAB_ID="S5877-finish-last-newline-step-left-out-of-the-refinement"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="finish"
SAB_DESC='the refinement does not follow the step over the last newline'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5877"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:(?:b\$\\n|(?s:.)|(a)\$))??a\$\\n" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='for (int cl = 0; cl < ncell; cl++)
            if (s->tr[cl] >= 0) {'
SAB_AFTER='for (int cl = 0; cl < d->ncls; cl++)   /* SABOTAGE S5877 */
            if (s->tr[cl] >= 0) {'
