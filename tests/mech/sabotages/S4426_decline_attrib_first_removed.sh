# S4426 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product's attrib_first cleared: the walk's last-fired rule lets an admission or ladder row's value hide the decline (r193 F3)
#
# Witness: The pins whose today's sequence fires another stamping row (declined-nullable-default / collapsed-prefilter) revert to that value.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4426
SAB_ID="S4426-decline-attrib-first-removed"
SAB_FILE="src/core/compile.c"
SAB_SUITES="declinepins"
SAB_DESC='decline-product'"'"'s attrib_first cleared: the walk'"'"'s last-fired rule lets an admission or ladder row'"'"'s value hide the decline (r193 F3) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4426."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|'"'"'B-zz13'"'"', '"'"'auto'"'"', '"'"'B'"'"'|1'
SAB_COUNT=1
SAB_BEFORE='      .cells = { { ESEL_DECLINED_LOOK_DFA, ESEL_DECLINED_LOOK_DFA }, PFLW_PASS, NULL, true },'
SAB_AFTER='      .cells = { { ESEL_DECLINED_LOOK_DFA, ESEL_DECLINED_LOOK_DFA }, PFLW_PASS, NULL, false },'
