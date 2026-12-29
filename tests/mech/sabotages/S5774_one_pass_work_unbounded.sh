# S5774 (K271, lane k271; docs/spec/limits.md section 3.3.3) -- the machines of a one-pass search have no limit on their work.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1k (three patterns that give up cost many times what ships); one_pass_caret_check.py, SHAPES (two patterns over the limit).
SAB_ID="S5774-one-pass-work-unbounded"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource fallbacktable"
SAB_DESC='no machine of a one-pass search is bounded in closure steps, so one that gives up at a state cap costs up to 42 times the compile that ships'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5774."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^onepass_case |3"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_limit_count(cx, PCREC_LIMIT_ID(PCREC_MAX_ONE_PASS_WORK));'
SAB_AFTER='    return LLONG_MAX;   /* SABOTAGE S5774 */'
