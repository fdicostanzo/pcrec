# S5502 -- [caret U-A2] the artifact that does not ship is not freed.
#
# WHAT IT BREAKS. One of the two artifacts of a held compile is stranded.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 2b (tests/core/alloc_check.c W13: heap left live).
SAB_ID="S5502-held-artifact-not-freed"
SAB_FILE="src/core/compile.c"
SAB_SUITES="resource"
SAB_DESC='the artifact that does not ship is not freed'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5502."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_output_free(ships ? out : &held);
'
SAB_AFTER='            if (!ships) pcrec_output_free(&held);   /* SABOTAGE S5502 */
'
