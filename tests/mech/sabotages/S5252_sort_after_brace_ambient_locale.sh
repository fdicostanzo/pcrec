# S5252 — [r314 F7] a `sort` right behind a `{` runs under the ambient locale.
#
# The codegen suite's [K35] sweep read a command only at a line's start or behind
# `|`, `;`, `&` and `(`; three unguarded sorts stood behind a `{`, this one among
# them. S5167 holds the sweep's other half (a `comm`, outside a run_*.sh).
SAB_ID="S5252-sort-after-brace-ambient-locale"
SAB_FILE="scripts/gestalt"
SAB_SUITES="codegen"
SAB_DESC="gestalt's oldest() runs its sort without LC_ALL=C, right behind the function's opening brace"
SAB_COUNT=1
SAB_BEFORE='oldest() { LC_ALL=C sort -n |'
SAB_AFTER='oldest() { sort -n |'
