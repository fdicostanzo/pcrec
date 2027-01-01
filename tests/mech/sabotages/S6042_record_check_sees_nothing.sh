# A check that walks no state is red: moving_check.py counts them, state_code_check.c needs its broken records refused.
SAB_ID="S6042-record-check-sees-nothing"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core moving"
SAB_DESC=$'the lever no longer reaches the record check, and nothing is checked'
SAB_DOC_FIGURE="docs/dev/lanes/onewab_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6042"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(\\\\w+)=(\\\\d+)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-GROUPS'
SAB_REACH_EXPECT="REACH-GROUPS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    w->checked = pcrec_harness_lever_on(pcrec_harness_of(m->cx), LEVER_STATE_RECORDS);\n'
SAB_AFTER=$'    w->checked = false;   /* SABOTAGE S6042 */\n'
