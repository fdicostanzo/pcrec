#!/usr/bin/env bash
# S4814 (lane altbound, 2026-12-22, K197 and K198) -- suffix factoring builds the tree of every head at every level.
#
# WHAT IT BREAKS. K197 on the mirror rule: 2.4 GB for an alternation of 360 KB that is then refused.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (the mstair witness: its `classeq` count and the memory ceiling).
SAB_ID="S4814-altnf-suffix-heads-built-per-level"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_DESC='suffix factoring builds the tree of every head at every level'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4814."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='head[x - i] = anf_seq_part(r, &br[x], 0, br[x].n - s);'
SAB_AFTER='head[x - i] = anf_seq_of(r, pcrec_spine_build(cx, A_CAT, br[x].el, br[x].n - s));   /* SABOTAGE S4814 */'
