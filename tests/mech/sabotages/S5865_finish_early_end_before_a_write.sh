# S5865 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A walk stops early where a step it can still take writes.
# Meant for `(a*)(b*)` (tests/captures/finish_pops.py).
SAB_ID="S5865-finish-early-end-before-a-write"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a walk stops early where a step it can still take writes'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5865"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a*)(b*)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (d->st[s].tr[c] >= 0 && pcrec_dfa_step_op(&d->st[s], c)) settled[s] = MANY;'
SAB_AFTER='if (d->st[s].tr[c] >= 0 && pcrec_dfa_step_op(&d->st[s], c)) settled[s] += 0;   /* SABOTAGE S5865 */'
