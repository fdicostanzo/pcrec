#!/usr/bin/env bash
# S4586 ([FLAG-DEMOTE] C4, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the anchored-machine build stops reading the anchored-dfa key, so the lever is a no-op
# Figure: bash tests/mech/run_sabotage_matrix.sh S4586 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4586-anchored_build_ignores_xkey'
SAB_FILE='src/core/compile.c'
SAB_SUITES='anchoredmatch anchdiff'
SAB_DESC='the anchored-machine build stops reading the anchored-dfa key, so the lever is a no-op'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4586.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_cx_xhas(cx, PCREC_XKEY(ANCHORED_DFA))) return;'
SAB_AFTER='    if (0) return;   /* SABOTAGE S4586 */'
