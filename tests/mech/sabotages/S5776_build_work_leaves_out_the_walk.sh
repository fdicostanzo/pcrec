# S5776 (K271, lane k271; docs/spec/limits.md section 3.3.3) -- the NFA states the closures visit are not in the work.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1h, the `nest` row (the visits are most of that machine).
SAB_ID="S5776-build-work-leaves-out-the-walk"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="resource"
SAB_DESC='the work of a DFA build leaves out the NFA states its closures visit, the part that made a build 42 times dearer than its stored size says'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5776."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^subset_case |5"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return sc->walked + sc->stepped / WORK_THREADS'
SAB_AFTER='    return sc->stepped / WORK_THREADS   /* SABOTAGE S5776 */'
