# S5929 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- A register that only a retry needs counts as unread.
# Meant for `(?:|(a+)b*)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5929-finish-c-register-of-the-retry-dropped"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a register that only a retry needs counts as unread'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5929"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:|(a+)b*)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    for (int f = first; f <= last; f++)\n'
SAB_AFTER=$'    for (int f = first; f <= first; f++)   /* SABOTAGE S5929 */\n'
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\\n", i, out.tables ? " = 0" : "");\n'
SAB_AFTER2=$'        pcrec_sb_printf(c, "    ptrdiff_t r%d = -1000; (void)r%d;\\n", i, i);   /* SABOTAGE: so that it builds */\n'
