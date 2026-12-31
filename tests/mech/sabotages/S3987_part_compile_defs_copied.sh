#!/usr/bin/env bash
# S3987_part_compile_defs_copied -- K175 (lane rxtcomp2, 2026-12-04): a compound part gets a COPY of the parent's definition set, not the record itself (K175 F1: one path)
SAB_ID="S3987-part-compile-defs-copied"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k175,shell"
SAB_DESC="a compound part gets a COPY of the parent's definition set, not the record itself (K175 F1: one path)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3987. lane rxtcomp2 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_compound_unit.sh|^k175_hook defs |1"
SAB_COUNT=1
SAB_BEFORE='                                w->cx->defs, w->cx->compose,'
SAB_AFTER='                                w->cx->defs ? &(RxtDefs){ .v = w->cx->defs->v, .n = w->cx->defs->n, .reach = w->cx->defs->reach, .file = w->cx->defs->file } : NULL, w->cx->compose,   /* SABOTAGE S3987 */'
