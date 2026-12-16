#!/usr/bin/env bash
# S4579 ([FLAG-DEMOTE] C2, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- MRL pruning stops reading the length-prune key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4579 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4579-mrl_ignores_xkey'
SAB_FILE='src/gen/emit_vm.c'
SAB_SUITES='mrldiff'
SAB_DESC='MRL pruning stops reading the length-prune key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4579.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    v->mrl     = !pcrec_cx_xhas(cx, PCREC_XKEY(LENGTH_PRUNE));'
SAB_AFTER='    v->mrl     = true;   /* SABOTAGE S4579 */'
