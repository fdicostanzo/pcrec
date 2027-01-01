# S6122 (K290, lane k290fix 2027-01-01) -- review r452 F1 planted back on the attempt body: the test after the pre-check, whose
# bound wraps for a start near SIZE_MAX (the SIZE_MAX rows go red: (?m)^foobar, ab|a\Gb, \Gfoo|bar).
SAB_ID="S6122-attempt-guard-after-precheck"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/base/startpos.rxt"
SAB_DESC="the attempt body tests the start only after the necessary-text pre-check, so a start near SIZE_MAX returns a match"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6122."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            emit_range_guard(c, &dfa_dir_forward);   /* [K290] attempt front */'
SAB_AFTER='            (void)0;   /* SABOTAGE S6122 */'
SAB_FILE2="src/gen/emit_dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='                                          "subject", "subject_length");
    }
    return first;'
SAB_AFTER2='                                          "subject", "subject_length");
        emit_range_guard(c, &dfa_dir_forward);
    }
    return first;'
