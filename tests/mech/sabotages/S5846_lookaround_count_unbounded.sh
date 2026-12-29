#!/usr/bin/env bash
# S5846 (lane k275, 2026-12-27; K275) -- lookaround-count-unbounded.
#
# WHAT IT BREAKS. the parser keeps an unlimited maximum on a lookaround, so the
# loop stops after its first (empty) pass and a later pass never reads what the
# first captured (PCRE2: `+` on an assertion is `{1,2}`).
#
# WHERE IT IS SEEN. tests/lookaround/lookaround_count.rxt: `^(?=(b\1*))+\1$` on
# `bbbb` (libpcre2's answers).
SAB_ID="S5846-lookaround-count-unbounded"
SAB_FILE="src/parse/parse.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET='tests/lookaround/lookaround_count.rxt'
SAB_DESC='an unlimited count on a lookaround stays unlimited, so it is run once too few'
SAB_DOC_FIGURE="Read the figure from a run: bash tests/mech/run_sabotage_matrix.sh S5846."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        r->u.rep.rmax = a->look_item && rmax < 0 ? rmin + 1 : rmax;'
SAB_AFTER='        r->u.rep.rmax = rmax;   /* SABOTAGE S5846 */'
