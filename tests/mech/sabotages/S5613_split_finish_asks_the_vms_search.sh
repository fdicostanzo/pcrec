# S5613 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.2, 4.5) -- the VM's program is asked for a search it does not finish, so its two hands are asked again (no artifact moves, the check build's records do).
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5613-split-finish-asks-the-vms-search"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='the VM'"'"'s program is asked for a search it does not finish, so its two hands are asked again (no artifact moves, the check build'"'"'s records do)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5613."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)b" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const bool search = cand_finish_of(cx, CAND_ASK_BODY) == CAND_ROUTE_VM;
    const CandRow *r[3]'
SAB_AFTER='    const bool search = true;   /* SABOTAGE S5613 */
    const CandRow *r[3]'
