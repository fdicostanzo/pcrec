# S5604 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.1) -- condition 4 dropped: a prefilter that accepts more than the pattern ends the search.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5604-split-on-a-collapsed-prefilter"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="vmfree"
SAB_DESC='condition 4 dropped: a prefilter that accepts more than the pattern ends the search'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5604."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "x([a-z]{3})y" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           pcrec_axis_on(q->cx->opt->flags, PCREC_NO_VM_FREE_SEARCH, 0) &&
           q->fit->prefilter && !pcrec_prefilter_collapses(q->fit);'
SAB_AFTER='           pcrec_axis_on(q->cx->opt->flags, PCREC_NO_VM_FREE_SEARCH, 0) &&
           q->fit->prefilter;   /* SABOTAGE S5604 */'
