# S6011 -- the captures row gives no reason for the VM, so the artifact says it was asked for.
SAB_ID="S6011-captures-row-gives-no-reason"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="core"
SAB_DESC='the captures row gives no reason for the VM, so the artifact says it was asked for'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6011."
SAB_REACH='"$PCREC" -p rx -o - --pattern "a(b|c)+d" | grep "^#define RX_ENGINE_WHY" >/dev/null && echo REACH-VM-WHY'
SAB_REACH_EXPECT="REACH-VM-WHY"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        const bool fired = !(ans.mask & ENGM_DFA) ||
                           (row->rec == REC_CAPTURES && ans.value >= CAPV_FIXED);'
SAB_AFTER='        const bool fired = !(ans.mask & ENGM_DFA);   /* SABOTAGE S6011 */'
