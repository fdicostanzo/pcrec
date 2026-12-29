# S5881 ([ENG-TDFA] step T1, lane tagt1fix, 2026-12-29) -- A state met first at the end of the text gets no steps when a byte can follow it after all.
# Red on `(?:$\n|(a).a)` (tests/captures/finish_pops.py).
SAB_ID="S5881-finish-state-first-met-at-the-end-gets-no-row"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="finish"
SAB_DESC='a state met first at the end of the text gets no steps when a byte can follow it after all'
SAB_DOC_FIGURE="docs/dev/lanes/tagt1fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5881"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=finish-listing --features all -p rx -o - --pattern "(?:\$\\n|(a).a)" 2>&1 | grep -F "finish-listing end" >/dev/null && echo REACH-FINISH'
SAB_REACH_EXPECT="REACH-FINISH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (o->entered[s] >= how) return;'
SAB_AFTER='if (o->entered[s]) return;   /* SABOTAGE S5881 */'
