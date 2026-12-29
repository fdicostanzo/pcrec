# S5792 ([ENG-TDFA], D241, lane caprepb, 2026-12-27) -- THE FIND-ALL STEP READS THE END SIGNED.
# A signed read after an unsigned store is not always forwarded: `(?:a||b)` stores a slot and loads it again.
SAB_ID="S5792-step-reads-the-end-signed"
SAB_FILE="src/gen/emit_iter.c"
SAB_SUITES="spanstore"
SAB_DESC='<p>__step reads the end with the signed type although the DFA writer stored it unsigned; where gcc inlines the search it reloads the slot'
SAB_DOC_FIGURE="docs/dev/lanes/caprepb_report.md, Checks run. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5792"
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness"  --features all -p rx -o - --pattern "(?:a||b)" | grep -F "*(unsigned __PTRDIFF_TYPE__ *)&c[0][1]" >/dev/null && echo REACH-UNSIGNED-END'
SAB_REACH_EXPECT="REACH-UNSIGNED-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const char *end = t->dfa_spans
'
SAB_AFTER='const char *end = t->dfa_spans && t->vm   /* SABOTAGE S5792 */
'
