# Witness `\Ga|^b` from a later start.
SAB_ID="S6095-walker-start-at-search-from-left-out"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker starts at search_from as at any later place, and \\G never holds there'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6095"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'\\\\Ga|(?m)^b\' | grep -F $\'if (at == search_from) \' >/dev/null && echo REACH-FROM'
SAB_REACH_EXPECT="REACH-FROM"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'if (one != CAND_ONE_ZERO && gseed) {'
SAB_AFTER=$'if (one != CAND_ONE_ZERO && gseed && !cx) {   /* SABOTAGE S6095 */'
SAB_FILE2="src/gen/emit_dfa.c"
SAB_COUNT2=1
SAB_BEFORE2=$'               "        (void)subject; (void)end;\\n");'
SAB_AFTER2=$'               "        (void)subject; (void)end; (void)at;\\n");   /* SABOTAGE: so that it builds */'
