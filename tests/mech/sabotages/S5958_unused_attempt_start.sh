# S5958 ([ENG-TDFA] U4d-iv, lane capu4d5; docs/dev/reviews/2026-12-30-r423-u4d4-switch-code.md) -- a VM-free search kept without a match-here entry still writes the start of an attempt nobody calls.
# Detector: tests/compound/check_entries.py (generated code compiles with -Wall -Wextra -Werror: an unused static function, on the plain entry shape).
SAB_ID="S5958-unused-attempt-start"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compound"
SAB_DESC='a VM-free search kept without a match-here entry still writes the start of an attempt nobody calls'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5958."
SAB_REACH='A="$("$PCREC" --features all -p rx -o - --pattern "(foo)[a-z]*(bar)")"; echo "$A" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo "$A" | grep "^#define RX_VM_ENTRY_SHAPE \"plain\"" >/dev/null && echo REACH-PLAIN-SPLIT'
SAB_REACH_EXPECT="REACH-PLAIN-SPLIT"
SAB_EXPECT=COMPILE-CATCH
SAB_COUNT=1
SAB_BEFORE='    if (vm_makes_attempts(cx)) {'
SAB_AFTER='    if (vm_makes_attempts(cx) || true) {   /* SABOTAGE S5958 */'
