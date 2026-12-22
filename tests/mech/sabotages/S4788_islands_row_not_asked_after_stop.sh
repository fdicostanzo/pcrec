#!/usr/bin/env bash
# S4788 (lane earlyrefuse2, 2026-12-21, review r274) -- `drop-islands` answers no after an early stop.
#
# WHAT IT BREAKS. A pattern that fits only at K=1 without its alternation islands is refused.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh section 10b (islands row) and run_fallback_table.sh seq-earlyref.
SAB_ID="S4788-islands-row-not-asked-after-stop"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm fallbacktable"
SAB_DESC='`drop-islands` answers no after an early stop'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4788."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        return !pcrec_xset_has(s->xdeny, PCREC_XKEY(ALT_ISLAND));'
SAB_AFTER='        return false;   /* SABOTAGE S4788 */'
