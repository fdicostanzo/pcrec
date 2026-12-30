#!/usr/bin/env bash
# S5993 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): the gcc arm reads the stop at `P[0]` in place of `P[d]` (r425 LOOP-3): at a d != 0 site the loop stops on the wrong byte. Detectors: wrap_shape_check.py --form walk-loop (suite simdfloor; its `[a-z]{2}[A-Z]` witness, d = 2; THE RED LINE `RX_MF1_WL: the gcc arm is not the design's literal`); outside mech, the census's guard-page answer leg at the d != 0 rows (r67_census.py --plants p93).
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.)
SAB_ID='S5993-walk-loop-stop-read-at-the-candidate'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the one loop reads its stop byte at the candidate itself, not at the stop'"'"'s offset'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5993. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "[a-z]{2}[A-Z]" | grep -q "rx_mf1_p\[2\] >= 65"; then echo WL-STOP-AT-D; else echo no-wl-stop-at-d; fi'
SAB_REACH_EXPECT='WL-STOP-AT-D'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (d) kb_printf(b, "%s[%d]", rc->P, d);'
SAB_AFTER='    if (d) kb_printf(b, "%s[%d]", rc->P, 0);   /* SABOTAGE S5993 */'
