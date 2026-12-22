#!/usr/bin/env bash
# S4777 (lane earlyrefuse, 2026-12-21) -- the early size refusal never fires, so a chain of calls builds every save list and its text first.
#
# WHAT IT BREAKS. K151's memory: the refusal comes after the work.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm's row "a chain of 1000 calls".
SAB_ID="S4777-size-floor-never-refuses"
SAB_FILE="src/core/compile.c"
SAB_SUITES="compilestack"
SAB_DESC='the early size refusal never fires, so a chain of calls builds every save list and its text first'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4777."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='#ifndef PCREC_SIZE_FLOOR_CHECK   /* the check build completes'
SAB_AFTER='#if 0   /* SABOTAGE S4777: no stop is armed. the check build completes'
