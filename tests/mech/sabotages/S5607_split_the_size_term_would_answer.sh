# S5607 ([ENG-TDFA] U4d-iii, lane capu4d3; docs/design/dfa_engine/fixcap_design.md section 4.1) -- condition 7 dropped: the size term chooses the unroll factor from a split's figures, so the match-here text is not the default artifact's.
# Detector: tests/captures/run_split.sh (the split's text beside the default artifact's, its answers against libpcre2, its witnesses).
SAB_ID="S5607-split-the-size-term-would-answer"
SAB_FILE="src/core/compile.c"
SAB_SUITES="vmfree"
SAB_DESC='condition 7 dropped: the size term chooses the unroll factor from a split'"'"'s figures, so the match-here text is not the default artifact'"'"'s'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5607."
SAB_REACH='"$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - --pattern "(a)x*foo[a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d](?:(?:[a-c]x|[b-d]y){2,30}(?:[a-c]x|[b-d]y){2,30}){1,3}" | grep "^#define RX_VM_SEARCH \"vm\"" >/dev/null && "$(dirname "$PCREC")/pcrec-harness" --harness=vm-free-search --features all -p rx -o - -fno-size-term --pattern "(a)x*foo[a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d][a-c][b-d](?:(?:[a-c]x|[b-d]y){2,30}(?:[a-c]x|[b-d]y){2,30}){1,3}" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo REACH-SPLIT-DROPPED-FOR-THE-SIZE-TERM'
SAB_REACH_EXPECT="REACH-SPLIT-DROPPED-FOR-THE-SIZE-TERM"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (pcrec_fit_split(&cx.job->fit) && size_term_applies(&cx, &defo)) {'
SAB_AFTER='if (false && size_term_applies(&cx, &defo)) {   /* SABOTAGE S5607 */'
