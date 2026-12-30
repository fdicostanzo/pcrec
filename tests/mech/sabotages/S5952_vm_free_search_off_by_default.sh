# S5952 ([ENG-TDFA] U4d-iv, lane capu4d4; docs/design/dfa_engine/fixcap_design.md sections 4.7 and 9) -- the default is back off: no pattern takes the VM-free search.
# Detector: tests/captures/run_split.sh (its `movers` part asks a model that reads nothing of pcrec which patterns the default moves).
SAB_ID="S5952-vm-free-search-off-by-default"
SAB_FILE="src/core/axes.def"
SAB_SUITES="vmfree"
SAB_DESC='the default is back off: no pattern takes the VM-free search'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5952."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='PCREC_AXIS(PCREC_NO_VM_FREE_SEARCH, "-fno-vm-free-search", 0, "", PCREC_AXIS_DEFAULT_ON)'
SAB_AFTER='PCREC_AXIS(PCREC_NO_VM_FREE_SEARCH, "-fno-vm-free-search", 0, "", PCREC_AXIS_DEFAULT_OFF)   /* SABOTAGE S5952 */'
