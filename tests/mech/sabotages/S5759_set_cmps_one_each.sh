#!/usr/bin/env bash
# S5759 -- R-62 B-walk-table: kit_set_cmps counts every range as one compare: a stop of six written compares in three inner ranges counts three.
# (Lane r62build, 2026-12-27; R-62, walk_table.md "Tests", its sabotage list.)
# Detector: memfn/tests/run_g2_win.sh: the generator's walk-table check (G2's own count) fails at the six-or-more sites with inner ranges.
SAB_ID="S5759-set-cmps-one-each"
SAB_FILE="memfn/src/generic.c"
SAB_SUITES="g2win"
SAB_DESC='kit_set_cmps counts every range as one compare: a stop of six written compares in three inner ranges counts three'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5759."
SAB_EXPECT=DETECTED
SAB_COUNT=1
# Re-anchored by lane r62fix: the merge of R-64 U1 (ad4864a50) took U1's range writer, and kit_set_cmps counts
# over the same kit_pos_ranges ranges in its own loop (memfn/src/generic.c).
SAB_BEFORE='        c += rlo[r] == rhi[r] || rlo[r] == 0 || rhi[r] == 255 ? 1u : 2u;'
SAB_AFTER='        c += 1u;   /* SABOTAGE S5759 */'
