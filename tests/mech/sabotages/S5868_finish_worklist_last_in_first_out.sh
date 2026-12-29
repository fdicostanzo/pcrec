# S5868 ([ENG-TDFA] step T1, lane tagt1, 2026-12-29) -- The slot analysis takes the state it queued last: the answer is the same, the work grows with the square of the slots.
# Meant for the 8 to 64 comma fields (tests/captures/finish_pops.py).
SAB_ID="S5868-finish-worklist-last-in-first-out"
SAB_FILE="src/opt/mark_regs.c"
SAB_SUITES="finish"
SAB_DESC='the slot analysis takes the state it queued last: the answer is the same, the work grows with the square of the slots'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5868"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o /dev/null --pattern "^(.*),(.*),(.*)\$" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        const int s = queue[head];\n        head = head == n ? 0 : head + 1;'
SAB_AFTER=$'        tail = tail ? tail - 1 : n;   /* SABOTAGE S5868 */\n        const int s = queue[tail];'
