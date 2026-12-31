# S5445 ([ENG-TDFA] U4c, lane capu4c; docs/design/dfa_engine/fixcap_design.md sections 4.4, 4.6) -- fixed groups move the whole artifact to the DFA although the caller did not ask for it and the VM can run the pattern.
# Detector: tests/captures/run_fixed_captures.sh (every group on every entry against libpcre2; the refusals' whole messages).
SAB_ID="S5445-full-move-unasked"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="fixedcaps"
SAB_DESC='fixed groups move the whole artifact to the DFA although the caller did not ask for it and the VM can run the pattern'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5445."
SAB_REACH='"$PCREC" -p rx -o "$REACH_TMP/o.c" --pattern "foo(bar)" && grep -q "^#define RX_ENGINE \"vm\"" "$REACH_TMP/o.c" && echo REACH-ON-THE-VM'
SAB_REACH_EXPECT="REACH-ON-THE-VM"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return fin_hosted(q) && q->fit->caps_verdict == CAPV_FIXED &&
           (q->cx->opt->engine == PCREC_ENGINE_DFA || !(q->fit->hosts & ENGM_VM));'
SAB_AFTER='    return fin_hosted(q) && q->fit->caps_verdict == CAPV_FIXED;   /* SABOTAGE S5445 */'
