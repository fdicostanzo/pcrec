# S5874 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- A finish is offered to the machine memo, which copies no operation lists: the compile must stop (r416 F1).
# Red on `(a*)(b*)` (tests/captures/finish_pops.py).
SAB_ID="S5874-finish-offered-to-the-memo"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="finish"
SAB_DESC='a finish is offered to the machine memo, which copies no operation lists: the compile must stop (r416 F1)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5874"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(a*)(b*)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=2
SAB_BEFORE='"the VM, which writes every group", false };'
SAB_AFTER='"the VM, which writes every group", true };   /* SABOTAGE S5874 */'
