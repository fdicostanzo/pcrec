# S6013 -- the finisher is written past its one writer, through another pointer.
SAB_ID="S6013-second-writer-of-the-finisher"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='the finisher is written past its one writer, through another pointer'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6013."
SAB_REACH='"$PCREC" -p rx -o - --pattern "a(b)" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-FINISHER'
SAB_REACH_EXPECT="REACH-FINISHER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    fit.engine_sel = esel_of(cx, &fit);
'
SAB_AFTER='    fit.engine_sel = esel_of(cx, &fit);
    { EngineFit *late = &fit; late->chosen = fit.by[0]->finishes; }   /* SABOTAGE S6013 */
'
