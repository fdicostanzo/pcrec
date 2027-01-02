#!/usr/bin/env bash
# S5991 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): the gcc arm drops `__builtin_expect(.., 1)` on its not-a-stop test: answers and clang unchanged, gcc's layout free to move (the timing would see it), so only the declared shape can. Detector: wrap_shape_check.py --form walk-loop (suite simdfloor). THE RED LINE: `FAIL: [wrap-shape-byte] ...: RX_MF1_WL: the gcc arm is not the design's literal`.
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.)
# Lane r69z1 (2027-01-02, R-1 (i)): REACH re-aimed, the witness only (plant and claim unchanged), at a d = w = 0 site with a REAL window test (the row admits no other since R-69 v2 landed at class z; the w > 0 witness keeps today's loop): `\b[A-Z]`.
SAB_ID='S5991-walk-loop-hint-dropped'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the one loop'"'"'s not-a-stop test loses its hint, which no answer shows: only the literal declared shape can'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5991. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\b[A-Z]" | grep -q "__builtin_expect(!(((\*rx_mf1_p >= 65"; then echo WL-HINT; else echo no-wl-hint; fi'
SAB_REACH_EXPECT='WL-HINT'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(&g, "for (; %s < %s; %s++) { if (__builtin_expect(!(%s), 1)) continue; ", rc->P, rc->L, rc->P, st.p);'
SAB_AFTER='    kb_printf(&g, "for (; %s < %s; %s++) { if (!(%s)) continue; ", rc->P, rc->L, rc->P, st.p);   /* SABOTAGE S5991 */'
