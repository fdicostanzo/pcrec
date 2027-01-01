# S6122 (K290, lane k290fix 2027-01-01) -- review r452 F1 planted back on the attempt body: the test after the pre-check,
# whose bound wraps for a start near SIZE_MAX. No answer moves (the late test still returns 0, and only a sanitizer sees
# the read), so the detector is the [K290] order check on (?m)^foobar. The absent test, which does move answers, is S6120.
SAB_ID="S6122-attempt-guard-after-precheck"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC="the attempt body tests the start only after the necessary-text pre-check, so a start near SIZE_MAX reads before the buffer"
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
