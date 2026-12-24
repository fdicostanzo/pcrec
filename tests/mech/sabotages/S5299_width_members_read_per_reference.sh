# S5299 (K223) -- the lookbehind width walk reads a name's members at every reference.
SAB_ID='S5299-width_members_read_per_reference'
SAB_FILE='src/opt/mrl.c'
SAB_SUITES='resource'
SAB_DESC='wm_bref reads every member of a name at every reference to it: same answers, quadratic; tests/resource Section 1f counts the members read'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5299.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case lbreads|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (kept) return *kept;
'
SAB_AFTER='        (void)kept;   /* SABOTAGE S5299 */
'
