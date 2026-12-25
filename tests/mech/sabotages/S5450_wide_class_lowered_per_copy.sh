# S5450 (K260) -- every copy of a wide class is lowered to a byte tree of its own.
SAB_ID='S5450-wide_class_lowered_per_copy'
SAB_FILE='src/opt/lower_enc.c'
SAB_SUITES='resource'
SAB_DESC='the lowering never finds a tree it already made: the same artifact, and about 1 MB of heap a copy of [\p{L}]; tests/resource Section 1f counts the bytes'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5450.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^    heap_case |2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (known) return wclass_of(lc, a, known);'
SAB_AFTER='    if (known && !lc) return wclass_of(lc, a, known);   /* SABOTAGE S5450 */'
