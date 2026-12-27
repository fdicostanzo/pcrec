# S5600 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.5) -- the public denial no longer wins over the lever: `-fno-vm-free-search` gives the split artifact.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5600-vm-free-search-deny-ignored"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="vmfree"
SAB_DESC='the public denial no longer wins over the lever: `-fno-vm-free-search` gives the split artifact'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5600."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_opt_has(cx->opt, PCREC_NO_VM_FREE_SEARCH)) return false;
    return pcrec_axis_on'
SAB_AFTER='    /* SABOTAGE S5600 */
    return pcrec_axis_on'
