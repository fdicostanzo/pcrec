# S5870 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- A pattern with \\G is not declined, though the finish does not know where the search began.
# Meant for a pattern of DECLINED (tests/captures/finish_pops.py).
SAB_ID="S5870-finish-G-not-declined"
SAB_FILE="src/opt/mark_finish.c"
SAB_SUITES="finish"
SAB_DESC='a pattern with \\G is not declined, though the finish does not know where the search began'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5870"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "(a+)(b)?" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_nfa_has_gstart },'
SAB_AFTER='nd_erased },   /* SABOTAGE S5870 */'
