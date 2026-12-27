# S5615 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.5) -- `<PREFIX>_VM_SEARCH` reads "vm" on a split, so nothing says that the VM finishes no search.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5615-split-not-stamped"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vmfree"
SAB_DESC='`<PREFIX>_VM_SEARCH` reads "vm" on a split, so nothing says that the VM finishes no search'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5615."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='pcrec_sb_stamp_str(c, v->up, "VM_SEARCH", pcrec_fit_split(&job->fit) ? "dfa" : "vm");'
SAB_AFTER='pcrec_sb_stamp_str(c, v->up, "VM_SEARCH", "vm");   /* SABOTAGE S5615 */'
