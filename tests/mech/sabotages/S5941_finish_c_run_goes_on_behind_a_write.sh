# S5941 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- A run of steps goes on behind one that writes, and that write is lost.
# Meant for `(?:(a)b|b)cab(k*)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5941-finish-c-run-goes-on-behind-a-write"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'a run of steps goes on behind one that writes, and that write is lost'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5941"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:(a)b|b)cab(k*)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'while (n < w->m->nstate && !last.writes && k->plain'
SAB_AFTER=$'while (n < w->m->nstate && /* SABOTAGE S5941 */ k->plain'
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\\n", i, out.tables ? " = 0" : "");\n'
SAB_AFTER2=$'        pcrec_sb_printf(c, "    ptrdiff_t r%d = -1000; (void)r%d;\\n", i, i);   /* SABOTAGE: so that it builds */\n'
