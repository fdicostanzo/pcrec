#!/usr/bin/env bash
# S3375 (lane l1feat, 2026-11-19; span_arms L1, docs/design/span_arms.md §5.7 and
# §14.4 L1) -- W-RG (span_arms §5.7, REP through CAT): a copy's `rg` is laid end to end
# with the next copy instead of met with its first positions.
# Detector: the harness on tests/litscan/spanarms.rxt (both engines), libpcre2-8's answers.
SAB_ID="S3375-rep-copy-guard-end-to-end"
SAB_FILE="src/facts/req.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC='a repeat copy'\''s lookahead guard is laid end to end with the next copy, so `(?:abc(?=ab)){2}` claims `abcababc` and deletes `abcabc`'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l1feat_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3375."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''(?:abc(?=ab)){2}'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}6162636162636162\t'\'' && echo REACH-WRG'
SAB_REACH_EXPECT="REACH-WRG"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        o = rr_cat(w, b, o, set);'
SAB_AFTER='        { RbRuns bb = b; if (i && b.all && b.rg.n) { bb.head = bb.tail = bb.best = rn_app(b.head, b.rg); bb.rg = rn_none(); } o = rr_cat(w, bb, o, set); }   /* SABOTAGE S3375 */'
# RE-ANCHORED 2026-11-19 (lane l1ffix, review r55 A): `rr_pow`'s loop threads the copies' set; the plant
# sits on the per-copy `rr_cat` call inside it, same materialization of the guard.
# RE-AIMED 2026-12-01 (lane l2build, span_arms L2): the reach reads L2's run `abcabc ++ ab` (AHEAD's
# `head ++ rg`, the last copy's guard past the match end), was `abcabc`; the plant and detector are unchanged.
