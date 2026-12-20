#!/usr/bin/env bash
# S3048 -- R-38 K38-2 fix round (review 2026-11-11 r1 k382 F15; lane k382fix), S449's successor.
# THE K66 WHOLE RUN's MASK DROPPED AT THE STATEMENT: src/gen/emit_dfa.c req_pres_spans states each
# run position as the cube (whole[j], 0xFF) instead of (whole[j], whole_mask[j]), so a caseless
# run is stated exact: the run part compares T alone (an unmasked compare, a false NOMATCH on a
# subject holding the other member) and the pair position scans one stream.
# Detector: tests/codegen/reqcube_check.py (test-codegen): the k66 witness
# `(x?)(?i:abcdefghijkl)\1` (its words spell K=ff.., not the fact's K; the pair position scans one
# member; the VM route's run part does not verify the whole run), and the (?i)select rows.
# tests/base/k66_precheck_whole_run.rxt does NOT red under it (16/16 measured): its subjects carry
# the run's T bytes.
SAB_ID="S3048-k66-run-mask-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC="the run presence span states every position exact (mask 0xFF): reqcube_check's k66 and (?i)select rows must red"
SAB_DOC_FIGURE="HAND-MEASURED by lane k382fix 2026-11-11: reqcube_check.py against a planted build RED on the k66 witness (words K=ff.. vs the fact's dfdf..; pair position 9 scanned on [74]; S448's whole-run row) and on '(?i)select'; k66_precheck_whole_run.rxt 16/16 (not a detector). Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3048."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            pcrec_memfn_wpos_bits(cx, sp, w + j, run->pos[j]);'
SAB_AFTER='            { int t_, k_; pcrec_req_cube(run->pos[j], &t_, &k_); pcrec_memfn_wpos_cube(cx, sp, w + j, (unsigned)t_, 0xFF); }   /* SABOTAGE S3048 */'
SAB_REACH='"$PCREC" --features all -p rx --engine=vm -o "$REACH_TMP/k.c" --pattern "(x?)(?i:abcdefghijkl)\\1" && grep -q "memchr(subject + ha, 74" "$REACH_TMP/k.c" && echo REACH-K66-MASKED-RUN'
SAB_REACH_EXPECT="REACH-K66-MASKED-RUN"
# RE-ANCHORED 2026-11-13 (lane rps3, [RUN-POS-SET] stage 3): the run presence span states
# each position's SET (`pcrec_memfn_wpos_bits`); the plant states its lower member exact, as before.
# RE-ANCHORED 2026-11-16 (lane covs2c, cover_cap.md §11.1 B1): the position writers take
# the compile's `Ctx`; the plant is the same statement with `cx` added.
# RE-ANCHORED 2026-12-20 (lane unit4, [FLIP-LOSSES] unit 4): the run's positions sit after its w stated
# context positions (`w + j`); the plant is the same statement at the shifted index.
# REACH RE-AIMED 2026-12-20 (lane unit4fix, review r258 F7): the REACH grepped the
# `RX_REQ_RUN` fact stamp, which the planted writer never touches (it printed on
# the base, the subject and the plant alike). It now greps the run part's
# two-stream pair (`memchr(subject + ha, 74`), an emitted byte the planted
# statement produces: present on the subject, gone under the plant.
