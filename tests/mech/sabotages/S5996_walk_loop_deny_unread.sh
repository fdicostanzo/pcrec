#!/usr/bin/env bash
# S5996 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): the loop slot's row names no deny option, so `--memfn=no-walk-loop` still renders the loop macro. Not "default = denied", which an unread deny passes: the detector is wrap_shape_check.py --form walk-loop's clause (a) (suite simdfloor), a deny's artifact that holds the call. THE RED LINE: `moves=False calls=1 (the deny's artifact holds 1)`.
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.)
# Lane r69z1 (2027-01-02, R-1 (i)): REACH re-aimed, the witness only (plant and claim unchanged), at a d = w = 0 site with a REAL window test (the row admits no other since R-69 v2 landed at class z; the w > 0 witness keeps today's loop): `\b[A-Z]`, both probes.
SAB_ID='S5996-walk-loop-deny-unread'
SAB_FILE='memfn/src/window_ren.c'
SAB_SUITES='simdfloor'
SAB_DESC='the loop slot reports no deny option for its row, so --memfn=no-walk-loop compiles the default'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5996. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --memfn=no-walk-loop --pattern "\\b[A-Z]" | grep -q "_WL("; then echo DENY-IGNORED; else echo DENY-HONOURED; fi; if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\b[A-Z]" | grep -q "_WL("; then echo DEFAULT-WL; else echo DEFAULT-NO-WL; fi'
SAB_REACH_EXPECT='DENY-HONOURED
DEFAULT-WL'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return ren_loop[i].opt;'
SAB_AFTER='    (void)i; return NULL;   /* SABOTAGE S5996 */'
