# Before the last newline the EOL view answers for a newline, and not for a byte of no context. Witness `^a(?m:$)\Z` on "a\n".
SAB_ID="S6106-walker-last-newline-read-as-a-plain-byte"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker asks whether a match ends before the last newline as if a plain byte stood there'
SAB_DOC_FIGURE="docs/dev/lanes/walkerfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6106"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^a(?m:$)\\\\Z\' | grep -F $\'{ at++; last = at - 1;\' >/dev/null && echo REACH-NEWLINE-END'
SAB_REACH_EXPECT="REACH-NEWLINE-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'walk_end(w, eol, w->newline, 1) };'
SAB_AFTER=$'walk_end(w, eol, UPC_PLAIN, 1) };   /* SABOTAGE S6106 */'
