# S5446 ([ENG-TDFA] U4c, lane capu4c2; review r364 F2) -- the fixed-group fill writes without its NULL guard, so a search with `caps == NULL` (match_api.md §3.1¶5) writes through it.
# Detector: tests/captures/run_fixed_captures.sh (fixed_drv.c makes every call again with NULL).
SAB_ID="S5446-fixed-fill-null-guard-removed"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="fixedcaps"
SAB_DESC='the fixed-group fill writes without its NULL guard, so a search with a NULL capture array writes through it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5446."
SAB_REACH='"$PCREC" --features all --engine=dfa -p rx -o - --pattern "x(a)b" | grep -F "if (capture_spans) {" >/dev/null && echo REACH-GUARDED-FILL'
SAB_REACH_EXPECT="REACH-GUARDED-FILL"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (guarded)
        pcrec_sb_printf(c, "%sif (%s) {\n", ind, s->spans);'
SAB_AFTER='    if (guarded)
        pcrec_sb_printf(c, "%s{%.0s\n", ind, s->spans);   /* SABOTAGE S5446 */'
