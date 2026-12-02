#!/usr/bin/env bash
# S3717 (lane l2fix2, 2026-12-01; the manager's ruling l2fix R-3) -- BACK's `++ rg` clause reads the root's right
# guard directly instead of through `rb_top_rg`, so under `-fno-req-handoff` `(?<=foo)bar(?=baz)` lists
# `666f6f62617262617a` where L3 lists `666f6f626172` (the one condition bypassed by one row). NO ANSWER MOVES.
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the `-fno-req-handoff` `(?<=foo)bar(?=baz)` run cell.
SAB_ID="S3717-back-reads-rg-past-handoff"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP'\''s BACK row joins the root'\''s right guard without rb_top_rg, so it reaches past the match end under -fno-req-handoff'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2fix2_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3717."
SAB_REACH='"$PCREC" --features all -fno-req-handoff --emit-facts --pattern '\''(?<=foo)bar(?=baz)'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}666f6f626172\t'\'' && echo REACH-NRH-BACK'
SAB_REACH_EXPECT="REACH-NRH-BACK"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    RbRun rg = rb_top_rg(w, root);'
SAB_AFTER='    RbRun rg = root->rg;   /* SABOTAGE S3717 */'
