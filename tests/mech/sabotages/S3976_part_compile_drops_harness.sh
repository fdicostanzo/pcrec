#!/usr/bin/env bash
# S3976 -- K172 (lane k172fix2, 2026-12-04, r166 CORRECT-2): a compound PART compile is handed no harness record again (the second hand list of the K172 class: parts got `.harness = NULL` and walk_arms alone).
SAB_ID="S3976-part-compile-drops-harness"
SAB_FILE="src/core/compound.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:shell"
SAB_DESC="walk_part hands part_compile a NULL harness: a lever (arm-reach) stamps the compound's shell but no part (K172 class)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3976. lane k172fix2 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_shell_checks.sh|^for r in f q; do|1"
SAB_COUNT=1
SAB_BEFORE='                                w->cx->emit_in ? w->cx->emit_in->harness : NULL,'
SAB_AFTER='                                NULL,   /* SABOTAGE S3976 */'
