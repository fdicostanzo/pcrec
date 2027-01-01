# Row `all-writes` of state_code.c's stay_forms[]: the list runs only where a byte stayed. S5906 holds `loop-writes`, the form with a test.
SAB_ID="S6038-state-code-all-writes-without-a-pass"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'where every byte stays, the loop\'s writes run although no byte was there'
SAB_DOC_FIGURE="docs/dev/lanes/onewab_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6038"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)(?1)(b)*\' | grep -F $\'        at = match_end;\' >/dev/null && echo REACH-ALL-WRITES'
SAB_REACH_EXPECT="REACH-ALL-WRITES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    pcrec_sb_printf(b, "    if (at < %s) {\\n        at = %s;\\n", w->m->end, w->m->end);\n'
SAB_AFTER=$'    pcrec_sb_printf(b, "    {\\n        at = %s;\\n", w->m->end);   /* SABOTAGE S6038 */\n'
