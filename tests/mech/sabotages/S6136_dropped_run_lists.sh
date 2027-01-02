# S6136 -- [K293, lanes walkmend and walkfix] the listing of an artifact that does not ship takes its failed allocations with it.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 2b (tests/core/alloc_check.c, W10's two compiles that
# run twice, one that ships its first artifact and one that ships its second: every allocation of a listing is a trial).
SAB_ID="S6136-dropped-run-lists"
SAB_FILE="src/core/compile.c"
SAB_SUITES="resource"
SAB_DESC='a compile answers whole although an allocation failed, in the listing of an artifact that was dropped'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6136."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        listing_drop(&held_listing, &run.listing);'
SAB_AFTER='        pcrec_listing_free(&held_listing); (void)listing_drop;   /* SABOTAGE S6136 */'
