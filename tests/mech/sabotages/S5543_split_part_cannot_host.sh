# S5543 -- [caret U-A3] the split is not asked whether its part F can host a long look-behind.
#
# WHAT IT BREAKS. Part F, one attempt, is refused and the compile with it: `(?<=key=)[a-z]+[^#]*d(?:$|^)`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5543-split-part-cannot-host"
SAB_FILE="src/core/compound.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the split is not asked whether its part F can host a long look-behind'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5543."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !pcrec_look_product_first_lb(w->cx);
}

/* A1m'
SAB_AFTER='    (void)w; return true;   /* SABOTAGE S5543 */
}

/* A1m'
