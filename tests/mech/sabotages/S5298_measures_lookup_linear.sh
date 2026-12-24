# S5298 (K223) -- the measurement reader's card and cell lookups read the table from its start.
SAB_ID='S5298-measures_lookup_linear'
SAB_FILE='src/core/ks_measures.c'
SAB_SUITES='resource'
SAB_DESC='the measurement reader finds a card or a cell by reading its sorted table from the start: same answers, quadratic; tests/resource Section 1f bounds the CPU time of a set of 48000'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5298.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^meas_set 48000|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    size_t lo = 0, hi = n;
    while (lo < hi) {
        size_t mid = (lo + hi) / 2;
        if (name_at_span(&v[mid], a, na, b, nb) < 0) lo = mid + 1;
        else hi = mid;
    }
'
SAB_AFTER='    size_t lo = 0;   /* SABOTAGE S5298 */
    while (lo < n && name_at_span(&v[lo], a, na, b, nb) < 0) lo++;
'
