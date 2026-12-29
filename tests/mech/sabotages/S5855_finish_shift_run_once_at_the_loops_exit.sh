# S5855 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A loop takes a list that reads a register it writes, and runs it once at the exit (design plant `shift`).
# Meant for `(a)?(.)*.` (tests/captures/finish_pops.py).
SAB_ID="S5855-finish-shift-run-once-at-the-loops-exit"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='a loop takes a list that reads a register it writes, and runs it once at the exit (design plant `shift`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5855"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(a)?(.)*." 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (!r->shift[l] && sum[l] > most)'
SAB_AFTER='if (sum[l] > most)   /* SABOTAGE S5855 */'
