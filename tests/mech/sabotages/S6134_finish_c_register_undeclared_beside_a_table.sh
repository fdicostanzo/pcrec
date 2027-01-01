# Beside a jump by a table gcc cannot see that a register is written before it is read, and warns (-Wmaybe-uninitialized).
# Seen by the compile of `^.*(error|warning|..)` under -Wall -Wextra -Werror in tests/core/state_code_check.py.
SAB_ID="S6134-finish-c-register-undeclared-beside-a-table"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="core"
SAB_DESC=$'the group walk of a list of words declares its registers without a value'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6134"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern \'^.*(error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'ptrdiff_t r0 = 0;\' >/dev/null && echo REACH-REGISTER'
SAB_REACH_EXPECT="REACH-REGISTER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'i, out.tables ? " = 0" : "");'
SAB_AFTER=$'i, "");   /* SABOTAGE S6134 */'
