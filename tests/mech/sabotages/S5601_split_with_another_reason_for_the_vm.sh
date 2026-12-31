# S5601 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.1) -- condition 1 dropped: a pattern the DFA cannot host for another reason than its captures is split.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5601-split-with-another-reason-for-the-vm"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="vmfree"
SAB_DESC='condition 1 dropped: a pattern the DFA cannot host for another reason than its captures is split'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5601."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(?>(a)(b))" | grep "^#define RX_VM_SEARCH \"vm\"" >/dev/null && echo REACH-ATOMIC-NOT-SPLIT'
SAB_REACH_EXPECT="REACH-ATOMIC-NOT-SPLIT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static bool fin_split(const FinAsk *q)
{
    return fin_hosted(q) && q->fit->caps_verdict == CAPV_FIXED &&
'
SAB_AFTER='static bool fin_split(const FinAsk *q)
{
    return q->fit->caps_verdict == CAPV_FIXED &&   /* SABOTAGE S5601 */
'
