# S3836 -- [CHECKERS] U2c-2 (lane u2c2, 2026-12-03): the STALE ARM. The landing unwinds the registries but does not make its frame the innermost again, so a decline frame skipped by a refusal (its build unwound past its pop) stays on `Ctx.frame`, pointing at a dead stack frame; the FORCE loop resumes the same Ctx and the next optional decline would jump into it.
#
# Witness: tests/core/scope_check.c's frame drill (2) (core), which then
# STOPS the drills (r160 F-2: before, drill (3) re-entered drill (2)'s live
# jmp_buf and fork-chained; the runner also bounds scope_check by a timeout).
# SAB_BEFORE re-anchored r160 (lane u2c2fix): the landing reads the row's
# kinds column; r165 R-3 (lane u2stackfix): the landing pops its frame
# before its rows, so the plant drops both frame writes.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3836
SAB_ID="S3836-landing-keeps-stale-frame"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='pcrec_frame_land does not reset Ctx.frame to its frame: a decline frame unwound past by a refusal survives the landing (the stale arm)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3836."
SAB_REACH_POP="tests/core/scope_check.c|pcrec_frame_land\(&fx, &fx_top\);|1"
SAB_COUNT=1
SAB_BEFORE='        f->landing = true;
        cx->frame = f->outer;
        for (int r = PCREC_UNWIND_N - 1; r >= 0; r--)
            if (unwind_rows[r].kinds & KIND_BIT(f->kind)) unwind_rows[r].unwind(cx, f->mark[r]);
    }
    f->landing = false;
    cx->frame = f;'
SAB_AFTER='        f->landing = true;
        for (int r = PCREC_UNWIND_N - 1; r >= 0; r--)
            if (unwind_rows[r].kinds & KIND_BIT(f->kind)) unwind_rows[r].unwind(cx, f->mark[r]);
    }
    f->landing = false;
    /* SABOTAGE S3836: cx->frame not reset (the skipped frame stays innermost) */'
