# S5321 -- [K244] a pattern both runs refuse is told the second refusal.
SAB_ID="S5321-tune-second-refusal-told"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='the diagnostic quotes the min-size run'\''s figures for a position the caller did not ask for'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5321."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='        *err = first;
    return rc;'
SAB_AFTER='        (void)first;   /* SABOTAGE S5321 */
    return rc;'
