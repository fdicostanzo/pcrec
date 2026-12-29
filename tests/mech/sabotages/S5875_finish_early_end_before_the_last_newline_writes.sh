# S5875 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- A walk stops early although the step over the last newline still writes.
# Red on `(?:a$(\n))??` (tests/captures/finish_pops.py).
SAB_ID="S5875-finish-early-end-before-the-last-newline-writes"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a walk stops early although the step over the last newline still writes'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5875"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:a\$(\\n))??" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (int c = 0; c < ncell; c++)
            if (d->st[s].tr[c] >= 0 && pcrec_dfa_step_op('
SAB_AFTER='        for (int c = 0; c < d->ncls; c++)   /* SABOTAGE S5875 */
            if (d->st[s].tr[c] >= 0 && pcrec_dfa_step_op('
