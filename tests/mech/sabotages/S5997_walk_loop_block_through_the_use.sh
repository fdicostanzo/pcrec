#!/usr/bin/env bash
# S5997 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): the loop macros' define (WT and the `#if` block) is written through the USE sink too, into the statement in the function body, on lines of its own (walk_loop.md §2.1: the `#if` stands at file scope, never in a body; D155 add. 1). The plant COMPILES, warning-clean (each directive begins its own line, and the second definition is token-identical), so no compile catches it and no answer moves. Detector: wrap_shape_check.py --form walk-loop (suite simdfloor). THE RED LINE: `text naming a loop macro, or R-67's condition line, lies outside the declared block and use`.
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table. Re-planted by lane r67loop1 (R-15): the first plant wrote the block mid-line, so every artifact failed to compile ('stray #'), which the matrix reads as an ANOMALY, not a catch. Red by hand (lane r67loop1, a plant build, --every 50): 56 failures, every walk-loop mover.)
# Lane r69z1 (2027-01-02, R-1 (i)): REACH re-aimed, the witness only (plant and claim unchanged), at a d = w = 0 site with a REAL window test (the row admits no other since R-69 v2 landed at class z; the w > 0 witness keeps today's loop): `\b[A-Z]`.
SAB_ID='S5997-walk-loop-block-through-the-use'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the loop macro'"'"'s #if block is written again inside the matcher'"'"'s body, where no directive may stand'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5997. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\b[A-Z]" | grep -q "rx_mf1_f = 0; RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) rx_mf1_f ?"; then echo WL-USE-IN-STATEMENT; else echo no-wl-use-in-statement; fi'
SAB_REACH_EXPECT='WL-USE-IN-STATEMENT'
# REACH's miss line is lower case (lane r67loop1): `grep -qF` reads each expect line as a SUBSTRING, so an upper-case `NO-<expect>` miss matched the expect and the probe could never fail.
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (w->loopslot->find(rc, &b)) return -1;'
SAB_AFTER='        if (wf_put(art, o, &b) || (o->puts(o->u, "\n"), w->loopslot->define(art, rc, o)) || (kb_init(&b, art->a), w->loopslot->find(rc, &b))) return -1;   /* SABOTAGE S5997 */'
