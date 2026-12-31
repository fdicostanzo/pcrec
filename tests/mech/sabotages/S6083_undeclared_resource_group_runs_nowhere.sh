# S6083 (r446 F4, lane mechtrimfix) -- a resource block guarded by a name GROUPS_ALL does not hold runs
# under no selection, `make test` included. Witness: run_resource_tests.sh's `group`, which fails on it.
# The arm selects another group, so only that guard can see the plant.
SAB_ID="S6083-undeclared-resource-group-runs-nowhere"
SAB_FILE="tests/resource/run_resource_tests.sh"
SAB_SUITES="resource"
SAB_GROUPS="resource:census"
SAB_DESC='a resource block is guarded by a group name GROUPS_ALL does not declare: it runs under no selection'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6083."
SAB_COUNT=1
SAB_BEFORE='if group vlookbehind "'
SAB_AFTER='if group vlookbehindx "'
