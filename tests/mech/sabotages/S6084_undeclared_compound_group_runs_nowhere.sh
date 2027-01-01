# S6084 (r446 F4, lane mechtrimfix) -- S6083's twin for run_compound_unit.sh. Witness: its `group`.
SAB_ID="S6084-undeclared-compound-group-runs-nowhere"
SAB_FILE="tests/compound/run_compound_unit.sh"
SAB_SUITES="compound"
SAB_GROUPS="compound:measures"
SAB_DESC='a compound block is guarded by a group name GROUPS_ALL does not declare: it runs under no selection'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6084."
SAB_COUNT=1
SAB_BEFORE='if group G7 "'
SAB_AFTER='if group G7x "'
