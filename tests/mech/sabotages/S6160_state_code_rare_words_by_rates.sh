# The rates call one way of nearly every state of such a list the likely one: asked state by state they leave it its switches.
# Seen by the forms of eight capitals and eight numbers in tests/core/state_code_check.py.
SAB_ID="S6160-state-code-rare-words-by-rates"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the states of a list of words of rare bytes jump by the table only where the rates call them hard to guess'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6160"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:GET|POST|PUT|DELETE|HEAD|PATCH|TRACE|OPTIONS)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-CAPITALS'
SAB_REACH_EXPECT="REACH-CAPITALS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'(w->rare ? ways_on(s) >= PCREC_WORDLIST_MIN_WAYS : spread(w, s))'
SAB_AFTER=$'(w->rare ? spread(w, s) : spread(w, s))   /* SABOTAGE S6160 */'
