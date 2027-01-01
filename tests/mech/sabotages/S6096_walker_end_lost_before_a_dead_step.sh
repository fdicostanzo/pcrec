# A dead step ends the attempt, and the end passed just before it counts. Witness `^ab?` on "a" and another byte.
SAB_ID="S6096-walker-end-lost-before-a-dead-step"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker forgets the end at a state from which the byte leads nowhere'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6096"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^ab?\' | grep -F $\'    last = at;\' >/dev/null && echo REACH-WRITE'
SAB_REACH_EXPECT="REACH-WRITE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'if (!split) o->writes = walk_end(w, s, UPC_PLAIN, 0);'
SAB_AFTER=$'if (!split && t->tr[nlcls] >= 0) o->writes = walk_end(w, s, UPC_PLAIN, 0);   /* SABOTAGE S6096 */'
