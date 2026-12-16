#!/usr/bin/env bash
# S4585 ([FLAG-DEMOTE] C4, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the start table walk (cand_select) stops reading a row internal deny cell, so the start-pinned, end-minus-width and landing levers are no-ops
# Figure: bash tests/mech/run_sabotage_matrix.sh S4585 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4585-cand_select_ignores_xkey'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='searchpinned startlanding'
SAB_DESC='the start table walk (cand_select) stops reading a row internal deny cell, so the start-pinned, end-minus-width and landing levers are no-ops'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4585.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_denied(d, r->c.deny, r->c.xdeny)) continue;'
SAB_AFTER='        if (pcrec_flags_has(d.flags, r->c.deny)) continue;   /* SABOTAGE S4585 */'
