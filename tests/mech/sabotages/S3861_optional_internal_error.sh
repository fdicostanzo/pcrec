# S3861 -- [CHECKERS] r160 (lane u2c2fix, 2026-12-03): an internal error on the optional decline path (r160's variant V2: the state cap marked mandatory-only, so an optional machine at it is an internal error). Before r160 F-1 the record written ahead of the split laundered it into a silent DFA-to-VM retry under --engine=auto.
#
# Witness: tests/codegen/run_anchored_match.sh §4a (anchoredmatch): the over-ceiling
# rows (an optional match-here decline at the state cap) must compile on the
# DFA engine; the internal error refuses them.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3861
SAB_ID="S3861-optional-internal-error"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="anchoredmatch"
SAB_DESC='decline_kinds[DK_STATES].mandatory_only set: an optional machine at the state cap is an internal error on the decline path'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3861."
SAB_REACH_POP="tests/codegen/run_anchored_match.sh|ceil_case 'a\{1,4200\}' +search-filter|1"
SAB_COUNT=1
SAB_BEFORE='    [DK_STATES]    = { "states",        false, false, false, false, why_count, refuse_states, ADVICE },'
SAB_AFTER='    [DK_STATES]    = { "states",        false, true /* SABOTAGE S3861 */, false, false, why_count, refuse_states, ADVICE },'
