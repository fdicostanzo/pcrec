# S288 — [OPT-LITSCAN] S1 THE DENSITY CLAUSE'S MEMCHR-FORM GUARD DROPPED
# (src/gen/emit_dfa.c, `req_byte_dominated_by`): the DENSITY conjunct's
# `!cs->memchr_form` guard is deleted, so the byte-frequency comparison runs
# for an OFFSET-SET (table) candidate scan too, not only a `memchr` one --
# admitting a one-byte pre-check as "dominated" by a set-membership test that
# is not the single-byte judgement the density rule is about. litscan_s1.md
# §7.1 row (e).
#
# STRUCTURAL, NOT ANSWER-LEVEL, for the same reason as row (c): an
# over-elided pre-check is dominated by a SOUND scan on the corpus this row
# reaches, so no `.rxt` cell moves. The detector is `run_prechecks.sh`
# §5.10's own witness -- a one-byte check on 0x81 beside an offset-set
# scanning 0x80 of equal ppm -- whose `REQ_WHY` must stay "emitted" and
# reads "dominated" under the plant.
# RE-AIMED 2026-11-14 (lane mechund): since [RUN-POS-SET] stage 3 a [0-9]{3} between the two bytes is a
# set-position RUN with a scan, which P2 reads first (`else if (rsc) dom = 0`), so the plant's line was
# never reached. The witness is now [ab]\x80[0-9]*\x81 (no run; offset-set scan of 0x80, one-byte check
# on 0x81), and the plant drops the `!proof->stop` line that guards the density comparison there.
# RE-ANCHORED 2026-11-13 (lane partd, R-38 Part D; part_d.md rev 4 §5.1 [r3pd FIX-6]): P2 reads `rsc` (a run WITH a scan); the same guard dropped, intent and detector unchanged.
SAB_ID="S288-density-memchr-guard-dropped"
SAB_FILE="memfn/src/presence.c"
SAB_SUITES="prechecks"
SAB_DESC="req_byte_dominated_by drops the density conjunct's !proof->stop guard (the old !cs->memchr_form), so the byte-frequency (ppm) comparison runs for an offset-set (table) candidate scan too -- [ab]\\x80[0-9]*\\x81 flips its one-byte pre-check on 0x81 from REQ_WHY \"emitted\" to \"dominated\" by an offset-set scan of 0x80 that is not a memchr form at all"
SAB_DOC_FIGURE="Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S288."
# [MECH-REACH] the witness's one-byte pre-check stays emitted (never
# dominated by the offset-set scan) on the clean tree.
# RE-AIMED 2026-10-23 (lane s3fix600, D172 S3 job 600): the witness is a fixed-width
# window, a `cover` artifact by default (no scan, so not this site); the probe's
# compile takes the cover row's deny --memfn=no-window-search, the build before S3.
# (SUPERSEDED 2026-11-14, lane mechund: the re-aimed witness is not fixed-width, so the probe needs no deny.)
SAB_REACH='"$PCREC" --features all --memfn=no-lone-byte -p rx -o "$REACH_TMP/o.c" --pattern "[ab]\x80[0-9]*\x81" && grep -q "^#define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-DENSITY-PRECHECK-NOT-DOMINATED'
SAB_REACH_EXPECT="REACH-DENSITY-PRECHECK-NOT-DOMINATED"
SAB_COUNT=1
# [FINDINGS] B1: the anchor's context line was the density conjunct's own
# encoding test, which B1 deleted (the gate lives in the byte-rate accessor
# now); it re-anchors on the COMPARE call that replaced it.
# RE-AIMED 2026-10-16 (lane fdb2, R17-b' B2, PR-9): `memchr_form` is the
# method-free `one_byte` (the scan proves one byte, read from the kit's
# class); the guard and its intent are unchanged.
# RE-AIMED 2026-10-18 (lane b3bmtri, [MEMFN] R17-b' B3b): G1 IS THE KIT'S PRES
# row P2 now (memfn/src/presence.c `kit_pres_picks`, the P2 block, read by
# finder.c `fd_pres` as SF_PROVEN); pcrec's `req_byte_dominated_by` survives
# only in the PCREC_CAND_TRACE build as the five-pick shadow's expectation,
# so the old plant landed on code no default artifact reads. The plant moves
# to the same conjunct of the port; intent and detector unchanged.
SAB_BEFORE='        else if (rsc) dom = 0;
        else if (!proof->stop) dom = 0;
        else dom = rate && lead >= 0 && rate[proof->byte] <= rate[lead];'
SAB_AFTER='        else if (rsc) dom = 0;
        /* SABOTAGE S288: memchr-form guard dropped */
        else dom = rate && lead >= 0 && rate[proof->byte] <= rate[lead];'
# RE-ANCHORED 2026-11-11 (lane k382, R-38 K38-2): the context line reads the set-form run span (`rs`); the same
# guard is dropped (intent and detector unchanged).
