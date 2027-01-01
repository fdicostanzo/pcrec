# S5904 ([ENG-TDFA] step T2, lane tagt2, 2026-12-29) -- The final reading is taken before the writes of a step that ends the walk early (design plant `before`).
# Meant for `(a)??` (tests/captures/finish_pops.py).
SAB_ID="S5904-finish-c-reads-before-the-last-writes"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="moving"
SAB_DESC=$'the final reading is taken before the writes of a step that ends the walk early (design plant `before`)'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5904"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(a)??\' | grep -F "__groups(const" >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    write_list(w, g.writes, before, after);\n    pcrec_sb_printf(w->out->b, "%sgoto'
SAB_AFTER=$'    if (g.to < 0 || ask(w, g.to, &w->next)->nway)   /* SABOTAGE S5904 */\n        write_list(w, g.writes, before, after);\n    pcrec_sb_printf(w->out->b, "%sgoto'
# The registers are declared with a value, so that what gcc sees is a program and what is red is an answer (r418 M1).
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\\n", i, out.tables ? " = 0" : "");\n'
SAB_AFTER2=$'        pcrec_sb_printf(c, "    ptrdiff_t r%d = -1000; (void)r%d;\\n", i, i);   /* SABOTAGE: so that it builds */\n'
