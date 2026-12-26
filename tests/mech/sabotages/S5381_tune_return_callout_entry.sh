# S5381 -- [K244] the entry that takes callout declarations makes one run only (r347 F3).
SAB_ID="S5381-tune-return-callout-entry"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a pattern given with --callout is refused at a position where the same pattern without it ships'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5381."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return compile_fitted(pattern, opt, out, err, NULL, NULL, NULL, NULL, NULL,
                          in, NULL);'
SAB_AFTER='    CompileRun one = { .notes_said = false, .end = RUN_REFUSED };   /* SABOTAGE S5381 */
    return compile_driver(pattern, opt, out, err, NULL, NULL, NULL, NULL, NULL,
                          in, NULL, &one);'
