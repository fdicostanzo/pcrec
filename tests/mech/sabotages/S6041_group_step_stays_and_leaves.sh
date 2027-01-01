# The text may still answer right, the loop having taken the byte: the record check of tests/captures/moving_check.py is what sees it.
SAB_ID="S6041-group-step-stays-and-leaves"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the group step says of a byte that stays that it also takes a way'
SAB_DOC_FIGURE="docs/dev/lanes/onewab_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6041"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(\\\\d+)\' | grep -F $\') at++;\' >/dev/null && echo REACH-LOOP'
SAB_REACH_EXPECT="REACH-LOOP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'            o->stay_writes = list_of(w, r->loop[s]);\n            continue;\n'
SAB_AFTER=$'            o->stay_writes = list_of(w, r->loop[s]);   /* SABOTAGE S6041: no continue */\n'
