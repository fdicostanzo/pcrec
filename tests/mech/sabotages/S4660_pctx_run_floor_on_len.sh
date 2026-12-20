#!/usr/bin/env bash
# S4660 ([MEMFN] R-55 unit LC-1a, lane lc1a, 2026-12-19) -- pctx-run-floor-on-len:
# THE RUN'S 2-POSITION FLOOR READ OFF THE WIDENED SPAN'S `len`.
#
# WHAT IT BREAKS. landctx_design.md rev 3.1 "The statement" [r252 F2]: a run
# stating a context of w positions (`start` -w) has its OWN length L = `len` +
# `start`, and the floor "2 or more positions" is L's (kit_run_decide and
# run_part_terms read the run's own positions). The plant tests `len` again,
# today's spelling: w = 1 with L = 1, and w = 2 with L = 0 or 1, pass, and at
# L = 0 the by-value own view would point past the host's storage.
#
# WHERE IT IS SEEN. G2's presence family (memfn/tests/run_g2_pres.sh), the
# generator's LC-1a ctx table (g2_pres_gen.c ctx_table): the witnesses start -1
# len 2, start -2 len 2 and start -2 len 3 must be refused naming the run's OWN
# length; under the plant they are admitted (FAIL g2p ... a refusal not refused
# by its rule), so the generator's failures go red and the CTX_TABLE equality's
# `refused` (a count of PASSES, review r256 F4) falls below its table.
SAB_ID="S4660-pctx-run-floor-on-len"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="g2pres"
SAB_DESC="pres_run_check holds the run's 2-position floor on the widened span's len instead of its own length L = len + start, admitting a run of L 0 or 1 behind a context"
SAB_DOC_FIGURE="HAND-MEASURED by lane lc1a 2026-12-19 (docs/dev/lanes/lc1a_report.md \"Plants and mech\"). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S4660."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if ((int32_t)w->len + w->start < 2)'
SAB_AFTER='    if (w->len < 2)   /* SABOTAGE S4660 */'
SAB_REACH='TMPDIR="$REACH_TMP" bash "$TREE/memfn/tests/run_g2_pres.sh" --reach'
SAB_REACH_EXPECT="REACH-G2P-CTX-TABLE"
