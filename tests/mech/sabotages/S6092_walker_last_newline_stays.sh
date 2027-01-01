# Condition 3: a newline that leads back leaves the loop where the last one has a step of its own.
# Witness `^[^,]*$\n`.
SAB_ID="S6092-walker-last-newline-stays"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker loops over the last newline as over any other'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6092"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^[^,]*$\\\\n\' | grep -F $\'if (at + 1 == end && subject[at] == \' >/dev/null && echo REACH-LAST-NEWLINE'
SAB_REACH_EXPECT="REACH-LAST-NEWLINE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'if (eol >= 0 && pcrec_code_meet(o->stay, nl)) {'
SAB_AFTER=$'if (eol >= 0 && nl[0] && pcrec_code_meet(o->stay, nl)) {   /* SABOTAGE S6092: nl[0] is 0 */'
