#!/usr/bin/env bash
# S3984_rxt_compile_declines_compound -- K175 (lane rxtcomp, 2026-12-04): the compound walk is gated on a definition set or composer again: an .rxt target never admits a compound (K175)
SAB_ID="S3984-rxt-compile-declines-compound"
SAB_FILE="src/core/compile.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:k175,k235,shell"
SAB_DESC="the compound walk is gated on a definition set or composer again: an .rxt target never admits a compound (K175)"
SAB_DOC_FIGURE="Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3984. lane rxtcomp 2026-12-04."
SAB_EXPECT=DETECTED
SAB_REACH_POP="tests/compound/run_shell_checks.sh|^k175row '|2"
SAB_COUNT=1
SAB_BEFORE='    rs->comp_state = (emit_in && (emit_in->part_role || emit_in->req)) || ir_out'
SAB_AFTER='    rs->comp_state = (emit_in && (emit_in->part_role || emit_in->req)) || defs || compose || ir_out   /* SABOTAGE S3984 */'
