#!/usr/bin/env bash
# S5990 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9), RE-ANCHORED by R-69 unit A (lane r69build; walk_bound.md rev 3 §4.1, §6.4): the ONE compiler-block writer's condition (kit_compiler_block, memfn/src/kit_kb.c) loses `&& !defined(__clang__)`, so clang (which defines __GNUC__ too) takes the gcc arm of EVERY compiler block: R-67's loop macro WL and R-72's landmark walk macro PFWALK alike; clang's tokens and machine code move, answers do not. One row, because the writer is one site. Detectors: tests/memfn/wrap_shape_check.py --form walk-loop (suite simdfloor, run_simd_floor.sh): no block of the declared shape follows the walk macro; tests/codegen/run_landmark_walk.sh §5 (suite landwalk): the default's PFWALK block is not the declared `#if`; outside mech, the clang census (tests/memfn/timing/r67_census.py: tok_arm/mc_arm moved, a STOP).
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table. Re-anchored from window_find.c's gnuc_if[] by lane r69build, 2027-01-01.)
# Lane r69z1 (2027-01-02, R-1 (i)): REACH re-aimed, the witness only (plant and claim unchanged), at a d = w = 0 site with a REAL window test (the row admits no other since R-69 v2 landed at class z; the w > 0 witness keeps today's loop): `\b[A-Z]` (tests/shown/group_shapes.rxt) for the WL line; the PFWALK line is unchanged.
SAB_ID='S5990-walk-loop-condition-takes-clang'
SAB_FILE='memfn/src/kit_kb.c'
SAB_SUITES='simdfloor landwalk'
SAB_DESC='the one compiler-block writer'"'"'s #if names gcc alone, so clang takes the gcc arm of the loop macro and of the landmark walk macro and its machine code moves'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5990. docs/dev/lanes/r67u1_report.md carries the lane run; docs/dev/lanes/r69build_report.md the re-anchor.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o "$REACH_TMP/w.c" --pattern "\\b[A-Z]" && grep -A1 -x "#if defined(__GNUC__) && !defined(__clang__)" "$REACH_TMP/w.c" | grep -q "^#define RX_MF[0-9]*_WL("; then echo WL-CONDITION; else echo no-wl-condition; fi; if "$PCREC" --features all -p rx -o "$REACH_TMP/p.c" --pattern "\\p{Lowercase}+\\p{Uppercase}" && grep -A1 -x "#if defined(__GNUC__) && !defined(__clang__)" "$REACH_TMP/p.c" | grep -q "^#define RX_MF[0-9]*_PFWALK("; then echo PFWALK-CONDITION; else echo no-pfwalk-condition; fi'
SAB_REACH_EXPECT='WL-CONDITION
PFWALK-CONDITION'
# REACH's miss lines are lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    static const char cond[] = "#if defined(__GNUC__) && !defined(__clang__)\n";'
SAB_AFTER='    static const char cond[] = "#if defined(__GNUC__)\n";   /* SABOTAGE S5990 */'
