# S5421 (lane ceiling3, 2026-12-24) -- K236, r358: A LOOKAHEAD OVER A BOUNDED LOOP IS PRICED AT THE LONGEST LENGTH ONLY.
#
# The price reads the length, so the stamp is to be searched for; unsearched it stays at
# the first figure, 1. Witness: the least stamp of `(?=(?:(a)|b){0,45}c)..` (tests/vm/ceiling_check.py).
SAB_ID="S5421-ceiling-bounded-look-not-searched"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="the halving search is skipped for a lookaround with a bounded body"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (c->hf.per > 0 || c->ht.per > 0) v->hold_reads_len = true;'
SAB_AFTER='    if (c->unbounded && (c->hf.per > 0 || c->ht.per > 0)) v->hold_reads_len = true;   /* SABOTAGE S5421 */'
