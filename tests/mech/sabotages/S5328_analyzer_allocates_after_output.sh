# S5328 — K250: THE BUNDLE'S HEADER IS PRINTED BEFORE THE LAST ALLOCATION
# (analyze/count.c render_bundle), so a run that fails there leaves part of a
# bundle on stdout.
#
# Detector: run_findings_tests.sh §17 (analyzer_alloc.py), the empty-stdout
# clause on the scan and --merge forms.
SAB_ID="S5328-analyzer-allocates-after-output"
SAB_FILE="analyze/count.c"
SAB_SUITES="findings"
SAB_DESC="pcrec-analyze sorts the code-point rows after printing the bundle's header, so running out of memory leaves a partial bundle (K250)"
SAB_DOC_FIGURE="findings red on §17. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5328."
SAB_REACH='printf "ab" | "$TREE/build/pcrec-analyze" --name r --retrieved d --scan cpfreq | grep -q "^    cpfreq$" && echo REACH-ANALYZER-CPFREQ'
SAB_REACH_EXPECT="REACH-ANALYZER-CPFREQ"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    CpRow *rows = NULL;
    size_t nrows = has_cpfreq ? cp_table_sorted(&bd->blocks[KIND_CPFREQ].cp, &rows) : 0;

    fprintf(out, "analysis %s\n", name);'
SAB_AFTER='    CpRow *rows = NULL;
    fprintf(out, "analysis %s\n", name);   /* SABOTAGE S5328 */
    size_t nrows = has_cpfreq ? cp_table_sorted(&bd->blocks[KIND_CPFREQ].cp, &rows) : 0;'
