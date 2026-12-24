# S5293 (K243's class, review r333 F1) -- A SPLIT'S ONE ATTEMPT JUMPS TO THE
# NEXT PREDECESSOR BYTE.
#
# S5290's sibling: `(?<=\n)` leaves the newline as the only byte a later start
# can follow, and NEXT's `pred-memchr` row, no longer declined on a one-attempt
# request, moves `start` past the loop's bound, which is tested at the loop
# head only. `(?:^|(?<=\n))a$` on "axa\na" then answers match-here 1 at
# position 1 (the match is at 4).
SAB_ID="S5293-split-match-here-pred-memchr"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="matchhere"
SAB_DESC="the predecessor-byte memchr is taken by a compound part's one attempt, so <prefix>_match on a split reports a match that begins after a later newline"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5293."
SAB_REACH='"$PCREC" -p rx --features all -o - --pattern "(?:^|(?<=\\n))a\$" | grep -o "RX_COMPOUND .*"'
SAB_REACH_EXPECT='RX_COMPOUND "split"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_dfa_accepts_nowhere(d) || CAND_BOUND_ONE(CAND_SLOT_NEXT, s, "pred-memchr-bound")) {'
SAB_AFTER='    if (pcrec_dfa_accepts_nowhere(d) || (!pcrec_emit_one_attempt(s->cx) &&   /* SABOTAGE S5293 */
                                         CAND_BOUND_ONE(CAND_SLOT_NEXT, s, "pred-memchr-bound"))) {'
