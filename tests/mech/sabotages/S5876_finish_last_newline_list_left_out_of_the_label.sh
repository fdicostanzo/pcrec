# S5876 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- States are merged although their lists over the last newline differ.
# Red on `(c)*(?:a$(\n)|b$\n)` (tests/captures/finish_pops.py).
SAB_ID="S5876-finish-last-newline-list-left-out-of-the-label"
SAB_FILE="src/opt/minimize.c"
SAB_SUITES="finish"
SAB_DESC='states are merged although their lists over the last newline differ'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5876"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(c)*(?:a\$(\\n)|b\$\\n)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const int l = pcrec_dfa_step_op(&d->st[i], c);
            if (at'
SAB_AFTER='            const int l = c == d->ncls ? 0 : pcrec_dfa_step_op(&d->st[i], c);   /* SABOTAGE S5876 */
            if (at'
