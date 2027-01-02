# Beside a jump by a table gcc cannot see that a register is written before it is read, and warns (-Wmaybe-uninitialized).
# The value is never read (every use lies behind a write), so no answer can show its absence: the register of a walk that jumps by a table
# has to begin with 0 in the text, which tests/core/state_code_check.py asks. The plant gives it another value, which gcc takes
# without a warning under -Wall -Wextra, so that the matrix's own compile of every artifact does not end first (review r457, R-2).
SAB_ID="S6134-finish-c-register-undeclared-beside-a-table"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="core"
SAB_DESC=$'the group walk of a list of words begins its registers with 1 in place of 0'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6134"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern \'^.*(error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'ptrdiff_t r0 = 0;\' >/dev/null && echo REACH-REGISTER'
SAB_REACH_EXPECT="REACH-REGISTER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'i, out.tables ? " = 0" : "");'
SAB_AFTER=$'i, out.tables ? " = 1" : "");   /* SABOTAGE S6134 */'
