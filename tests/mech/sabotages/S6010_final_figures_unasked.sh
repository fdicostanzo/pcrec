# S6010 -- [K285, lane k285] the ladder's figures are compared with an artifact of other rows.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (i): 550 units past the shipped code limit, whose
# FINAL attempt takes `drop-end-mark`; with the plant it is an internal error instead of a size refusal.
SAB_ID="S6010-final-figures-unasked"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the re-emission check asks the ladder figures of an artifact that a later row changed'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6010."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (st_fired != rs->fit_fired || !st_ok[i] || st_k[i] != st_final_k)'
SAB_AFTER='                if (!st_ok[i] || st_k[i] != st_final_k) /* SABOTAGE S6010 */'
