# S5290 (K243) -- A SPLIT'S ONE ATTEMPT IS MOVED TO THE END WINDOW.
#
# The defect as it stood: part `f` is one attempt at the position it is given,
# and the clamp moves that position to the window instead of answering "no
# match here", so `(?:^|b)a$` on "xxxxxba\n" answers match-here 2 at positions
# 0 to 4 (only 5 matches). `<p>_search` stays right, so the corpus is green;
# the arm is the reader.
SAB_ID="S5290-split-match-here-window"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="matchhere"
SAB_DESC="the end window moves a compound part's one attempt instead of answering no match, so <prefix>_match on a split reports a match that begins further on"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5290."
SAB_REACH='"$PCREC" -p rx --features all -o - --pattern "(?:^|b)a\$" | grep -o "RX__F_END_WINDOW .*"'
SAB_REACH_EXPECT='RX__F_END_WINDOW "3"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (pcrec_emit_one_attempt(cx)) {
        pcrec_sb_printf(c, "%sif (%s > %lluULL && %s < %s - %lluULL) return 0;\n",'
SAB_AFTER='    if (false) {   /* SABOTAGE S5290 */
        pcrec_sb_printf(c, "%sif (%s > %lluULL && %s < %s - %lluULL) return 0;\n",'
