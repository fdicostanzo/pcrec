#!/usr/bin/env bash
# S4694 ([MEMFN] R-55 unit LC-1b, lane lc1bfix, review r257 CHECKS-4, 2026-12-20) -- S801'S CLASS AT ITS
# SECOND SITE: THE PC1 MEMBER LANDMARK LOOP'S EMPTY TEST IS DROPPED.
#
# WHAT IT BREAKS. The `pc` table's PC1 member-landmark loop (precheck.c's
# landmark under a context) resumes its `memchr` behind `n > c`, as today's
# PC2 statement does (S801's anchor). The plant makes the loop's test always
# true, so an empty window calls `memchr(NULL + 0, b, 0)`: answer-invisible
# on a non-NULL subject, undefined behaviour on the legal NULL one
# (match_api §3.1).
#
# WHERE IT IS SEEN. No artifact moves (no pcrec site states a context before
# unit 4). tests/memfn/run_arm_pins.sh: C5's pin of the pctx-member fixture
# moves (check 2), and check 14b runs that fixture's text on a NULL subject at
# n = 0 under -fsanitize=undefined, whose nonnull-attribute check faults the
# call where the C library declares memchr nonnull (glibc: a LINUX LEG; the
# Mac's libc does not, so there only the pin reds). Arm memfnarms.
SAB_ID="S4694-pctx-landmark-loop-empty-test-dropped"
SAB_FILE="memfn/src/precheck.c"
SAB_SUITES="memfnarms"
SAB_DESC="the kit's PC1 member-landmark loop drops its empty test (n > c), so an empty window hands memchr the legal NULL subject at length 0 (undefined behaviour)"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc1bfix 2026-12-20: the plant by hand, run_arm_pins.sh red by check 2's pctx-member pin on the Mac (check 14b's UBSan leg is Linux); docs/dev/lanes/lc1bfix_report.md \"Plants and mech\". Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4694."
SAB_REACH='$CC -std=gnu11 -I"$TREE/memfn/include" "$TREE/tests/memfn/arm_fixtures.c" "$TREE/build/libpcrec.a" -o fx && mkdir -p out && ./fx out && cat out/pctx-member.use'
SAB_REACH_EXPECT='const void *rx_mf1_q = subject_length > rx_mf1_c ? memchr(subject + rx_mf1_c, 122, subject_length - rx_mf1_c) : NULL;'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='" const void *%s_mf%u_q = %s > %s ? memchr('
SAB_AFTER='" const void *%s_mf%u_q = (%s > %s || 1) ? memchr(  /* SABOTAGE S4694 */'
