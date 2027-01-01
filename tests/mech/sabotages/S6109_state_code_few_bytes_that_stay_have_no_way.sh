# A state whose few bytes that stay have no loop: they are one more of its ways, back to it.
# Witness "eerror": the second 'e' has to stay where "error" has begun. (That no way holds a byte of their class is asked by the hand machine `fewshared`, tests/core/state_code_check.c: without it that text does not compile.)
SAB_ID="S6109-state-code-few-bytes-that-stay-have-no-way"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the few bytes that stay beside many ways have neither a loop nor a way, and go where most bytes go'
SAB_DOC_FIGURE="docs/dev/lanes/walkerfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6109"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -cF $\'while (at < end\' | grep -qx 1 && echo REACH-ONE-LOOP'
SAB_REACH_EXPECT="REACH-ONE-LOOP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (f->way) pcrec_code_add('
SAB_AFTER=$'    if (f->way && !s->nway) pcrec_code_add(   /* SABOTAGE S6109 */'
