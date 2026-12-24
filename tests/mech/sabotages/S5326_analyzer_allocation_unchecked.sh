# S5326 — K250: THE ANALYZER'S ALLOCATOR HANDS BACK A FAILED ALLOCATION
# (analyze/count.c `checked` no longer asks).
#
# Detector: run_findings_tests.sh §17 (analyzer_alloc.py): the run dies by
# signal where it must say "out of memory" with rc 2.
SAB_ID="S5326-analyzer-allocation-unchecked"
SAB_FILE="analyze/count.c"
SAB_SUITES="findings"
SAB_DESC="pcrec-analyze's allocator does not ask whether an allocation failed, so a run out of memory dies by signal (K250)"
SAB_DOC_FIGURE="findings red on §17. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5326."
SAB_REACH='printf "ab" | "$TREE/build/pcrec-analyze" --digest-only | grep -q "^bytes 2$" && echo REACH-ANALYZER-ALLOC'
SAB_REACH_EXPECT="REACH-ANALYZER-ALLOC"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!p) out_of_memory();'
SAB_AFTER='    /* SABOTAGE S5326 */'
