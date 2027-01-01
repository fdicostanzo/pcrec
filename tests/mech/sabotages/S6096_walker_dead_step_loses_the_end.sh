# A dead step ends the attempt; an end may have been passed by then. Witness `^ab?` on "ab ".
SAB_ID="S6096-walker-dead-step-loses-the-end"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'a step of the `^` walker to a dead state gives up the end it has passed'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6096"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'return to >= 0 ? to : CODE_DONE;'
SAB_AFTER=$'return to >= 0 ? to : CODE_READ;   /* SABOTAGE S6096 */'
