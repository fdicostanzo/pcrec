# The step over the last newline is the one of the EOL view. Witness `^[^,]*$\n`.
SAB_ID="S6094-walker-last-newline-steps-as-any"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker takes the last newline by its plain state\'s step'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6094"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^[^,]*$\\\\n\' | grep -F $\'if (at + 1 == end && subject[at] == \' >/dev/null && echo REACH-LAST-NEWLINE'
SAB_REACH_EXPECT="REACH-LAST-NEWLINE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'walk_to(d->st[eol].tr[nlcls])'
SAB_AFTER=$'walk_to(t->tr[nlcls])   /* SABOTAGE S6094 */'
