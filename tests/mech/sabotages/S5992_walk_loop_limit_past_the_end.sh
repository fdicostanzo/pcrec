#!/usr/bin/env bash
# S5992 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): the gcc arm's limit one byte too far (`L + 1`): the last candidate reads its stop one past N. Detectors: wrap_shape_check.py --form walk-loop (suite simdfloor; THE RED LINE `RX_MF1_WL: the gcc arm is not the design's literal`); outside mech, the census's guard-page answer leg (r67_census.py --plants p92: the `end` mode faults or moves at every compared row, r425 LOOP-1); `make test` only by heap luck.
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table. Re-anchored by lane r67loop1: the start is START, R-12.)
# R-69 (lane r69build; walk_bound.md rev 3 §6.4): the plant keeps its reason under the mend (L + 1 reads S[N]); REACH re-aimed to the stop byte's bound `S + N` at \\d{8} (d = 0).
# Lane r69z1 (2027-01-02, R-1 (i)): REACH re-aimed, the witness only (plant and claim unchanged), at a d = w = 0 site with a REAL window test (the row admits no other since R-69 v2 landed at class z; the w > 0 witness keeps today's loop): `\b[A-Z]`.
SAB_ID='S5992-walk-loop-limit-past-the-end'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the one loop'"'"'s limit lies one byte past the subject, so its last candidate reads past N'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5992. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\b[A-Z]" | grep -q "\*rx_mf1_l = rx_mf1_s + rx_mf1_n; for"; then echo WL-LIMIT; else echo no-wl-limit; fi'
SAB_REACH_EXPECT='WL-LIMIT'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    kb_printf(&g, "{ const unsigned char *%s = %s, *%s = %s; ", rc->P, start.p, rc->L, lim.p);'
SAB_AFTER='    kb_printf(&g, "{ const unsigned char *%s = %s, *%s = %s + 1; ", rc->P, start.p, rc->L, lim.p);   /* SABOTAGE S5992 */'
