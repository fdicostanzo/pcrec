# S3837 -- [CHECKERS] U2c-2 (lane u2c2, 2026-12-03): the landing unwinds no registry (R-1's frame-unwind rule broken): a scope opened inside an optional build stays open past its decline, and the attempt-end `pcrec_scope_check_closed` / L1 checks see it.
#
# Witness: tests/core/scope_check.c's frame drills (1) and (4), the frame.c
# UNIT (core): a decline landing closes every scope opened inside the frame
# and restores every row. No compile reaches this state through the scopes
# row (no scope opens inside a DFA build, r160 F-5); since r160 F-14 the
# production landing's ARENA-TOP row is observable in a real compile too:
# product_check's optional rows (the arena held across the declined build)
# go red on this plant. SAB_BEFORE re-anchored r160 (lane u2c2fix) and r165 R-3 (lane u2stackfix:
# the rows run inside the landing's no-re-entry guard).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3837
SAB_ID="S3837-landing-skips-unwind"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='pcrec_frame_land skips the unwind table: scopes opened inside a decline frame survive the decline'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3837."
SAB_REACH_POP="tests/core/scope_check.c|pcrec_frame_land\(&fx, &fx_f\);|1"
SAB_COUNT=1
SAB_BEFORE='        for (int r = PCREC_UNWIND_N - 1; r >= 0; r--)
            if (unwind_rows[r].kinds & KIND_BIT(f->kind)) unwind_rows[r].unwind(cx, f->mark[r]);'
SAB_AFTER='        (void)unwind_rows; /* SABOTAGE S3837: no registry unwound */'
