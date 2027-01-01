#!/usr/bin/env bash
# S3986_part_compile_drops_composer -- K175 (lane rxtcomp2, 2026-12-04): a compound part compiles without the parent's composer: the part is not the parent's tree (K175 F1)
SAB_ID="S3986-part-compile-drops-composer"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k175,k235,shell"
SAB_DESC="a compound part compiles without the parent's composer: the part is not the parent's tree (K175 F1)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3986. lane rxtcomp2 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_compound_unit.sh|^k175_hook fail |1"
SAB_COUNT=1
SAB_BEFORE='                                w->cx->defs, w->cx->compose,'
SAB_AFTER='                                w->cx->defs, NULL,   /* SABOTAGE S3986 */'
