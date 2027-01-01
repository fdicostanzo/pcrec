# Review r445 F6: a jump at the range's end runs its list. The group step's ends write nothing: the machines `rangeway` and `rangenl` of
# tests/core/state_code_check.c do, in a range that ends before the text.
SAB_ID="S6082-state-code-end-drops-its-writes"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'at the text\'s end and before the last newline the walk goes on without the end\'s writes'
SAB_DOC_FIGURE="docs/dev/lanes/onewabfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6082"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'write_if(w, first[i].cond, first[i].go, false, ind);\n'
SAB_AFTER=$'write_if(w, first[i].cond, (CodeGo){ first[i].go.to, 0 }, false, ind);   /* SABOTAGE S6082 */\n'
