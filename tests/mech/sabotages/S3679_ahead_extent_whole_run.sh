#!/usr/bin/env bash
# S3679 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# AHEAD's own extent `hi = r.n` (review r132 AHEADHI-10): `bar(?=baz)`'s consumed extent becomes
# `[0,6)`, so RX_REQ_BYTE may name `z` (122), outside req_set {97,98,114}: reqcube_check.py check 4.
# NO ANSWER MOVES. `run_pin` is NOT a detector (EXTENT-1).
# Detector: tests/codegen/reqcube_check.py (WIT row ws4b) via run_codegen_tests.sh.
SAB_ID="S3679-ahead-extent-whole-run"
SAB_FILE="src/facts/req.c"
SAB_SUITES="codegen"
SAB_DESC='TOP'\''s AHEAD row states its lookahead bytes as consumed, so RX_REQ_BYTE may name a byte no match consumes'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3679."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''bar(?=baz)'\'' && grep -q '\''^#define RX_REQ_BYTE "98"$'\'' "$REACH_TMP/o.c" && grep -q '\''^#define RX_REQ_HANDOFF "0"$'\'' "$REACH_TMP/o.c" && echo REACH-WS4B'
SAB_REACH_EXPECT="REACH-WS4B"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return (RbCand){ r, 0, root->tail.n };'
SAB_AFTER='    return (RbCand){ r, 0, r.n };   /* SABOTAGE S3679 */'
# RE-ANCHORED 2026-12-01 (lane l2fix, review r140 CHECK-3: the dead `hi` clip folded to `tail.n`). Intent unchanged.
