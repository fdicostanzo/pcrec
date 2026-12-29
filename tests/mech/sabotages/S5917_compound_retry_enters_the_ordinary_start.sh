# S5917 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A compound's own retry enters the finish at the ordinary start.
# Meant for `(?:^|b)(?:|(\n))$` (tests/captures/finish_pops.py).
SAB_ID="S5917-compound-retry-enters-the-ordinary-start"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a compound\'s own retry enters the finish at the ordinary start'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5917"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:^|b)(?:|(\\\\n))$\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    *first = cx->job->comp_shell ? 1 : 0;\n    *last = pcrec_entry_emitted(cx, PCREC_ENTRY_RETRY) ? 1 : 0;\n'
SAB_AFTER=$'    *first = 0;   /* SABOTAGE S5917 */\n    *last = !cx->job->comp_shell && pcrec_entry_emitted(cx, PCREC_ENTRY_RETRY) ? 1 : 0;\n'
