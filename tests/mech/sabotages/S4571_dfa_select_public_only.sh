#!/usr/bin/env bash
# S4571 ([FLAG-DEMOTE] C1, lane flagbuild; docs/design/flag_demote_map.md rev 2.1 G8) -- DFA_SELECT reads the public deny word only, so the premul-table key no longer removes the premultiplied row
# Figure: bash tests/mech/run_sabotage_matrix.sh S4571 (the lane's cloud mech run; docs/dev/lanes/flagbuild_report.md).
SAB_ID='S4571-dfa_select_public_only'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='fallbacktable tunedial axesreg'
SAB_DESC='DFA_SELECT reads the public deny word only, so the premul-table key no longer removes the premultiplied row'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4571.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='!pcrec_denied((dn), dsr_->c.deny, dsr_->c.xdeny) && dsr_->c.applies(sel)))'
SAB_AFTER='!pcrec_denied((dn), dsr_->c.deny, NULL) && dsr_->c.applies(sel)))   /* SABOTAGE S4571 */'
