# S5248 — K230: A MERGED BUNDLE CARRIES NO sha256, which the compiler
# requires of every data block that was not written by hand.
#
# Detector: run_findings_tests.sh §16 (analyzer_forms.py), every merge row, fed to the compiler.
SAB_ID="S5248-merge-without-digest"
SAB_FILE="analyze/main.c"
SAB_SUITES="findings"
SAB_DESC="pcrec-analyze --merge writes a bundle without sha256, rc 0, which pcrec --analysis refuses (K230)"
SAB_DOC_FIGURE="findings red on §16. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5248."
SAB_REACH='printf "abcd" > "$REACH_TMP/t" && for k in 1 2; do "$TREE/build/pcrec-analyze" --name r --retrieved d --shard $k/2 "$REACH_TMP/t" > "$REACH_TMP/p$k" || exit 1; done; "$TREE/build/pcrec-analyze" --merge --name r "$REACH_TMP/p1" "$REACH_TMP/p2" | grep -q "^        encoding ascii$" && echo REACH-ANALYZER-MERGE'
SAB_REACH_EXPECT="REACH-ANALYZER-MERGE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        b->have_sha256 = 1;
        memcpy(b->sha256_val, file_sha256, sizeof(file_sha256));'
SAB_AFTER='        b->have_sha256 = 0;   /* SABOTAGE S5248 */
        memcpy(b->sha256_val, file_sha256, sizeof(file_sha256));'
