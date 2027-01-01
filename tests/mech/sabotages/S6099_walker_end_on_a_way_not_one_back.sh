# An end that the next byte decides is written behind that byte. Witness `^a+\b`. S4090 and S4120 hold the distance.
SAB_ID="S6099-walker-end-on-a-way-not-one-back"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the `^` walker writes an end that the next byte decides at the place behind that byte'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6099"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^a+\\\\b\' | grep -F $\'last = at - 1;\' >/dev/null && echo REACH-DUE'
SAB_REACH_EXPECT="REACH-DUE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'walk_end(w, s, upc_of_class(d, c), 1) : 0;'
SAB_AFTER=$'walk_end(w, s, upc_of_class(d, c), 0) : 0;   /* SABOTAGE S6099 */'
