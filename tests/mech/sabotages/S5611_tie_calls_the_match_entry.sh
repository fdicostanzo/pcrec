# S5611 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.2) -- the end walk's tie calls `_match` again on a split, so a search runs the VM and can give up.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5611-tie-calls-the-match-entry"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='the end walk'"'"'s tie calls `_match` again on a split, so a search runs the VM and can give up'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5611."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)(?:\\n|\\n\\n)?\$" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (entry && !dfa_writes_entries(cx) && tie && tie->u.finish.act == CAND_FIN_VERIFY) {'
SAB_AFTER='    if (false && entry && !dfa_writes_entries(cx) && tie && tie->u.finish.act == CAND_FIN_VERIFY) {   /* SABOTAGE S5611 */'
