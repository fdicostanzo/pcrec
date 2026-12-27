# S5622 ([ENG-TDFA] U4d-iii, lane capu4d3fix; review r388 F2) -- a split's scan is ranked as though an attempt loop re-entered it (R3), so under --part-inline-rank=R3 it is forced inline.
# Detector: tests/captures/run_split.sh (the `rank` row of split_cases.tsv).
SAB_ID="S5622-split-scan-ranked-as-a-retrys"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="vmfree"
SAB_DESC='a split'"'"'s scan is ranked as a retry'"'"'s edge although a split has no attempt loop'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5622."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --part-inline-rank=R2 --pattern "x(ab)c{2,5}y" | grep "always_inline)) int rx_prefilter(" >/dev/null && echo REACH-SPLIT-SCAN-HAS-A-RANK'
SAB_REACH_EXPECT="REACH-SPLIT-SCAN-HAS-A-RANK"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                !pcrec_fit_split(&cx->job->fit) &&'
SAB_AFTER='                true &&   /* SABOTAGE S5622 */'
