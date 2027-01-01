# S6121 (K290, lane k290fix 2027-01-01) -- the off-by-one side: the rows at P == n must go red.
SAB_ID="S6121-gstart-attempt-guard-short"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/base/startpos.rxt"
SAB_DESC="the attempt body range test is one short (refuses a start AT the end), losing the match at n"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6121."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            emit_range_guard(c, &dfa_dir_forward);   /* [K290] attempt front */'
SAB_AFTER='            pcrec_sb_puts(c, "    if (search_from >= subject_length) return 0;\n");   /* SABOTAGE S6121 */'
