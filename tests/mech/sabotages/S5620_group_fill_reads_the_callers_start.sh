# S5620 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.7 (r371 F4)) -- a group's place is written through `search_from`, which is the reverse pass's floor by then; the sum is the same, so no answer moves.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5620-group-fill-reads-the-callers-start"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="vmfree"
SAB_DESC='a group'"'"'s place is written through `search_from`, which is the reverse pass'"'"'s floor by then; the sum is the same, so no answer moves'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5620."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(?i)error: (.*)" | grep "^#define RX_VM_SEARCH" >/dev/null && echo REACH-VM-ARTIFACT-UNDER-LEVER'
SAB_REACH_EXPECT="REACH-VM-ARTIFACT-UNDER-LEVER"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='v = pcrec_sb_fragf(&cx->arena, "(ptrdiff_t)%s", from_start ? s->start : s->end);'
SAB_AFTER='v = pcrec_sb_fragf(&cx->arena, "(ptrdiff_t)(search_from + (%s - search_from))", from_start ? s->start : s->end);   /* SABOTAGE S5620 */'
