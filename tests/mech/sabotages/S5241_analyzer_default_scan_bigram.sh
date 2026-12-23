# S5241 — K230: THE ANALYZER'S DEFAULT SCAN IS WIDENED BACK TO WHAT ITS ONLY
# CONSUMER REFUSES (analyze/main.c): `freq,bigram`, so a run with no --scan
# writes a block the compiler does not load.
#
# Detector: run_findings_tests.sh §16, the two programs joined at their
# defaults.
SAB_ID="S5241-analyzer-default-scan-bigram"
SAB_FILE="analyze/main.c"
SAB_SUITES="findings"
SAB_DESC="pcrec-analyze with no --scan writes a bigram block again, which pcrec --analysis refuses (K230)"
SAB_DOC_FIGURE="findings red on §16. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5241."
SAB_REACH='printf "ab\\n" | "$TREE/build/pcrec-analyze" --name r --retrieved d > "$REACH_TMP/r.rxt" && grep -q "^    freq$" "$REACH_TMP/r.rxt" && echo REACH-ANALYZER-DEFAULT-SCAN'
SAB_REACH_EXPECT="REACH-ANALYZER-DEFAULT-SCAN"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='#define DEFAULT_SCAN "freq"'
SAB_AFTER='#define DEFAULT_SCAN "freq,bigram"   /* SABOTAGE S5241 */'
