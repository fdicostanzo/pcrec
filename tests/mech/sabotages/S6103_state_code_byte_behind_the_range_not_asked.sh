# Where a match ends by the byte that follows, that byte is asked. Witness `(?:(a+)\b|(a+))`.
SAB_ID="S6103-state-code-byte-behind-the-range-not-asked"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_HARNESS_RXTFLAGS="--engine=dfa"
SAB_DESC=$'the walk that finds groups does not ask the byte behind the match'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6103"
SAB_REACH=$'"$PCREC" -p rx --features all --engine=dfa -o - --pattern $\'(?:(a+)\\\\b|(a+))\' | grep -F $\'if (at == subject_length) \' >/dev/null && echo REACH-BEHIND'
SAB_REACH_EXPECT="REACH-BEHIND"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (s->nend_way) write_ways(w, s->end_way, s->nend_way, "at", false, ind);\n    else             write_go(w, s->end, false, ind);'
SAB_AFTER=$'    write_go(w, s->nend_way ? s->end_way->go : s->end, false, ind);   /* SABOTAGE S6103 */'
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\\n", i, out.tables ? " = 0" : "");\n'
SAB_AFTER2=$'        pcrec_sb_printf(c, "    ptrdiff_t r%d = -1000; (void)r%d;\\n", i, i);   /* SABOTAGE: so that it builds */\n'
