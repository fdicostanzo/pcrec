#!/usr/bin/env bash
# S4850 (lane altboundfix, 2026-12-22, review r283) -- the prefix counts of one width are read for another.
#
# WHAT IT BREAKS. F2, a wrong answer: in `ab|a|ad|c` the third branch moves up past the second, and `ad` matches whole where `a` should win.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt, the block of `ab|a|ad|c`.
SAB_ID="S4850-altnf-counts-of-another-width-kept"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='the prefix counts of one width are read for another'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4850."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (m->counted == w) return m->other;'
SAB_AFTER='    if (m->counted) return m->other;   /* SABOTAGE S4850 */'
