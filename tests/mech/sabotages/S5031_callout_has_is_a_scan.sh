#!/usr/bin/env bash
# S5031 (K205, lane smallfix) -- the callout witness's membership test scans the whole class again.
SAB_ID='S5031-callout_has_is_a_scan'
SAB_FILE='src/opt/callout.c'
SAB_SUITES='resource'
SAB_DESC='co_char_has walks every interval of the class per lookup instead of searching it: same refusal; tests/resource Section 1f counts the cohas steps'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5031.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|walkwork_case cohas |1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    int i = co_first(a, c, &k->has_n, &k->has_steps);
    return i < a->n && a->iv[i].lo <= c;'
SAB_AFTER='    k->has_n++;   /* SABOTAGE S5031 */
    for (int i = 0; i < a->n; i++) {
        k->has_steps++;
        if (c >= a->iv[i].lo && c <= a->iv[i].hi) return true;
    }
    return false;'
