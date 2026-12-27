# S5346 -- [K244] the entry behind .rxt targets, --emit-facts and --list-callouts makes one run (r341 F3).
SAB_ID="S5346-tune-return-not-for-targets"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a .rxt target only another position fits is refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5346."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='    return compile_fitted(pattern, opt, out, err, ir_out, defs, compose,
                          facts_hook, facts_out, emit_in, NULL);'
SAB_AFTER='    return compile_driver(pattern, opt, out, err, ir_out, defs, compose,   /* SABOTAGE S5346 */
                          facts_hook, facts_out, emit_in, NULL, &(CompileRun){ .notes_said = false });'
