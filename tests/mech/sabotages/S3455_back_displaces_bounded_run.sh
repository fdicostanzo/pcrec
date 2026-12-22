# S3455 (lane l3r65, 2026-11-20; span_arms L3, docs/design/span_arms.md §14.4 L3's REV 3.3 addendum,
# review r65 A; re-aimed by lane lookrm, look_locate.md RM) -- THE RUN CHOICE TAKES THE WIDE RUN WHERE THE
# CONSUMED SIDE KEEPS A LANDMARK (`req_keeps` ignored), so on a compile that may re-enter
# a forward scan a BACK run displaces a consumed run at a bounded K: `(?<=qz)x?a:` lists `qz` at -2
# (an EMPTY consumed extent) where the choice keeps `a:` at 1, and the forward scan's re-entry,
# declined at K < 0, is lost (the x10 shape). NO ANSWER MOVES (both runs are sound).
# Detector: tests/codegen/run_facts_checks.sh [facts-look], the default-route cells.
SAB_ID="S3455-back-displaces-bounded-run"
SAB_FILE="src/facts/facts.c"
SAB_SUITES="facts"
SAB_DESC='the run choice takes the wide run though the consumed run sits at a bounded K (its landmark-free row always holds), so the forward re-entry is lost to the K < 0 decline'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/l3r65_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3455."
SAB_REACH='"$PCREC" --features all --emit-facts --pattern '\''(?<=qz)x?a:'\'' | grep -qP '\''^byte\treq_whole_run\t([^\t]*\t){4}613a\t'\'' && echo REACH-A'
SAB_REACH_EXPECT="REACH-A"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return !s->keeps;'
SAB_AFTER='    return !s->keeps || true;   /* SABOTAGE S3455 */'
# RE-ANCHORED 2026-11-21 (lane l3r66, review r66 EMIT-3): `displaces` takes the root's set. Intent unchanged.
# RE-ANCHORED 2026-12-01 (lane l2build, [REQ-CAND-STRUCT]): the candidate travels as one RbCand record { run, lo, hi }. Intent unchanged.
# RE-ANCHORED 2026-12-01 (lane l2fix, review r140 MOVERS-1: the `displaces` cell reads the running best, `&best.run`). Intent unchanged.
# RE-ANCHORED 2026-12-01 (lane l2fix R-1): the judged run is `rb_top_judged`; the call wraps to two lines. Intent unchanged.
# RE-AIMED 2026-12-22 (lane lookrm, look_locate.md RM): BACK's `displaces` cell is gone; the walk returns both candidates and the choice is facts.c's `run_choice_rows`. The plant is the same choice, made there; AHEAD's cell, which the old anchor also passed over, is S3675's. Intent unchanged.
