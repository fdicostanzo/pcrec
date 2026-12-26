# S5537 -- [caret U-A3] a set of every byte in the pattern and the row `present` share one entry of the context list.
#
# WHAT IT BREAKS. The entry carries the pattern's row, so the machine is taken to have no `present`: `(?:^|b)(?=[\x00-\xff])a`.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, ANSWERS.
SAB_ID="S5537-every-byte-set-joins-present"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a set of every byte in the pattern and the row `present` share one entry of the context list'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5537."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='!ctx_same(&d->ctx[k], bits, iv, niv, r)) k++;'
SAB_AFTER='/* SABOTAGE S5537 */ !ctx_same(&d->ctx[k], bits, iv, niv, d->ctx[k].row)) k++;'
