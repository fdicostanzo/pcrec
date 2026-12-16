#!/usr/bin/env bash
# S4567 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- the ladder's apply site drops the row's internal-key column, so drop-premul and drop-islands deny nothing internal
# Figure: bash tests/mech/run_sabotage_matrix.sh S4567 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4567-ladder_apply_skips_xdeny'
SAB_FILE='src/core/compile.c'
SAB_SUITES='fallbacktable'
SAB_DESC='the ladders apply site drops the rows internal-key column, so drop-premul and drop-islands deny nothing internal'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4567.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                                   &(const PcrecDenyWrite){ w->flags_or, w->xdeny_or });'
SAB_AFTER='                                   &(const PcrecDenyWrite){ w->flags_or, { 0 } });   /* SABOTAGE S4567 */'
