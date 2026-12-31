# S6019 -- [K286] a row taken after the unroll ladder keeps the factor the ladder chose.
#
# The factor was chosen for an artifact that had what the row drops: the retry runs at it, no smaller one is tried, and
# the pattern is refused, or loses its prefilter, although one fits. WHERE IT IS SEEN: tests/codegen/run_fallback_table.sh
# section (i), the K286 witnesses (`drop-end-mark` on the FINAL attempt). The plant forgets what the ladder measured, or the
# compiler's own re-emission check answers first, with an internal error, and the witnesses' stamps are not what is seen.
SAB_ID="S6019-row-keeps-the-factor"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='drop-end-mark on a FINAL attempt does not start the size term over'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6019."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            /* [K286] EVERY row, whichever it is and whatever its cells say. */'
SAB_AFTER='            if (st_phase == ST_FINAL && rung->act == FIT_DROP_END_MARK) { memset(st_ok, 0, sizeof st_ok); if (err) err->msg[0] = 0; continue; }   /* SABOTAGE S6019 */'
