# Condition 2: no end may be due before a byte that stays. Witness `^\w+\B`.
SAB_ID="S6091-walker-loops-over-a-due-end"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker loops over bytes before each of which a match ends'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6091"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^\\\\w+\\\\B\' | grep -F $\'last = at - 1;\' >/dev/null && echo REACH-DUE'
SAB_REACH_EXPECT="REACH-DUE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'pcrec_dfa_stays(w->d, s, c) && !due;'
SAB_AFTER=$'pcrec_dfa_stays(w->d, s, c) && (!due || due);   /* SABOTAGE S6091 */'
SAB_FILE2="src/gen/emit_dfa.c"
SAB_COUNT2=1
SAB_BEFORE2=$'               "        (void)subject; (void)end;\\n");'
SAB_AFTER2=$'               "        (void)subject; (void)end; (void)at;\\n");   /* SABOTAGE: so that it builds */'
