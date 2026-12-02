#!/usr/bin/env bash
# S3680 (lane l2build, 2026-12-01; span_arms L2, docs/design/span_arms.md §14.4 L2 Tests, review r131/r132) --
# AHEAD's `tail ++ rg` keeps the LAST 32 positions (`rn_pre`) instead of the first (W-T2/W-T2a,
# span_arms §5.7): `a^20(?=b^5 z b^14)` states `a^12 b^5 z b^14` at 0, truly at 8, so the pre-check's
# verify around `z` lands 8 bytes late and the body answers no match.
# Detector: tests/litscan/spanarms.rxt (W-T2a, default route); also [facts-look]'s W-T2 cell.
SAB_ID="S3680-ahead-join-keeps-last"
SAB_FILE="src/facts/req.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC='TOP'\''s AHEAD row keeps the last positions of tail ++ rg, so a truncated run is stated at the wrong K'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2build_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3680."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''aaaaaaaaaaaaaaaaaaaa(?=bbbbbzbbbbbbbbbbbbbb)'\'' && grep -q '\''^#define RX_REQ_HANDOFF "0"$'\'' "$REACH_TMP/o.c" && echo REACH-WT2A'
SAB_REACH_EXPECT="REACH-WT2A"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    RbRun r = rn_app(root->tail, rb_top_rg(w, root));'
SAB_AFTER='    RbRun r = rn_pre(root->tail, rb_top_rg(w, root));   /* SABOTAGE S3680 */'
# RE-ANCHORED 2026-12-01 (lane l2fix, review r140 CHECK-3: AHEAD's `all` branch folded, the join reads `root->tail`). Intent unchanged.
