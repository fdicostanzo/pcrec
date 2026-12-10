#!/usr/bin/env bash
# S3716 (lane l2fix2, 2026-12-01; review r140 RESEED-1, the manager's ruling l2fix R-3) -- `rb_top_rg` drops its
# handoff test, so TOP joins a lookahead's bytes past the match end under `-fno-req-handoff`, where no handoff row
# pays for that run: `z(?=abc)` lists `7a616263` (the prefilter's longer needle, x1.26-1.29 the instructions of L3's
# run on a dense subject) where L3 lists none. NO ANSWER MOVES.
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the `-fno-req-handoff` `z(?=abc)` and `bar(?=baz)` cells.
SAB_ID="S3716-top-rg-ignores-handoff"
SAB_FILE="src/facts/req.c"
SAB_SUITES="facts"
SAB_DESC='TOP joins the right guard under -fno-req-handoff, so a run reaches past the match end where no handoff row takes it'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l2fix2_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3716."
SAB_REACH='"$PCREC" --features all -fno-req-handoff --emit-facts --pattern '\''z(?=abc)'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}none\t'\'' && echo REACH-NRH-RG'
SAB_REACH_EXPECT="REACH-NRH-RG"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return w->handoff ? root->rg : rn_none();'
SAB_AFTER='    (void)rn_none; return root->rg;   /* SABOTAGE S3716 */'
