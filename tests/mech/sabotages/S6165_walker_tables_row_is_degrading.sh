# The row gives nothing up, so --size-cap=refuse must not deny it: a list of words that shipped as a DFA under the switch would be refused.
# Seen by seq-wktabref in tests/codegen/run_fallback_table.sh.
SAB_ID="S6165-walker-tables-row-is-degrading"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC=$'the row walker-tables is denied by --size-cap=refuse'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6165"
SAB_REACH=$'p="^.*(?:HOTFIX|ALARM|BREACH|CRASH|DENIED|ERROR|FATAL|GLITCH|PANICKED$(printf "|(a)%.0s" $(seq 820)))" && "$PCREC" -p rx --features all -o - --pattern "$p" | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLES'
SAB_REACH_EXPECT="REACH-TABLES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'.name = "walker-tables",      .deny = 0, .degrading = false, .fof = FIT_FOF_OUT,'
SAB_AFTER=$'.name = "walker-tables",      .deny = 0, .degrading = true,  .fof = FIT_FOF_IN, /* SABOTAGE S6165 */'
