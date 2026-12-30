# S5931 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- No two sets of slots share a register.
# Meant for `^(.*),(.*),(.*)$` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5931-finish-a-register-for-every-set"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC=$'no two sets of slots share a register'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5931"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'^(.*),(.*),(.*)$\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        int c = 0;\n        while (used[c] == x) c++;\n'
SAB_AFTER=$'        int c = g->r->nreg;   /* SABOTAGE S5931 */\n'
