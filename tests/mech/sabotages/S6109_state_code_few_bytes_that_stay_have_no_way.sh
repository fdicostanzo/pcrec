# A state whose few bytes that stay have no loop: they are one more of its ways, back to it.
# Witness `^(?:x|aa|bb|cc|dd|ee|ff)*$` on "xxaa": the second 'x' has to stay. No list of words, whose bytes that stay are a way for another reason (review r457, R-2: the lists this row had asked have no loop anywhere since row `table`). (That no way holds a byte of their class is asked by the hand machine `fewshared`, tests/core/state_code_check.c: without it that text does not compile.)
SAB_ID="S6109-state-code-few-bytes-that-stay-have-no-way"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the few bytes that stay beside many ways have neither a loop nor a way, and go where most bytes go'
SAB_DOC_FIGURE="docs/dev/lanes/walkerfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6109"
SAB_REACH=$'x=$("$PCREC" -p rx --features all -o - --pattern \'^(?:x|aa|bb|cc|dd|ee|ff)*$\') && grep -F \'switch (\' <<<"$x" >/dev/null && ! grep -F \'while (at\' <<<"$x" >/dev/null && echo REACH-NO-LOOP'
SAB_REACH_EXPECT="REACH-NO-LOOP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (f->way) pcrec_code_add('
SAB_AFTER=$'    if (f->way && !s->nway) pcrec_code_add(   /* SABOTAGE S6109 */'
