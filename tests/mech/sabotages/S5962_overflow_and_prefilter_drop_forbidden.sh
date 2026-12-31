# S5962 -- [K278] the false premise restored in `esel_of`: a prefilter drop and a DFA overflow on one compile read as an internal error.
SAB_ID="S5962-overflow-and-prefilter-drop-forbidden"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a legal pattern ends in "internal error" where its overflowed prefilter is dropped'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5962."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --pattern "\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}" -o - 2>/dev/null | grep -o "size cap retry, hybrid"'
SAB_REACH_EXPECT='size cap retry, hybrid'
SAB_BEFORE='    if (cx->size_drop_rung != SDR_NONE && cx->size_drop_rung != SDR_NO_PREFILTER &&'
SAB_AFTER='    if (cx->size_drop_rung != SDR_NONE &&   /* SABOTAGE S5962 */'
