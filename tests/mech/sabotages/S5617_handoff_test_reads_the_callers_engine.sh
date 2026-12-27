# S5617 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.7) -- whether the needed run hands its hit to the scan is asked of the match-here entries' engine, so a split loses the handoff.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5617-handoff-test-reads-the-callers-engine"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='whether the needed run hands its hit to the scan is asked of the match-here entries'"'"' engine, so a split loses the handoff'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5617."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(?:\\Gab|x)(cat)dog" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (cand_finish_of(cx, CAND_ASK_BODY) == CAND_ROUTE_VM && pcrec_dfa_needs_gseed(&cx->job->dfa) &&'
SAB_AFTER='    if (cand_finish_of(cx, CAND_ASK_CALLER) == CAND_ROUTE_VM && pcrec_dfa_needs_gseed(&cx->job->dfa) &&   /* SABOTAGE S5617 */'
