#!/usr/bin/env bash
# S4587 ([FLAG-DEMOTE] C4, lane flagbuild2; docs/design/flag_demote_map.md rev 2.1 G7/G8) -- the rev-end form table denied row stops reading the rev-end-onewalk key, so the lever no longer selects the denied form
# Figure: bash tests/mech/run_sabotage_matrix.sh S4587 (the lane's cloud mech run; docs/dev/lanes/flagbuild2_report.md).
SAB_ID='S4587-revend_denied_ignores_xkey'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='endmark'
SAB_DESC='the rev-end form table denied row stops reading the rev-end-onewalk key, so the lever no longer selects the denied form'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4587.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ return pcrec_cx_xhas(cx, PCREC_XKEY(REV_END_ONEWALK)); }'
SAB_AFTER='{ (void)cx; return false; }   /* SABOTAGE S4587 */'
