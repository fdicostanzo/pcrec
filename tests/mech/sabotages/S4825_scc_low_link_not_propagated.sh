#!/usr/bin/env bash
# S4825 ([KSET-QUAD], lane quadwalkfix, review r282 F4) -- the components pass does not hand a child's low link up to its parent, so a cycle closed more than one step away falls into several components and its consuming edge reads as leaving one: an unbounded pattern lists a finite width (the unsound direction).
# Detector: run_facts_checks.sh [facts-sl1], row `(?:a\B\B)+` (by hand [1,inf)).
SAB_ID='S4825-scc_low_link_not_propagated'
SAB_FILE='src/ir/scc.c'
SAB_SUITES='facts'
SAB_DESC='pcrec_scc never propagates the low link to the parent frame, so a long cycle splits into components and the width walk calls an unbounded pattern bounded'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4825.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (low[v] < low[u]) low[u] = low[v];'
SAB_AFTER='                (void)u;   /* SABOTAGE S4825 */'
