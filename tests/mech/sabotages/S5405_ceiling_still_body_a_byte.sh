# S5405 (lane ceiling2, 2026-12-24) -- K236, r350: A BODY THAT CANNOT CONSUME IS PRICED PER BYTE.
#
# No give-up: the stamp falls (13 to 2), and the check's least-stamp cell reads it.
# Witness: `the AT_LEAST cell` (tests/vm/ceiling_check.py).
SAB_ID="S5405-ceiling-still-body-a-byte"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="ceiling"
SAB_DESC="a loop whose body never consumes is charged to the subject's bytes"
SAB_DOC_FIGURE="PREDICTED: ceiling 1fail/0pass"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='null && pcrec_cwmax(a->l) == 0;'
SAB_AFTER='false;   /* SABOTAGE S5405 */'
