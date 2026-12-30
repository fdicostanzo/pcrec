# S5953 ([ENG-TDFA] U4d-iv, lane capu4d4; docs/design/dfa_engine/fixcap_design.md sections 4.7 and 9) -- a pattern with more than five groups does not take the VM-free search, though every group is at a fixed place.
# Detector: tests/captures/run_split.sh (its `movers` part asks a model that reads nothing of pcrec which patterns the default moves).
SAB_ID="S5953-split-not-taken-with-six-groups"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="vmfree"
SAB_DESC='a pattern with more than five groups does not take the VM-free search, though every group is at a fixed place'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5953."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(a)(b)(c)(d)(e)(f)" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='           fit->caps_verdict == CAPV_FIXED && cx->opt->engine != PCREC_ENGINE_VM &&'
SAB_AFTER='           fit->caps_verdict == CAPV_FIXED && cx->opt->engine != PCREC_ENGINE_VM &&
           cx->ncap <= 5 &&   /* SABOTAGE S5953 */'
