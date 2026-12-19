# S4554 — [ENG-TDFA] U3 (review r240 F3, the coordinator's plant V1): the
# `pcrec_live_arm` DELIVERS arm, which src/opt/atomic.c calls LOAD-BEARING
# ([DD-13b.W1.3]), answers NONE: a delivering call is capture-transparent to
# both walkers, D stays empty, the composition's groups are all dead and the
# DFA takes a pattern whose delivered spans it cannot write
#
# THE DETECTOR is `run_facts_checks.sh` [facts-groups] (c), the composition
# ROUTES (selfcall, sitecall: want vm/6). No row planted this arm before r240.
SAB_ID="S4554-live-arm-delivers-arm-dropped"
SAB_FILE="src/opt/atomic.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] pcrec_live_arm: a delivering call answers NONE, so no walker collects its deliver_to slots and a delivering composition takes the DFA with every delivered span UNSET"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] (c) routes (selfcall, sitecall: want vm/6, got dfa/6; r240's V1 measured exactly this). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4554."
SAB_COUNT=1
SAB_BEFORE='        return a->u.call.delivers ? PCREC_LIVE_DELIVERS : PCREC_LIVE_NONE;'
SAB_AFTER='        return PCREC_LIVE_NONE;   /* SABOTAGE S4554 */'
