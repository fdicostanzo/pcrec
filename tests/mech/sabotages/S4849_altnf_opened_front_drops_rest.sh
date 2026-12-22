#!/usr/bin/env bash
# S4849 (lane altboundfix, 2026-12-22, review r283) -- a group opened at the front of a branch drops what follows it.
#
# WHAT IT BREAKS. F2, a wrong answer: `a(?:bb)cab|ab` matches `abb` whole where it should match `ab`.
#
# WHERE IT IS SEEN. tests/altcls/altnf_rules.rxt, the block of `a(?:bb)cab|ab`.
SAB_ID="S4849-altnf-opened-front-drops-rest"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/altcls/altnf_rules.rxt"
SAB_DESC='a group opened at the front of a branch drops what follows it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4849."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return n == 1 ? in : anf_seq_join(cx, &in, in.n, &v, 1);'
SAB_AFTER='    return in;   /* SABOTAGE S4849 */'
