# S5616 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.1) -- a size refusal of a split is answered by the size term's own row first, so the failed attempt is no longer forgotten whole.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5616-decline-split-leaves-a-smaller-unroll"
SAB_FILE="src/core/compile.c"
SAB_SUITES="vmfree"
SAB_DESC='a size refusal of a split is answered by the size term'"'"'s own row first, so the failed attempt is no longer forgotten whole'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5616."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --encoding=utf8 --pattern "(\p{L}{4})x" | grep "^#define RX_VM_PREFILTER_WHY \"size cap" >/dev/null && echo REACH-SIZE-CAPPED'
SAB_REACH_EXPECT="REACH-SIZE-CAPPED"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return (labels & r->on) && r->applies(&(const FitSel){ .cx = cx });'
SAB_AFTER='    return (labels & r->on & ~FIT_L_SIZE) && r->applies(&(const FitSel){ .cx = cx });   /* SABOTAGE S5616 */'
