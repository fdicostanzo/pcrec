#!/usr/bin/env bash
# S5995 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): the loop slot's band admits five compares (R-67's band is 1 to 4; loopwhy's first rule FAILED at five). Answers unchanged. Detector: wrap_shape_check.py --form walk-loop (suite simdfloor): its BAND clause over the corpus and its NULL witness `[jkxzq][a-z]` at every target (red at any --every). THE RED LINES: `a loop macro at a walk of 5 compares (the band is 1 to 4)` and `[wrap-shape-null] [jkxzq][a-z] ...: a loop macro, or a text other than the deny's, at a null of the band`. Red by hand (lane r67u1, --every 50): both.
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.)
SAB_ID='S5995-walk-loop-admits-five-compares'
SAB_FILE='memfn/src/window_ren.c'
SAB_SUITES='simdfloor'
SAB_DESC='the one loop is written at walks of five compares, outside R-67'"'"'s band'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5995. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "[jkxzq][a-z]" | grep -q "_WL("; then echo FIVE-HAS-WL; else echo FIVE-NO-WL; fi; if "$PCREC" --features all -p rx --no-captures -o - --pattern "[jkxzq][a-z]" | grep -q "_WV("; then echo FIVE-WALKS; else echo FIVE-NO-WALK; fi'
SAB_REACH_EXPECT='FIVE-NO-WL
FIVE-WALKS'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='enum { WF_WALK_LOOP_CMPS = 4 };'
SAB_AFTER='enum { WF_WALK_LOOP_CMPS = 5 };   /* SABOTAGE S5995 */'
