#!/usr/bin/env bash
# S4566 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- drop-islands' sets cell stops OR-ing the alt-island key, so the retry rebuilds the same island artifact
# Figure: bash tests/mech/run_sabotage_matrix.sh S4566 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4566-drop_islands_no_xkey'
SAB_FILE='src/core/compile.c'
SAB_SUITES='fallbacktable'
SAB_DESC='drop-islands sets cell stops OR-ing the alt-island key, so the retry rebuilds the same island artifact'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4566.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='false, true, FIT_COMP_KEEP, PCREC_XSET_INIT(ALT_ISLAND) },'
SAB_AFTER='false, true, FIT_COMP_KEEP, { 0 } },   /* SABOTAGE S4566 */'
