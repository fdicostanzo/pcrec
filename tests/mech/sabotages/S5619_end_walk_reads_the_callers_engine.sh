# S5619 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.7) -- the backward walk's body asks the match-here entries' engine whether it ends the search, so a split's tie is not decided.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5619-end-walk-reads-the-callers-engine"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='the backward walk'"'"'s body asks the match-here entries'"'"' engine whether it ends the search, so a split'"'"'s tie is not decided'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5619."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(\\s\$){1,3}" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    bool entry = cand_finish_of(cx, CAND_ASK_BODY) != CAND_ROUTE_VM;'
SAB_AFTER='    bool entry = cand_finish_of(cx, CAND_ASK_CALLER) != CAND_ROUTE_VM;   /* SABOTAGE S5619 */'
