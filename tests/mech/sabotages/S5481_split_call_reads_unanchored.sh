#!/usr/bin/env bash
# S5481 (lane caretrm, RM-3, ruling R-3) -- the split admission's "every way" walk does not read a call's body, so a branch that
# calls an anchored group reads as a way to match without an anchor.
# Witness: tests/compound/check_declines.py, the two `(?(DEFINE)...)` controls (recorded A5 and admit under the plant).
SAB_ID="S5481-split-call-reads-unanchored"
SAB_FILE="src/facts/startanch.c"
SAB_SUITES="compound"
SAB_GROUPS="compound:declines"
SAB_DESC='the "every way passes a start anchor" walk does not read the body of a call, so a branch calling an anchored group counts as unanchored'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5481."
SAB_REACH_POP='tests/compound/run_compound_unit.sh|check_declines\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (!q->calls || a->u.call.link != CALL_SPLICE || !a->u.call.body) return acc;'
SAB_AFTER='            return acc;   /* SABOTAGE S5481 */'
