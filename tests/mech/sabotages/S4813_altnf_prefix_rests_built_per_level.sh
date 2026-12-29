#!/usr/bin/env bash
# S4813 (lane altbound, 2026-12-22, K197 and K198) -- prefix factoring builds the tree of every rest at every level.
#
# WHAT IT BREAKS. K197: 2.4 GB for an alternation of 360 KB that is then refused.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (the stair witness: its `classeq` count and the memory ceiling) and
# tests/thread/run_compile_stack.sh's 200 alternatives (113 MB against 19, cap 64).
SAB_ID="S4813-altnf-prefix-rests-built-per-level"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource compilestack"
SAB_DESC='prefix factoring builds the tree of every rest at every level'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4813."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='rest[x - i] = anf_seq_part(r, &br[x], k, br[x].n - k);'
SAB_AFTER='rest[x - i] = anf_seq_of(r, pcrec_spine_build(cx, A_CAT, br[x].el + k, br[x].n - k));   /* SABOTAGE S4813 */'
