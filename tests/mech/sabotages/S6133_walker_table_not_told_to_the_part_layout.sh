# gcc never copies a function that keeps the addresses of its labels: the walk says so, and row P2 holds the part.
SAB_ID="S6133-walker-table-not-told-to-the-part-layout"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="partlayout"
SAB_DESC=$'the `^` walk does not say that it holds a table of label addresses, and a control that asks for a copy writes text gcc refuses'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6133"
SAB_REACH=$'"$PCREC" --features all --part-layout=prefilter:inline --emit-facts --pattern \'^.*(error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'P2 not-copyable\' >/dev/null && echo REACH-P2'
SAB_REACH_EXPECT="REACH-P2"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        job->pl.uncopyable = true;'
SAB_AFTER=$'        job->pl.uncopyable = false;   /* SABOTAGE S6133 */'
