# S5551 -- [caret U-A3] the scan-choice row `pinned` asks the anchor of the text and not of what a call runs.
#
# WHAT IT BREAKS. `(?<n>^a){0}(?&n)b` begins a one-pass search it does not need (r383 F2). The machine's own walk
# then ends that run (`one-attempt`), so what is lost is one compile, never the one attempt: the check reads the lever's line.
#
# WHERE IT IS SEEN. tests/codegen/run_fallback_table.sh section (g): one_pass_caret_check.py, SHAPES.
SAB_ID="S5551-pinned-does-not-follow-a-call"
SAB_FILE="src/opt/scan_choice.c"
SAB_SUITES="fallbacktable"
SAB_DESC='the scan-choice row `pinned` asks the anchor of the text and not of what a call runs'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5551."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_start_anchor_all(q->root) ||'
SAB_AFTER='/* SABOTAGE S5551 */     return pcrec_start_anchor(q->root) == PCREC_SANCH_BOT ||'
