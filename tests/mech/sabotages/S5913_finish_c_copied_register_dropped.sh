# S5913 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- A register whose value is only copied on counts as unread, and its writes are left out.
# Meant for `(a)?(.)*.` (tests/captures/finish_pops.py).
SAB_ID="S5913-finish-c-copied-register-dropped"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'a register whose value is only copied on counts as unread, and its writes are left out'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5913"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)?(.)*.\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'            if (!w->used[from[k]]) {\n'
SAB_AFTER=$'            if (false && !w->used[from[k]]) {   /* SABOTAGE S5913 */\n'
# The registers are declared with a value, so that what gcc sees is a program and what is red is an answer (r418 M1).
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\\n", i, out.tables ? " = 0" : "");\n'
SAB_AFTER2=$'        pcrec_sb_printf(c, "    ptrdiff_t r%d = -1000; (void)r%d;\\n", i, i);   /* SABOTAGE: so that it builds */\n'
