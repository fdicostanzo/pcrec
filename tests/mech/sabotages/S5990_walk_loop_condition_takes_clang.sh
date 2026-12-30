#!/usr/bin/env bash
# S5990 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): R-67's condition line loses `&& !defined(__clang__)`, so clang (which defines __GNUC__ too) takes the gcc arm: clang's tokens and machine code move, answers do not. Detectors: tests/memfn/wrap_shape_check.py --form walk-loop (suite simdfloor, run_simd_floor.sh): no block of the declared shape follows the walk macro, THE RED LINE `FAIL: [wrap-shape-byte] ...: uses ['RX_MF1_WL'] vs definitions []: not one use per defined site`; outside mech, the clang census (tests/memfn/timing/r67_census.py: tok_arm/mc_arm moved, a STOP).
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.)
SAB_ID='S5990-walk-loop-condition-takes-clang'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the loop macro'"'"'s #if names gcc alone, so clang takes the one loop and its machine code moves'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5990. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\d{8}" | grep -q "^#if defined(__GNUC__) \&\& !defined(__clang__)$"; then echo WL-CONDITION; else echo no-wl-condition; fi'
SAB_REACH_EXPECT='WL-CONDITION'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    static const char gnuc_if[] = "#if defined(__GNUC__) && !defined(__clang__)\n";'
SAB_AFTER='    static const char gnuc_if[] = "#if defined(__GNUC__)\n";   /* SABOTAGE S5990 */'
