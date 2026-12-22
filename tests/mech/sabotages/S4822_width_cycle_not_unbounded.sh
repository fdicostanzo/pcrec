#!/usr/bin/env bash
# S4822 ([KSET-QUAD], lane quadwalk) -- the longest path ignores a consuming cycle, so an unbounded pattern lists a finite width (the unsound direction: a finite `bmax` licenses readers).
# Detector: run_facts_checks.sh [facts-width-cpu] (nested + 14 deep, by hand [1,inf)) and [facts-sl1]'s unbounded rows.
SAB_ID='S4822-width_cycle_not_unbounded'
SAB_FILE='src/facts/kset.c'
SAB_SUITES='facts'
SAB_DESC='width_max skips the consuming-cycle test, so a pattern with an unbounded match length lists a finite bmax'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4822.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                    if (eats) return PCREC_W_UNBOUNDED;'
SAB_AFTER='                    if (0 && eats) return PCREC_W_UNBOUNDED;   /* SABOTAGE S4822 */'
