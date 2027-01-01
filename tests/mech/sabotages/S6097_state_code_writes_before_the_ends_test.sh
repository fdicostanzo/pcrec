# What a state writes before a byte is not for the end of the text. Witness `(?m)^[^c]*`, which does not match behind the last newline.
SAB_ID="S6097-state-code-writes-before-the-ends-test"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'a state writes the end for the next byte before it asks whether there is one'
SAB_DOC_FIGURE="docs/dev/lanes/walkerc_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6097"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'(?m)^[^c]*\' | grep -A1 -F $\'if (at == end) goto done;\' | grep -F $\'last = at;\' >/dev/null && echo REACH-TESTED'
SAB_REACH_EXPECT="REACH-TESTED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        write_if(w, at_end(w), s->end, false, "    ");'
SAB_AFTER=$'        write_ops(w, s->writes, "    "), write_if(w, at_end(w), s->end, false, "    ");   /* SABOTAGE S6097 */'
