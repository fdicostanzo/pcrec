# S5606 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.1) -- condition 6 dropped: a split that was refused is tried again, so the default artifact is never reached.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5606-split-retried-after-it-failed"
SAB_FILE="src/core/compile.c"
SAB_SUITES="vmfree"
SAB_DESC='condition 6 dropped: a split that was refused is tried again, so the default artifact is never reached'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5606."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (split_declines(&cx, labels)) {
                split_denied = true;'
SAB_AFTER='            if (split_declines(&cx, labels)) {
                split_denied = false;   /* SABOTAGE S5606 */'
