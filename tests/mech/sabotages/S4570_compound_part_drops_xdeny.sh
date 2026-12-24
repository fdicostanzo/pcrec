#!/usr/bin/env bash
# S4570 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- a compound part compiles without its parent's internal deny set (the carrier is dropped)
# Witness (lane flagtri, R-6): tests/codegen/run_fallback_table.sh seq-cmppart, a split compound on trlowsize's caps whose part compile follows the shell's drop-premul (the ladder-written key reaches a part only through this carrier; lever and dial reach it by other routes, so the compound/island suites never could). Figure: bash tests/mech/run_sabotage_matrix.sh S4570.
SAB_ID='S4570-compound_part_drops_xdeny'
SAB_FILE='src/core/compound.c'
SAB_SUITES='fallbacktable'
SAB_DESC='a compound part compiles without its parents internal deny set (the carrier is dropped)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4570.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                             .xdeny = xdeny, .broke = broke };'
SAB_AFTER='                             .broke = broke };   /* SABOTAGE S4570 */'
