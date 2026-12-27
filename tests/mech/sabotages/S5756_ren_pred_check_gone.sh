#!/usr/bin/env bash
# S5756 -- R-62 B-walk-table: the renderer tables' check no longer refuses a predicated E-find search row with no unconditioned row of its keys below it.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: tests/memfn/run_finder.sh's purity harness (run_purity_reach.sh): its RB_WALK plant (B-walk's keys emptied) is REACH only through this check (every art refused: B-walk-table is left alone on WALK); with the check gone the print does not move and the REACH row is RED.
SAB_ID="S5756-ren-pred-check-gone"
SAB_FILE="memfn/src/window_ren.c"
SAB_SUITES="memfnfinder"
SAB_DESC='the renderer tables'"'"' check no longer refuses a predicated E-find search row with no unconditioned row of its keys below it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5756."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (r->k.holds && !unconditioned_below(i))'
SAB_AFTER='        if (0 && r->k.holds && !unconditioned_below(i))   /* SABOTAGE S5756 */'
