# S5605 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.1) -- condition 5 dropped: `--engine=vm -fprefilter` gives a search with no VM in it.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5605-split-where-the-caller-named-the-vm"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="vmfree"
SAB_DESC='condition 5 dropped: `--engine=vm -fprefilter` gives a search with no VM in it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5605."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           fit->caps_verdict == CAPV_FIXED && cx->opt->engine != PCREC_ENGINE_VM &&'
SAB_AFTER='           fit->caps_verdict == CAPV_FIXED &&   /* SABOTAGE S5605 */'
