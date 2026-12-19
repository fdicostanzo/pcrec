#!/usr/bin/env bash
# S1906 (lane sae1, 2026-11-09; span_arms E1, witness W-R4,
# docs/design/span_arms.md §3.6) -- T2 ROW 1 READS THE MINIMUM WIDTH.
#
# Row 1 of the necessary-run walk's repeat table (src/facts/req.c
# `rb_rep_rows`) is decided at the default arms by the piece description's rule
# (src/facts/desc.c `pcrec_pd_rep_form`): "the body's MAXIMUM width is 0". This plant reads the
# minimum width, so the nullable body of `ab(?:c|){2}de` counts as width 0, the
# repeat becomes the unit and the run `abde` is claimed: the pre-check deletes
# every match that takes a `c`. Detector: the harness on
# tests/litscan/spanarms.rxt (both engines).
SAB_ID="S1906-rep-unit-reads-min-width"
SAB_FILE="src/facts/desc.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/litscan/spanarms.rxt"
SAB_DESC="the necessary-run walk's width-0 repeat row reads the body's minimum width instead of its maximum, so a nullable body that can consume becomes the unit, a run is claimed across it and the pre-check deletes the matches that consume there"
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/sae1_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S1906."
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "ab(?:c|){2}de" && grep -qE "^#define RX_REQ_RUN \"(6465|6162)(@[0-9])?\"$" "$REACH_TMP/o.c" && echo REACH-WR4-RUN-SPLIT'
SAB_REACH_EXPECT="REACH-WR4-RUN-SPLIT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (body.ng >= 1 && body.g[body.ng - 1].w == 0) return PD_REP_UNIT;'
SAB_AFTER='    if (body.ng >= 1 && body.g[0].w == 0) return PD_REP_UNIT;   /* SABOTAGE S1906 */'
# RE-AIMED REACH (lane k382cm, 2026-11-12, R-38 K38-2): `<PREFIX>_REQ_RUN` now carries `@idx` only where
# this artifact's search reads a run position (match_api.md §6.3.7¶7 rows 1-2); this witness is row 3
# (`RX_REQ_WHY "dominated"`, no run part rendered) and emits the hex alone, so the old reach, which
# required an `@`, read UNREACHED (found by lane k382cm's clean-tree reach probe; its cloud shard 12 of run 43239936557 died before running it). The `@` is now optional; the run it asserts, the site and
# the intent are unchanged.
# RE-AIMED (lane flipref3, 2026-12-18, [FLIP-LOSSES] unit 2d, flipcand_design.md F7 (B)): at the
# default arms T2 row 1's predicate is now the piece description's per-kind rule's REPEAT decision
# (src/facts/desc.c `pcrec_pd_rep_form`: the body is described and its WIDEST width group is 0);
# `runs.maxw == 0` survives only under a restored arm. The plant is the same defect at its new site:
# the NARROWEST group is read (the minimum width). The witness moved from `ab(?:c?){2}de` (its body
# `c?` is itself not fixed-width, so it has no description and the plant cannot reach it) to
# `ab(?:c|){2}de` (body groups of widths 0 and 1), whose rows flipref3 added to
# tests/litscan/spanarms.rxt (libpcre2 10.46 expectations via tests/lib/p2gen.py); measured at the
# plant: spanarms.rxt 6 cases failed (both engines), clean 0.
