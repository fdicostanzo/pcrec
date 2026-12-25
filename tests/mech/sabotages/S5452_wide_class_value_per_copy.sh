# S5452 (K260) -- the necessary-run walk folds a shared byte tree again for every class that has it.
SAB_ID='S5452-wide_class_value_per_copy'
SAB_FILE='src/facts/req.c'
SAB_SUITES='resource'
SAB_DESC='rb_wide_val forgets what it folded: the same facts, and about 240 KB of heap a copy of [\p{L}]; tests/resource Section 1f counts the bytes'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5452.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^    heap_case |2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!*c) {
        RbVal *v = *c ='
SAB_AFTER='    if (c) {   /* SABOTAGE S5452 */
        RbVal *v = *c ='
