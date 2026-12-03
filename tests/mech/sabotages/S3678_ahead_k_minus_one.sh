#!/usr/bin/env bash
# S3678 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# AHEAD's K stated one less than `rn_tail_off` (r131 premise's control shape, W-L9's plant): the run is
# found one position late relative to its stated offset, so the forward re-entry moves past a match
# whose optional byte precedes the tail: `[a-z]?[a-z]a(?=bc)` on `zzabc` from 0 answers no match.
# Detector: tests/litscan/spanarms.rxt (W-L9 and `[0-9]?xyz(?=abc)`, default route).
SAB_ID="S3678-ahead-k-minus-one"
SAB_FILE="src/facts/req.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC='TOP'\''s AHEAD row states its run one position too early, so a forward re-entry passes a match'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3678."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''[a-z]?[a-z]a(?=bc)'\'' && grep -q '\''^#define RX_REQ_HANDOFF "1"$'\'' "$REACH_TMP/o.c" && echo REACH-WL9'
SAB_REACH_EXPECT="REACH-WL9"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    r.off = rn_tail_off(root->maxw, root->tail.n);'
SAB_AFTER='    r.off = rn_tail_off(root->maxw, root->tail.n) < PCREC_W_UNBOUNDED ? rn_tail_off(root->maxw, root->tail.n) - 1 : PCREC_W_UNBOUNDED;   /* SABOTAGE S3678 */'
# RE-ANCHORED 2026-12-01 (lane l2fix, review r140 CHECK-3: AHEAD's `all` branch folded, one `tail ++ rg` form at `rn_tail_off`; the plant now also moves an `all` root's K 0 to -1). Intent unchanged.
