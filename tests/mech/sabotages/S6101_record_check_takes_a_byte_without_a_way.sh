# A machine whose customer says that any byte can come leaves none out of a state. The broken records of state_code_check.c.
SAB_ID="S6101-record-check-takes-a-byte-without-a-way"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the record check lets a byte have no way where any can come'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6101"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'return count(all, 0, 255) == 256;'
SAB_AFTER=$'return count(all, 0, 255) <= 256;   /* SABOTAGE S6101 */'
