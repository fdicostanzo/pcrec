# S5955 ([ENG-TDFA] U4d-iv, lane capu4d4; docs/dev/lanes/capu4d4_report.md) -- a VM-free search kept without a match-here entry still writes the copy of the VM slots nobody calls.
# Detector: tests/compound/check_entries.py (generated code compiles with -Wall -Wextra -Werror: an unused static function; only the plain entry shape shows it, `static inline` hides it).
SAB_ID="S5955-unused-capture-copy"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compound"
SAB_DESC='a VM-free search kept without a match-here entry still writes the copy of the VM slots nobody calls'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5955."
SAB_REACH='A="$("$PCREC" --features all -p rx -o - --pattern "(foo)[a-z]*(bar)")"; echo "$A" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo "$A" | grep "^#define RX_VM_ENTRY_SHAPE \"plain\"" >/dev/null && echo REACH-PLAIN-SPLIT'
SAB_REACH_EXPECT="REACH-PLAIN-SPLIT"
SAB_EXPECT=COMPILE-CATCH
SAB_COUNT=1
SAB_BEFORE='    if (vm_reports_captures(cx)) {'
SAB_AFTER='    if (vm_reports_captures(cx) || true) {   /* SABOTAGE S5955 */'
