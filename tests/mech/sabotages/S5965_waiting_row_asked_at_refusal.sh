# S5965 -- [K278, r421 F1] the waiting row asked for only at the refusal: a wait that began earlier (islands dropped meanwhile) is missed.
SAB_ID="S5965-waiting-row-asked-at-refusal"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='a pattern is refused for its VM nodes although it fits without its prefilter, islands kept'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5965."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" -p rx -e utf8 --features=all --unroll=8 --max-emit-code-bytes=11000000 --max-emit-bytes=11000000 --pattern "$(sed -n "s/^W_ISLWAIT=.\\(.*\\).$/\\1/p" "$TREE/tests/codegen/run_fallback_table.sh")" -o - 2>/dev/null | grep -o "size cap retry, hybrid\|VM_ALT_ISLANDS 1029"'
SAB_REACH_EXPECT='size cap retry, hybrid
VM_ALT_ISLANDS 1029'
SAB_BEFORE='            if (fit_row_waits(&fs, labels, rung)) this_run->row_waits = true;'
SAB_AFTER='            if (rung->act == FIT_REFUSE && fit_row_waits(&fs, labels, rung)) this_run->row_waits = true;   /* SABOTAGE S5965 */'
