# Each cell of a list of words' table is the label of the way that holds the class; here each is the way of most bytes.
# Witness: any word of `^.*(?:error|warning|..)`.
SAB_ID="S6128-state-code-table-forgets-the-bytes-that-stay"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'every cell of a list of words\' table is the label most bytes go to, so no word is ever found'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6128"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLE'
SAB_REACH_EXPECT="REACH-TABLE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'label(w, c->x[i < c->n ? i : c->most].go.to));'
SAB_AFTER=$'label(w, c->x[c->most].go.to));   /* SABOTAGE S6128 */'
