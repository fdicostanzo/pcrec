# S5247 — K231: THE MERGED ENCODING CLASS IS THE LAST PART'S, not the
# largest: a file whose last part is ASCII reads `ascii` whatever came before.
#
# Detector: run_findings_tests.sh §16 (analyzer_forms.py), the shard merges in both orders.
SAB_ID="S5247-merge-class-of-last-part"
SAB_FILE="analyze/main.c"
SAB_SUITES="findings"
SAB_DESC="pcrec-analyze --merge takes the last part's encoding class, so data that is not UTF-8 is declared ascii in one order (K231)"
SAB_DOC_FIGURE="findings red on §16. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5247."
SAB_REACH='printf "abcd" > "$REACH_TMP/t" && for k in 1 2; do "$TREE/build/pcrec-analyze" --name r --retrieved d --shard $k/2 "$REACH_TMP/t" > "$REACH_TMP/p$k" || exit 1; done; "$TREE/build/pcrec-analyze" --merge --name r "$REACH_TMP/p1" "$REACH_TMP/p2" | grep -q "^        encoding ascii$" && echo REACH-ANALYZER-MERGE'
SAB_REACH_EXPECT="REACH-ANALYZER-MERGE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (enc > acc[k].encoding) acc[k].encoding = enc;'
SAB_AFTER='            acc[k].encoding = enc;   /* SABOTAGE S5247 */'
