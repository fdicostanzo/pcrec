# S5608 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.3) -- the split's scan is built with the lookarounds erased, so it accepts what the pattern does not.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5608-split-searches-the-erased-lowering"
SAB_FILE="src/core/compile.c"
SAB_SUITES="vmfree"
SAB_DESC='the split'"'"'s scan is built with the lookarounds erased, so it accepts what the pattern does not'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5608."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "((?<!a|bc)z)" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='const NfaLower *exact_lo = cx.job->fit.search == ENGM_DFA'
SAB_AFTER='const NfaLower *exact_lo = cx.job->fit.chosen == ENGM_DFA   /* SABOTAGE S5608 */'
