#!/usr/bin/env bash
# S4569 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- the ladder's selection view loses the internal deny set, so drop-premul reads applicable under a premul-table denial (a no-op retry)
# Witness (lane flagtri, R-7): tests/codegen/run_fallback_table.sh note-decl-nopremul / note-decl-tune2 (no drop-premul note under a premul denial; note-decl is the control). Figure: bash tests/mech/run_sabotage_matrix.sh S4569.
SAB_ID='S4569-fitsel_no_xdeny'
SAB_FILE='src/core/compile.c'
SAB_SUITES='fallbacktable tunedial'
SAB_DESC='the ladders selection view loses the internal deny set, so drop-premul reads applicable under a premul-table denial (a no-op retry)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4569.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const FitSel fs = { .cx = &cx, .flags = defo.flags, .xdeny = rs->xdeny,'
SAB_AFTER='const FitSel fs = { .cx = &cx, .flags = defo.flags, /* SABOTAGE S4569 */'
