# S5956 ([ENG-TDFA] U4d-iv, lane capu4d4; docs/dev/lanes/capu4d4_report.md) -- the inlined body of a VM-free search is counted as the one caller of the scan under a plain entry shape, so a layout request is held for nothing.
# Detector: tests/partlayout/run_partlayout_tests.sh (the arms under --vm-entry-shape=1 on `(a)b`).
SAB_ID="S5956-split-body-counted-as-caller"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="partlayout"
SAB_DESC='the inlined body of a VM-free search is counted as the one caller of the scan under a plain entry shape, so a layout request is held for nothing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5956."
SAB_REACH='"$PCREC" --features all -p rx --vm-entry-shape=1 -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo REACH-SPLIT'
SAB_REACH_EXPECT="REACH-SPLIT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_fit_split(&cx->job->fit))
            cx->job->pl.owned_inline |='
SAB_AFTER='        if (pcrec_fit_split(&cx->job->fit) && false)   /* SABOTAGE S5956 */
            cx->job->pl.owned_inline |='
