# S5959 ([ENG-TDFA] U4d-iv, lane capu4d5; docs/dev/reviews/2026-12-30-r423-u4d4-switch-code.md) -- the VM body of a VM-free search kept without a match-here entry is not marked unused, though nobody calls it.
# Detector: tests/compound/check_entries.py (generated code compiles with -Wall -Wextra -Werror: an unused static function, on the plain entry shape).
SAB_ID="S5959-uncalled-body-not-marked-unused"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compound"
SAB_DESC='the VM body of a VM-free search kept without a match-here entry is not marked unused, though nobody calls it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5959."
SAB_REACH='A="$("$PCREC" --features all -p rx -o - --pattern "(foo)[a-z]*(bar)")"; echo "$A" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo "$A" | grep "^#define RX_VM_ENTRY_SHAPE \"plain\"" >/dev/null && echo REACH-PLAIN-SPLIT'
SAB_REACH_EXPECT="REACH-PLAIN-SPLIT"
SAB_EXPECT=COMPILE-CATCH
SAB_COUNT=1
SAB_BEFORE='        .ai_body = vm_body_called(cx) ? en->ai_body'
SAB_AFTER='        .ai_body = vm_body_called(cx) || true ? en->ai_body   /* SABOTAGE S5959 */'
