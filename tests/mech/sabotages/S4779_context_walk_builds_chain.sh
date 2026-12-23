#!/usr/bin/env bash
# S4779 (lane earlyrefuse, 2026-12-21) -- the context-only possessify walks build the continuation chain nothing reads.
#
# WHAT IT BREAKS. K165's memory: a link per item per round of the fixpoint.
#
# WHY UNDETECTED (lane possquadfix, 2026-12-22). The pass reads the pattern once now, so the plant costs one
# link per item, no longer one per item per round: a ring of 1,000 / 2,000 calls peaks at 8.1 / 11.4 MB with it and
# 8.1 / 10.9 MB without. No answer reads the chain. The ring row itself stays: it holds the single read.
SAB_ID="S4779-context-walk-builds-chain"
SAB_FILE="src/opt/possessify.c"
SAB_SUITES="compilestack"
SAB_DESC='the context-only possessify walks build the continuation chain nothing reads'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4779."
SAB_EXPECT=UNDETECTED
SAB_COUNT=1
SAB_BEFORE='    if (P->collect) return next;
'
SAB_AFTER='    /* SABOTAGE S4779 */
'
