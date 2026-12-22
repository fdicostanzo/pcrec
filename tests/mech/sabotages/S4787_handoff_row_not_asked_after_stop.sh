#!/usr/bin/env bash
# S4787 (lane earlyrefuse2, 2026-12-21, review r274) -- an attempt stopped early does not say whether it would have carried the handoff rows, so `drop-handoff` never fires and the size term is never restarted.
#
# WHAT IT BREAKS. A pattern that fits only at K=1 without the handoff is refused.
#
# WHERE IT IS SEEN. tests/codegen/run_size_term.sh sections 3c and 10b (handoff row).
SAB_ID="S4787-handoff-row-not-asked-after-stop"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC='an attempt stopped early does not say whether it would have carried the handoff rows, so `drop-handoff` never fires and the size term is never restarted'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4787."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cx->job->req_handoff_vm = size_same_nodes_can_help(cx) && pcrec_req_handoff_in_vm(cx);'
SAB_AFTER='    /* SABOTAGE S4787 */'
