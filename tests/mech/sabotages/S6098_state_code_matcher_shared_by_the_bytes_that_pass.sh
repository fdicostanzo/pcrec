# One kit matcher serves every place that gives the kit equal INTERVALS. They hold bytes that cannot come at one place and can at
# another, so the same bytes that must pass are not enough. Witness: the mixed set of walker_ends.rxt on "x2b4".
SAB_ID="S6098-state-code-matcher-shared-by-the-bytes-that-pass"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_HARNESS_RXTFLAGS="--tune=-2"
SAB_DESC=$'one matcher serves two places that have only the bytes that must pass in common'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6098"
SAB_REACH=$'"$PCREC" -p rx --features all --tune=-2 -o - --pattern $\'^(?:[acegikm]+1|[bdfhjln]+2)\' | grep -F $\'rx__walk_set1\' >/dev/null && echo REACH-SECOND-MATCHER'
SAB_REACH_EXPECT="REACH-SECOND-MATCHER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (t == CLS_TEST_KIT)\n        return pcrec_clskit_read(a, t, CLST_BYTE256, kit_matcher(w, iv, n, &ch.kit), byte);'
SAB_AFTER=$'    if (t == CLS_TEST_KIT) {   /* SABOTAGE S6098: the key is `yes` alone */\n        uint8_t out[32];\n        for (int i = 0; i < 32; i++) out[i] = (uint8_t)~yes[i];\n        return pcrec_clskit_read(a, t, CLST_BYTE256, kit_matcher(w, rest, n ? intervals(yes, out, rest) : 0, &ch.kit), byte);\n    }'
