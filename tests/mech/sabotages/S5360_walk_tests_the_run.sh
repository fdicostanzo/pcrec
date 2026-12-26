#!/usr/bin/env bash
# S5360 (K249, review r344, lane needbyte2) -- THE LANDMARK WALK TESTS THE NEEDED RUN, whose search is dear where
# its scan byte is dense (`[a-z]+@xyz` on one `@` and `z` repeated).
# No answer moves: tests/litscan/needed_level.py (arm memfnreach) is the detector.
SAB_ID='S5360-walk_tests_the_run'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='memfnreach'
SAB_DESC='the run is stated on a landmark walk, so its pre-check searches for the run and not for one byte'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5360.'
SAB_REACH='"$PCREC" --features all -p rx -o "$REACH_TMP/o.c" --pattern "[a-z]+@xyz" && grep -q "define RX_DFA_SCAN \"landmark-walk\"" "$REACH_TMP/o.c" && grep -q "define RX_REQ_WHY \"emitted\"" "$REACH_TMP/o.c" && echo REACH-S5360'
SAB_REACH_EXPECT='REACH-S5360'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    bool stated_run = !req_walk_set(cx, &own) && run->whole_len >= 2;'
SAB_AFTER='    bool stated_run = (req_walk_set(cx, &own), run->whole_len >= 2);   /* SABOTAGE S5360 */'

# RE-AIMED 2026-12-25 (lane k262fix2, r379), intent re-verified: the flag is no longer const; the plant is unchanged.
