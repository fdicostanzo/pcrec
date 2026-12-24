# S5290 (K243, lane compmatch) -- A SPLIT'S ONE ATTEMPT TAKES THE END-WINDOW CLAMP.
#
# The defect as it stood: part `f` is one attempt at the position it is given,
# and the clamp moves that position to the window, so `(?:^|b)a$` on
# "xxxxxba\n" answers match-here 2 at positions 0 to 4 (only 5 matches).
# `<p>_search` stays right, so the corpus is green; the arm is the reader.
SAB_ID="S5290-split-match-here-window"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="matchhere"
SAB_DESC="the end-window clamp is applied to a compound part's one attempt, so <prefix>_match on a split reports a match that begins further on"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5290."
SAB_REACH='"$PCREC" -p rx --features all -o - --pattern "(?:^|b)a\$" | grep -o "RX_COMPOUND .*"'
SAB_REACH_EXPECT='RX_COMPOUND "split"'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='{ return !pcrec_emit_one_attempt(s->cx) && pcrec_fact_end_window(s->cx) >= 0; }'
SAB_AFTER='{ return pcrec_fact_end_window(s->cx) >= 0; }   /* SABOTAGE S5290 */'
