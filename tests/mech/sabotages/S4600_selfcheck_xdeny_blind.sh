#!/usr/bin/env bash
# S4600 ([FLAG-DEMOTE] r245 F1, lane flagfix2) -- the always-applicable reverse-pass RECOVER row carries ONLY an internal deny key (no public bit): the candidate table's totality selfchecks must read the internal cell too and report table-recover-not-total
# Witness: the trace builds of tests/codegen/run_fallback_table.sh abort with CANDORACLE table-recover-not-total (before the fix the selfchecks read `.deny` only and stayed silent). Figure: bash tests/mech/run_sabotage_matrix.sh S4600.
SAB_ID='S4600-selfcheck_xdeny_blind'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='fallbacktable'
SAB_DESC='the last RECOVER row carries only an internal deny key, so the totality selfchecks (which must read both deny cells) report table-recover-not-total'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4600.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    { .c = { "reverse-pass", 0, cand_always }, .slot = CAND_SLOT_RECOVER,'
SAB_AFTER='    { .c = { "reverse-pass", 0, cand_always, .xdeny = PCREC_XKEY(START_LANDING) }, .slot = CAND_SLOT_RECOVER,   /* SABOTAGE S4600 */'
