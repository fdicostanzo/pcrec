# S5501 -- [caret U-A2] a first run that ended keeps what it held.
#
# WHAT IT BREAKS. The heap of the ended run's last attempt is stranded.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 2b (tests/core/alloc_check.c W12: heap left live).
SAB_ID="S5501-ended-run-keeps-its-job"
SAB_FILE="src/core/compile.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:alloc"
SAB_DESC='a first run that ended keeps what it held'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5501."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    run->end = RUN_ONE_PASS_OVER;
    job_cleanup(cx);
'
SAB_AFTER='    run->end = RUN_ONE_PASS_OVER;   /* SABOTAGE S5501 */
'
