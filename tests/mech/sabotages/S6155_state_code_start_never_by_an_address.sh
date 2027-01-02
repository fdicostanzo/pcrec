# gcc joins a plain goto of the start with the state's own jump, a `jmp` more for every byte that stays.
# Seen by the start of `^.*(?:error|..)` in tests/core/state_code_check.py (review r457 F7).
SAB_ID="S6155-state-code-start-never-by-an-address"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'no start enters a list of words by the address of its state'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6155"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *(at == end ? &&\' >/dev/null && echo REACH-ADDRESS'
SAB_REACH_EXPECT="REACH-ADDRESS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    return by_table(w, s) && stay_is_way(w, s, true);'
SAB_AFTER=$'    return by_table(w, s) && stay_is_way(w, s, true) && !w->list;   /* SABOTAGE S6155 */'
