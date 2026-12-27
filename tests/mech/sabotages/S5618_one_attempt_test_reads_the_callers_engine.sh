# S5618 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.7) -- whether a search makes one attempt is asked of the match-here entries' engine, so an anchored split searches for its needed run first.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5618-one-attempt-test-reads-the-callers-engine"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='whether a search makes one attempt is asked of the match-here entries'"'"' engine, so an anchored split searches for its needed run first'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5618."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "^(ab)" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static bool req_route_one_attempt(Ctx *cx)
{
    if (cand_finish_of(cx, CAND_ASK_BODY) == CAND_ROUTE_VM) {'
SAB_AFTER='static bool req_route_one_attempt(Ctx *cx)
{
    if (cand_finish_of(cx, CAND_ASK_CALLER) == CAND_ROUTE_VM) {   /* SABOTAGE S5618 */'
