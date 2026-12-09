#!/usr/bin/env bash
# S4443 -- K182 (lane k182fix, 2026-12-09; review r199 ANS-1): the offset-set rows'
# candidate landing re-seeds UNCONDITIONALLY again, at the scan's own position
# too. On a seeded machine minimization can merge an in-flight loop thread
# into s0 (`(?<!b)XYZ(?:bXYZ)*c`), and a reseed where the skip did not move
# replaces that thread with a fresh start whose context refuses it: a lost
# match. Witness: tests/offsetskip/offset_skip.rxt's K182 block (offset-set-bounded);
# tests/codegen/run_offset_skip.sh §2b's K182 rows go red too.
SAB_ID='S4443-offset-set-reseed-unconditional'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='harness offsetskip'
SAB_HARNESS_TARGET='tests/offsetskip/offset_skip.rxt'
SAB_DESC='the offset-set rows re-seed the candidate landing even where the skip did not move, dropping a loop thread minimization merged into s0 (K182)'
SAB_DOC_FIGURE='PREDICTED: tests/offsetskip/offset_skip.rxt red on the K182 block m rows with a loop iteration (XYZbXYZc 0 8, ?XYZbXYZc 1 9, the word-boundary, AB, item and hello blocks): 15 cases answer NOMATCH (measured with the pre-fix compiler); offsetskip:3fail (the §2b K182 rows). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4443.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern '\''(?<!b)XYZ(?:bXYZ)*c'\'' && grep -q '\''^#define RX_DFA_PREFILTER "offset-set-bounded"'\'' "$REACH_TMP/o.c" && grep -q '\''if (cand != scan_position) {'\'' "$REACH_TMP/o.c" && echo REACH-K182-OFFSET-SET'
SAB_REACH_EXPECT='REACH-K182-OFFSET-SET'
SAB_REACH_POP='tests/offsetskip/offset_skip.rxt|^pattern \(\?<!b\)XYZ\(|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sif (cand != scan_position) {\n", ind);
    pcrec_sb_printf(c, "%s    scan_position = cand;\n", ind);
    pf_emit_ofs_reseed(c, f, dfa_fragf(f->cx, "%s    ", ind));
    pcrec_sb_printf(c, "%s}\n", ind);'
SAB_AFTER='    pcrec_sb_printf(c, "%sscan_position = cand;\n", ind);   /* SABOTAGE S4443: K182 restored */
    pf_emit_ofs_reseed(c, f, ind);'
