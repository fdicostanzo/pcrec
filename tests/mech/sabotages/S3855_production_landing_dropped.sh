# S3855 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): the PRODUCTION landing is gone: `pcrec_build_dfa`'s decline handler pops its frame without `pcrec_frame_land`, so no row unwinds at a real decline (r160 F-5's variant V4; unobservable until the arena-top row held entries inside a DFA build).
#
# Witness: tests/core/product_check.c's optional decline rows (core): the arena
# held across the declined build.
# Reach (r163 R-4): the code anchor AND the two witness rows (k = 26, k = 20).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3855
SAB_ID="S3855-production-landing-dropped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='pcrec_build_dfa'\''s decline handler skips pcrec_frame_land: a real optional decline unwinds no registry'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3855."
SAB_REACH_POP="tests/core/product_check.c|opt_arena_grew <= OPT_ARENA_MAX_GROWTH|1
tests/core/product_check.c|a\{26\}b\)\|\)a.,.*CK_OPTDECLINE|1
tests/core/product_check.c|a\{20\}b\)\|\)a.,.*CK_OPTDECLINE|1"
SAB_COUNT=1
SAB_BEFORE='        pcrec_frame_land(cx, &f);
        pcrec_frame_pop(cx, &f);
        d->overflowed = true;'
SAB_AFTER='        /* SABOTAGE S3855: pcrec_frame_land dropped */
        pcrec_frame_pop(cx, &f);
        d->overflowed = true;'
