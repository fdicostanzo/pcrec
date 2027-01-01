# Each cell of a list of words' table is the label of the way that holds the class; here it is the way of the class behind it.
# Witness: any word of `^.*(?:error|warning|..)`.
SAB_ID="S6128-state-code-table-cells-one-class-off"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'every cell of a list of words\' table is the cell of the next class'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6128"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLE'
SAB_REACH_EXPECT="REACH-TABLE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        while (i < c->n && !pcrec_code_meet(c->x[i].in, w->m->cls[k])) i++;'
SAB_AFTER=$'        while (i < c->n && !pcrec_code_meet(c->x[i].in, w->m->cls[(k + 1) % w->m->ncls])) i++;   /* SABOTAGE S6128 */'
