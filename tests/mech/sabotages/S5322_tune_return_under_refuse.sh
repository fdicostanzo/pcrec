# S5322 -- [K244] the second run is made under --size-cap=refuse too.
SAB_ID="S5322-tune-return-under-refuse"
SAB_FILE="src/core/compile.c"
SAB_SUITES="tunedial"
SAB_DESC='a caller who asked for the refusal gets a slower artifact'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5322."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "(?:\p{L}{1,50} ){3}" -o - 2>&1 | grep -oE "built at --tune=min-size instead"'
SAB_REACH_EXPECT='built at --tune=min-size instead'
SAB_BEFORE='    return !pcrec_flags_has(opt->flags, PCREC_SIZE_CAP_REFUSE) &&
           !(emit_in && emit_in->part_role);'
SAB_AFTER='    return   /* SABOTAGE S5322 */
           !(emit_in && emit_in->part_role);'
