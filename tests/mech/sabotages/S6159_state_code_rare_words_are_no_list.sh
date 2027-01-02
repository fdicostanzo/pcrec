# Lists of words in capitals, digits or Cyrillic ended as a DFA at 150 to 340 words, where the walker before took 200 to 600 (ruling R-5).
# Seen by the forms of eight of each in tests/core/state_code_check.py.
SAB_ID="S6159-state-code-rare-words-are-no-list"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'with byte rates a list of words of rare bytes is none'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6159"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:GET|POST|PUT|DELETE|HEAD|PATCH|TRACE|OPTIONS)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-CAPITALS'
SAB_REACH_EXPECT="REACH-CAPITALS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    w->rare = tells && hard * 2 <= many && choices * 4 > all;'
SAB_AFTER=$'    w->rare = false;   /* SABOTAGE S6159 */'
