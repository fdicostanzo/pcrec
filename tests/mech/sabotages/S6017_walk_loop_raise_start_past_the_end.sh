#!/usr/bin/env bash
# S6017 -- R-12 (review r426 LOOP-1; walk_loop.md rev 2.2 §2.2): the gcc arm's start at a RAISE site (a core offset < 0, a leading `\b`) is `S + C` again, not `S + (C < N ? C : N)`: with N < |clo| (N = 0) it is a pointer past one past the end (C11 6.5.6p8). No byte is read and no answer moves, so no answer leg can see it (the census, the guard-page driver and gcc-16 -fsanitize=undefined,pointer-overflow all stay clean on the plant: docs/dev/lanes/r67loop1_report.md). Detector: wrap_shape_check.py --form walk-loop (suite simdfloor): its gcc-arm literal rebuilds the start from the use's own RAISE text, and the witness `\b[\xc7-\xff][A-Z]` must hold the clamped start at every target (THE RED LINE `RX_MF1_WL: the gcc arm is not the design's literal`, at the RAISE witness); outside mech, tests/memfn/walkloop_raise_check.py (SHAPE).
# (Lane r67loop1, 2026-12-30; id from main.) Red by hand (lane r67loop1, a plant build, --every 50): the RAISE witness at all 4 targets, 8 failures.
# Lane r69z1 (2027-01-02, R-1 (i)): REACH re-aimed, the witness only (plant and claim unchanged), at a d = w = 0 site with a REAL window test (the row admits no other since R-69 v2 landed at class z; the w > 0 witness keeps today's loop): `\b[\xc7-\xff]`, a RAISE site at d = w = 0 (wrap_shape_check.py's raise witness).
SAB_ID='S6017-walk-loop-raise-start-past-the-end'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the one loop'"'"'s start at a raised search is formed as S + C, past one past the end of a subject shorter than the raise'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6017. docs/dev/lanes/r67loop1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx -o - --pattern "\\b[\\xc7-\\xff]" | grep -q "if (rx_mf1_c < 1) rx_mf1_c = 1; RX_MF1_WL(" && "$PCREC" --features all -p rx -o - --pattern "\\b[\\xc7-\\xff]" | grep -qF "*rx_mf1_p = rx_mf1_s + (rx_mf1_c < rx_mf1_n ? rx_mf1_c : rx_mf1_n), "; then echo WL-RAISE-START; else echo no-wl-raise-start; fi'
SAB_REACH_EXPECT='WL-RAISE-START'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (wf_raises(w)) kb_printf(&start, "%s + (%s < %s ? %s : %s)", rc->S, rc->C, rc->N, rc->C, rc->N);'
SAB_AFTER='    if (wf_raises(w)) kb_printf(&start, "%s + %s", rc->S, rc->C);   /* SABOTAGE S6017 */'
