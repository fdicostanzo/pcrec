# A state whose few bytes that stay are one more of its ways: not where a way holds a byte of their class, since a `switch` is over classes.
# Witness: the hand machine `fewshared` (tests/core/state_code_check.c): the `switch` would name one class twice, which no compiler takes.
# In a walker's record that '\n' goes back to the same state, so the two ways are one and the text is right without the test; only a hand machine shows it.
SAB_ID="S6109-state-code-few-bytes-stay-by-a-way-of-a-split-class"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the few bytes that stay are sent back by the `switch` also where a way holds a byte of their class'
SAB_DOC_FIGURE="docs/dev/lanes/walkerfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6109"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern $\'^(?:[x\\n]|aa|bb|cc|dd|ee|ff)*$\' | grep -F $\'while (at < end && subject[at] == 120) at++;\' >/dev/null && echo REACH-SPLIT-CLASS'
SAB_REACH_EXPECT="REACH-SPLIT-CLASS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'                if (pcrec_code_meet(s->way[i].in, w->m->cls[c])) return false;'
SAB_AFTER=$'                if (pcrec_code_meet(s->way[i].in, w->m->cls[c])) return true;   /* SABOTAGE S6109 */'
