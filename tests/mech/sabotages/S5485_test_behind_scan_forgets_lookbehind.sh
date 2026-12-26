# S5485 -- [K262] THE TEST BEHIND THE SCAN FORGETS A RUN THAT BEGINS IN A LOOKBEHIND
# (memfn/src/presence.c, `kit_run_floor`): the test reads from the first start
# the scan leaves, and the needed run may begin before it. Read from the
# start itself the run is missed and a match is answered with no match.
SAB_ID="S5485-test-behind-scan-forgets-lookbehind"
SAB_FILE="memfn/src/presence.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/lookaround/k262_needed_proof.rxt"
SAB_DESC="the pre-check behind the scan reads from the first start the scan leaves and not from where a needed run in a lookbehind can begin, so the run is missed and a match becomes no match"
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "(?<=Zx)([a-z]+)+@\$(?=(\\n))" && grep -q "attempt_position >= 2 ? attempt_position - 2 : 0" "$REACH_TMP/o.c" && echo REACH-K262-LOOKBEHIND-RUN'
SAB_REACH_EXPECT="REACH-K262-LOOKBEHIND-RUN"
SAB_COUNT=1
SAB_BEFORE='    if (omin >= 0) return lo;
    unsigned long long back'
SAB_AFTER='    if (omin >= 0 || 1) return lo;   /* SABOTAGE S5485 */
    unsigned long long back'
