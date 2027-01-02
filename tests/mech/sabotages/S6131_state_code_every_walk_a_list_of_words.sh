# A filter over lines has a few states that are hard to guess; a table for those was measured dearer, so the walk is asked.
# Seen by forms in tests/core/state_code_check.py, among them `^(?:kern|user|mail|daemon)\.(?:..)`, a table where no list is, and every
# list that is one by the number of ways, a `switch` then (not by `^(?:.*&.*ERROR.*&~.*healthcheck.*)$`, where no state is hard to guess).
SAB_ID="S6131-state-code-every-walk-a-list-of-words"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a walk is a list of words as soon as one of its states is hard to guess'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6131"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLE'
SAB_REACH_EXPECT="REACH-TABLE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    return tells ? hard * 2 > all || w->wide : many * 2 > all && words;'
SAB_AFTER=$'    return hard > 0;   /* SABOTAGE S6131 */'
# The count that saves asking for the rates has to let the walk through too.
SAB_FILE2="src/gen/state_code.c"
SAB_COUNT2=1
SAB_BEFORE2=$'    const bool tells = (many * 2 > all || words) && rates_tell(w);'
SAB_AFTER2=$'    const bool tells = many > 0 && rates_tell(w);'
