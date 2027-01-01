# A match can end before the text does: the last newline is the text's. Witness `(?:(a)$|(a))(\n|b)`.
SAB_ID="S6104-state-code-one-name-for-two-ends"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_HARNESS_RXTFLAGS="--engine=dfa"
SAB_DESC=$'the last byte of the match is taken for the last of the text'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6104"
SAB_REACH=$'"$PCREC" -p rx --features all --engine=dfa -o - --pattern $\'(?:(a)$|(a))(\\\\n|b)\' | grep -F $\'if (at + 1 == subject_length && \' >/dev/null && echo REACH-LAST-NEWLINE'
SAB_REACH_EXPECT="REACH-LAST-NEWLINE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'"at + 1 == %s && subject[at] == \'\\\\n\'",\n                          w->m->text_end);'
SAB_AFTER=$'"at + 1 == %s && subject[at] == \'\\\\n\'",\n                          w->m->end);   /* SABOTAGE S6104 */'
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\\n", i, out.tables ? " = 0" : "");\n'
SAB_AFTER2=$'        pcrec_sb_printf(c, "    ptrdiff_t r%d = -1000; (void)r%d;\\n", i, i);   /* SABOTAGE: so that it builds */\n'
