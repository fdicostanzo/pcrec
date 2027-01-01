# S5915 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A byte test's intervals run over bytes that take the other step.
# Meant for `(\w+)=(\d+)` (tests/captures/finish_pops.py).
SAB_ID="S5915-finish-c-test-covers-the-other-move"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'a byte test\'s intervals run over bytes that take the other step'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5915"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(\\\\d+)\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        if (has(no, b)) open = false;\n'
SAB_AFTER=$'        if (false && has(no, b)) open = false;   /* SABOTAGE S5915 */\n'
