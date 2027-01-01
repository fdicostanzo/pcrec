# S6120 (K290, lane k290fix 2027-01-01) -- the K290 defect itself, planted back: no test before the attempt loop.
SAB_ID="S6120-gstart-attempt-unguarded"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/base/startpos.rxt"
SAB_DESC="the attempt body loses its range test, so under \\G a start past the end gets one attempt there"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6120."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            emit_range_guard(c, &dfa_dir_forward);   /* [K290] attempt front */'
SAB_AFTER='            (void)0;   /* SABOTAGE S6120 */'
