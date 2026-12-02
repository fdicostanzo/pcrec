#!/usr/bin/env bash
# S3714 (lane l2fix, 2026-12-01; span_arms L2, review r140 CHECK-4, the coordinator's plant V1 narrowed) --
# AHEAD joins the HEAD to the right guard wherever the head is non-empty, the root `all` or not, at the
# tail's K: `ab\d?c(?=de)` states `abde` at K 3 (no match contains it) for `cde`, so the pre-check
# answers no match on `xab1cde` / `xabcde` (libpcre2: 1 5 / 1 4). An `all` root is unchanged (its head is
# its tail), and W-L9 (an EMPTY head) does not see it.
# Detector: tests/litscan/spanarms.rxt (the `ab\d?c(?=de)` blocks); also [facts-look]'s `ab\d?c(?=de)` cells.
SAB_ID="S3714-ahead-reads-nonempty-head"
SAB_FILE="src/facts/req.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC='TOP'\''s AHEAD row joins a non-empty head (not the tail) to the right guard on a root that is not one string, so the stated run is in no match'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2fix_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3714."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''ab\d?c(?=de)'\'' && grep -q '\''^#define RX_REQ_HANDOFF "3"$'\'' "$REACH_TMP/o.c" && echo REACH-CHECK4'
SAB_REACH_EXPECT="REACH-CHECK4"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    RbRun r = rn_app(root->tail, rb_top_rg(w, root));'
SAB_AFTER='    RbRun r = rn_app(root->head.n > 0 ? root->head : root->tail, rb_top_rg(w, root));   /* SABOTAGE S3714 */'
