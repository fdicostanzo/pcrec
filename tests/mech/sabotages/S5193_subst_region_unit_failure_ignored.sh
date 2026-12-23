# S5193 -- K99 (review r312 F3, lane oldcrashfix, 2026-12-23): the substitution
# info's support-unit id. Witness: alloc_check.c W10 row
# `pcrec_subst_compile, utf8 case region`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5193
SAB_ID="S5193-subst-region-unit-failure-ignored"
SAB_FILE="src/gen/emit_subst.c"
SAB_SUITES="resource"
SAB_DESC='a utf8 case region whose support unit ran out of memory is emitted anyway, with no unit id'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5193."
SAB_REACH='"$TREE/build/pcrec" -p rx -e utf8 -o - --subst "\\U\$1\\E" | grep -c "A case region"'
SAB_REACH_EXPECT='1'
SAB_COUNT=1
SAB_BEFORE='        if (!text) *oom = true;'
SAB_AFTER='        (void)oom;   /* SABOTAGE S5193 */'
