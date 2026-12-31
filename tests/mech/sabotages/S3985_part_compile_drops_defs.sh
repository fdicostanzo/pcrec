#!/usr/bin/env bash
# S3985_part_compile_drops_defs -- K175 (lane rxtcomp2, 2026-12-04): a compound part compiles without the parent's definition set: a target calling a definition declines the split (K175 F1)
SAB_ID="S3985-part-compile-drops-defs"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k175"
SAB_DESC="a compound part compiles without the parent's definition set: a target calling a definition declines the split (K175 F1)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3985. lane rxtcomp2 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_shell_checks.sh|^pcrec_ru[n] .*--pattern .\^\(\?&d\)|1
tests/compound/run_compound_unit.sh|^k175_hook defs |1"
SAB_COUNT=1
SAB_BEFORE='                                w->cx->defs, w->cx->compose,'
SAB_AFTER='                                NULL, w->cx->compose,   /* SABOTAGE S3985 */'
