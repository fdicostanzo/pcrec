# The ladder row `walker-tables` is never taken: a small walk of `switch`es beside much other code leaves the DFA for its size, and a VM hybrid loses its prefilter.
# Seen by seq-wktab and its neighbours in tests/codegen/run_fallback_table.sh.
SAB_ID="S6164-walker-tables-row-never-asked"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC=$'the ladder never writes a walk of one start at a time with tables'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6164"
SAB_REACH=$'p="^.*(?:HOTFIX|ALARM|BREACH|CRASH|DENIED|ERROR|FATAL|GLITCH|PANICKED$(printf "|(a)%.0s" $(seq 820)))" && "$PCREC" -p rx --features all -o - --pattern "$p" | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLES'
SAB_REACH_EXPECT="REACH-TABLES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'return size_same_nodes_can_help(s->cx) && s->cx->job && s->cx->job->walk_switches;'
SAB_AFTER=$'return false && s->cx->job->walk_switches;   /* SABOTAGE S6164 */'
