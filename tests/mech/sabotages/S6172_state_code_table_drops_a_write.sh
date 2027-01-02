# A way that writes is sent by a table of labels to the state's own label, past its write: a large walk forgets where a match ended (`^(?:x{2,5}\n|[^\n]{1,10}\b)*`).
# Seen by that pattern in tests/assertions/walker_ends.rxt.
SAB_ID="S6172-state-code-table-drops-a-write"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="assertions"
SAB_DESC=$'a table jumps past the write of its way'
SAB_DOC_FIGURE="docs/dev/lanes/walkfin_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6172"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^(?:x{2,5}\\n|[^\\n]{1,10}\\b)*\' | grep -F \'_w2: last = at - 1;\' >/dev/null && echo REACH-STOP'
SAB_REACH_EXPECT="REACH-STOP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'k ? ", " : "", label(w, g.to), write_suffix(w, g));'
SAB_AFTER=$'k ? ", " : "", label(w, g.to), "");   /* SABOTAGE S6172 */'
