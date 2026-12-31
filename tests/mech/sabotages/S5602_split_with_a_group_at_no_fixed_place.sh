# S5602 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.1) -- condition 2 dropped: a pattern with a group at no fixed place is taken by the split row, and the compile is refused (finisher row 'split' leaves the groups unwritten).
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5602-split-with-a-group-at-no-fixed-place"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="vmfree"
SAB_DESC='condition 2 dropped: a pattern with a group at no fixed place is taken by the split row, and the compile is refused'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5602."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(a|bc)(d)*e" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static bool fin_split(const FinAsk *q)
{
    return fin_hosted(q) && q->fit->caps_verdict == CAPV_FIXED &&
'
SAB_AFTER='static bool fin_split(const FinAsk *q)
{
    return fin_hosted(q) &&   /* SABOTAGE S5602 */
'
