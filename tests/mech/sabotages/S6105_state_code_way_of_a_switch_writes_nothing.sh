# A way of a `switch` runs its list. Witness `(x+)(?:(a)|(b)|(c))`.
SAB_ID="S6105-state-code-way-of-a-switch-writes-nothing"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_HARNESS_RXTFLAGS="--engine=dfa"
SAB_DESC=$'a way of a `switch` goes on without its writes'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6105"
SAB_REACH=$'"$PCREC" -p rx --features all --engine=dfa -o - --pattern $\'(x+)(?:(a)|(b)|(c))\' | grep -F $\'case 3: r0 = \' >/dev/null && echo REACH-WAY-WRITES'
SAB_REACH_EXPECT="REACH-WAY-WRITES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        write_go_here(w, c->x[i].go, false);'
SAB_AFTER=$'        write_go_here(w, (CodeGo){ c->x[i].go.to, 0 }, false);   /* SABOTAGE S6105 */'
SAB_FILE2="src/gen/emit_finish.c"
SAB_COUNT2=1
SAB_BEFORE2=$'        if (w.used[i]) pcrec_sb_printf(c, "    ptrdiff_t r%d%s;\\n", i, out.tables ? " = 0" : "");\n'
SAB_AFTER2=$'        pcrec_sb_printf(c, "    ptrdiff_t r%d = -1000; (void)r%d;\\n", i, i);   /* SABOTAGE: so that it builds */\n'
