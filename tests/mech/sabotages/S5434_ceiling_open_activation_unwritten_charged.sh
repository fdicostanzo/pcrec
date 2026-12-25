# S5434 (lane ceiling4, 2026-12-25) -- K236, r363: AN OPEN ACTIVATION IS CHARGED WHAT IT HAS NOT WRITTEN.
#
# The entries the activation writes on closing are not on the arrays while a call is live.
# The loss only lowers a stamp (37 to 20), so the witness is a cell for a stamp that may not fall
# (tests/vm/ceiling_check.py, AT_LEAST).
SAB_ID="S5434-ceiling-open-activation-unwritten-charged"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a live activation is charged the entries it has not written yet"
SAB_DOC_FIGURE="ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const long long shut = r ? v->rgn_nw[mem[j]] + close : 0;'
SAB_AFTER='const long long shut = (r ? v->rgn_nw[mem[j]] + close : 0) * 0;   /* SABOTAGE S5434 */'
