#!/usr/bin/env bash
# S5997 -- R-67 unit U1 (docs/design/memfn/walk_loop.md rev 2 §9): the loop macros' define (WT and the `#if` block) is written through the USE sink, into the statement in the function body, where no directive can stand (walk_loop.md §2.1, §4 leg (d)). Detectors: the compile (suite harness, scoped to tests/ucp, whose `\d`/`\s`/`\w` windows are walk sites: every such artifact fails to build) and wrap_shape_check.py --form walk-loop (suite simdfloor: the use is not the declared shape). THE RED LINES: the harness's per-case compile failures on tests/ucp and simdfloor's `not one use per defined site`.
# (Lane r67u1, 2026-12-30; id from main, walk_loop.md rev 2 §9's table.)
SAB_ID='S5997-walk-loop-block-through-the-use'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor harness'
SAB_HARNESS_TARGET='tests/ucp'
SAB_DESC='the loop macro'"'"'s #if block is written inside the matcher'"'"'s body, where it cannot compile'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5997. docs/dev/lanes/r67u1_report.md carries the lane run.'
SAB_REACH='if "$PCREC" --features all -p rx --no-captures -o - --pattern "\\d{8}" | grep -q "rx_mf1_f = 0; RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) rx_mf1_f ?"; then echo WL-USE-IN-STATEMENT; else echo NO-WL-USE-IN-STATEMENT; fi'
SAB_REACH_EXPECT='WL-USE-IN-STATEMENT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (w->loopslot->find(rc, &b)) return -1;'
SAB_AFTER='        if (wf_put(art, o, &b) || w->loopslot->define(art, rc, o) || (kb_init(&b, art->a), w->loopslot->find(rc, &b))) return -1;   /* SABOTAGE S5997 */'
