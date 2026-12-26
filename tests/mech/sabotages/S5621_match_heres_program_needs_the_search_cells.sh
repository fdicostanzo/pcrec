# S5621 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.5 (the need of match-here)) -- the VM's hand needs the cells of a VM search on every route, so a split stamps an end window that its text does not have.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5621-match-heres-program-needs-the-search-cells"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='the VM'"'"'s hand needs the cells of a VM search on every route, so a split stamps an end window that its text does not have'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5621."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)\$" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    cand_path_visit(cx, &p, CAND_SLOT_LOCATE, p.locate);
    if (p.finish == CAND_ROUTE_VM) {'
SAB_AFTER='    cand_path_visit(cx, &p, CAND_SLOT_LOCATE, p.locate);
    for (int sl = 0; here == CAND_ROUTE_VM && sl < CAND_NSLOTS; sl++)   /* SABOTAGE S5621 */
        if (CAND_VM_ENTRY_CELLS & CN(sl)) cand_path_visit(cx, &p, (CandSlot)sl, CAND_ROUTE_VM);
    if (p.finish == CAND_ROUTE_VM) {'
