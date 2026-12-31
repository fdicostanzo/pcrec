#!/usr/bin/env bash
# S5459 (K261, lane k261; docs/dev/lanes/k261_report.md) -- the marked forward machine's scan-edge pass is told that no prefilter writes its start states
# Detector: `(\B(?<=ab)\s+?$)` gets a scan edge on a state its prefilter's reseed writes, and the emitter's re-derivation
# refuses it (an internal error): tests/endmark/b3_rows.rxt's "K261 H" blocks and the form witness.
# Reach: the witness is a `tagged` hybrid on the clean tree, with the VM's search kept.
SAB_ID='S5459-marked-edges-ask-no-scan'
SAB_FILE='src/core/compile.c'
SAB_SUITES='endmark'
SAB_DESC='the scan-edge pass over the marked forward machine told that no prefilter writes a start state mid-scan'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5459.'
SAB_REACH='"$PCREC" --emit-facts --features all -fno-vm-free-search --pattern "(\\B(?<=ab)\\s+?$)" | grep -F "form=tagged" >/dev/null && echo REACH-FORM'
SAB_REACH_EXPECT='REACH-FORM'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_scanedge_dfa(cx, &job->dfa, pcrec_dfa_scan_state_written(cx, &job->dfa), true);'
SAB_AFTER='    pcrec_scanedge_dfa(cx, &job->dfa, false, true);   /* SABOTAGE S5459 */'
