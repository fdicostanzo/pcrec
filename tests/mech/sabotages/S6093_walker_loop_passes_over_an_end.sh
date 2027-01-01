# Condition 4: the loop passes over what its state writes, and behind it an end that writes nothing leaves the last of
# those as the match's end. Witness `^(?:\n(?m:^))*` on two newlines.
SAB_ID="S6093-walker-loop-passes-over-an-end"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker forgets the ends its loop passed over'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6093"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^(?:\\\\n(?m:^))*\' | grep -F $\'do at++; while (\' >/dev/null && echo REACH-LOOP-WRITES'
SAB_REACH_EXPECT="REACH-LOOP-WRITES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'o->stay_writes = o->writes + 1;'
SAB_AFTER=$'o->stay_writes = 0 * (o->writes + 1);   /* SABOTAGE S6093 */'
