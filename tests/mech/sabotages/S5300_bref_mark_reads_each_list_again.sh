# S5300 (K223) -- the marked set reads a name's member list at every reference.
SAB_ID='S5300-bref_mark_reads_each_list_again'
SAB_FILE='src/opt/atomic.c'
SAB_SUITES='resource'
SAB_DESC='bref_mark reads a shared member list at every reference: same marks, quadratic; tests/resource Section 1f counts the members read'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5300.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case brmark|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (*c) return;
'
SAB_AFTER='                /* SABOTAGE S5300 */
'
