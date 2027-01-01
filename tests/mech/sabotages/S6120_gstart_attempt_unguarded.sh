# S6120 (K290, lane k290 2026-12-31) -- the K290 defect itself, planted back: no test before the one attempt.
SAB_ID="S6120-gstart-attempt-unguarded"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/base/startpos.rxt"
SAB_DESC="the gstart attempt loop loses its range test, so a start past the end gets one attempt there"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6120."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        pcrec_sb_puts(c, dfa_dir_forward.range_guard);'
SAB_AFTER='        (void)0;   /* SABOTAGE S6120 */'
