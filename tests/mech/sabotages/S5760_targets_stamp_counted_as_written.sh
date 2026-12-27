#!/usr/bin/env bash
# S5760 (K264, lane k264, 2026-12-27) -- the CPU-target stamp counts as written, not as the SIMD-off value it stands for: every x86-64-v3 and armv8-a artifact quotes a figure 3 or 1 bytes long.
# limits.md 8.3 paragraph 1: every quoted length is the SIMD-off length exactly.
# Detector (arm simdfloor): simd_floor_check.py's size-figure legs.
SAB_ID='S5760-targets-stamp-counted-as-written'
SAB_FILE='src/gen/memfn_targets.c'
SAB_SUITES='simdfloor'
SAB_DESC='the CPU-target stamp counts as written, not as the SIMD-off value it stands for'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5760. docs/dev/lanes/k264_report.md carries the lane run.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return target_stamp(cx, mf_portable_target());'
SAB_AFTER='    return cx->cpu_target->stamp;   /* SABOTAGE S5760 */'
