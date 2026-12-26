# S5614 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.2) -- where the iterator needs no search body of its own, the split's search asks nothing about the caller's start.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5614-split-search-without-the-start-guard"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vmfree"
SAB_DESC='where the iterator needs no search body of its own, the split'"'"'s search asks nothing about the caller'"'"'s start'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5614."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!find) {
        pcrec_sb_puts(c, "    if (search_from > subject_length) return 0;\n");'
SAB_AFTER='    if (false) {   /* SABOTAGE S5614 */
        pcrec_sb_puts(c, "    if (search_from > subject_length) return 0;\n");'
