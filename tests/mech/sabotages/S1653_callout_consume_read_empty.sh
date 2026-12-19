#!/usr/bin/env bash
# S1653 ([INLINE-C] stage 1b, lane ic1b; design S-IC6b) -- the required-run and start-set facts read a consume (W_ANY) callout site as empty, so a run spans it and the start set skips past it
#
# Witness and reach: shapes.rxt a(?C"two,consume")b on axyb ([0,4)) and (?C"digits,consume")x on 12x ([0,3)).
# Site 1 (req.c, the run walk) is bound by tests/callouts/run_callouts_tests.sh's compile check on
# `xy(?C"two,consume")zw` (RX_REQ_HANDOFF none; the plant gives "2", r250 F2); site 2 (startset.c) by
# the shapes.rxt rows above.
SAB_ID="S1653-callout-consume-read-empty"
SAB_FILE="src/facts/req.c"
SAB_SUITES="callouts"
SAB_DESC='the required-run and start-set facts read a consume (W_ANY) callout site as empty, so a run spans it and the start set skips past it'
SAB_REACH='"$PCREC" -p rx --features all -o "$REACH_TMP/o.c" --pattern '\''a(?C"two,consume")b'\'' && grep -qF '\''rx_callout_two.fn(&'\'' "$REACH_TMP/o.c" && echo REACH-CALLOUT-CONSUME-FACTS'
SAB_REACH_EXPECT='REACH-CALLOUT-CONSUME-FACTS'
SAB_COUNT=1
SAB_BEFORE='    case KTEXT_ANY:  rb_gap_into(w, acc, a, PCREC_W_UNBOUNDED); return;'
SAB_AFTER='    case KTEXT_ANY:  if (a->k == A_CALLOUT) { rb_assert_into(w, acc); return; } /* [SABOTAGE S1653] */ rb_gap_into(w, acc, a, PCREC_W_UNBOUNDED); return;'
SAB_FILE2="src/facts/startset.c"
SAB_COUNT2=1
SAB_BEFORE2='    case KTEXT_ANY:  *acc = ss_all(); return;'
SAB_AFTER2='    case KTEXT_ANY:  if (a->k != A_CALLOUT) *acc = ss_all(); return; /* [SABOTAGE S1653] */'
# RE-ANCHORED (lane sar1fix, 2026-11-09, review r5): the run walk's helpers take the
# walk `w` (the run choice reads its byte-rate); same site, same plant.
# RE-ANCHORED (lane k147fix, 2026-11-20, K147/K149): site 2: ss_row updates `*acc` in place, so leaving it is the old `return acc`; same site, same plant.
# RE-ANCHORED (lane flipref3, 2026-12-18, [FLIP-LOSSES] unit 2d): `rb_gap_into` takes the node, whose description the per-kind rule gives; the intent and the witness are unchanged.
# CLASSIFIED (lane flipref3x, 2026-12-18, r250 F2): site 1 is now bound by its own callouts check, so the row no longer reddens only through site 2.
