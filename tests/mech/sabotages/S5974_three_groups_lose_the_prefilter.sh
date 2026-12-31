# S5974 ([ENG-TDFA] U4d-iv, lane capu4d5; docs/dev/reviews/2026-12-30-r423-u4d4-switch-code.md) -- a pattern with exactly three groups gets no prefilter, so with and without the denial it keeps the VM's search.
# Detector: tests/captures/run_split.sh (split_unasked.tsv: the patterns the model calls fixed that were kept from its question).
SAB_ID="S5974-three-groups-lose-the-prefilter"
SAB_FILE="src/opt/select_engine.c"
SAB_SUITES="vmfree"
SAB_DESC='a pattern with exactly three groups gets no prefilter, so with and without the denial it keeps the VM'"'"'s search'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5974."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(a)(b)(c)" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo REACH-SPLIT'
SAB_REACH_EXPECT="REACH-SPLIT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pfa_default_scope(s) && pcrec_fact_empty_admits(s->cx);'
SAB_AFTER='    return pfa_default_scope(s) && (s->cx->ncap == 3 || pcrec_fact_empty_admits(s->cx));   /* SABOTAGE S5974 */'
