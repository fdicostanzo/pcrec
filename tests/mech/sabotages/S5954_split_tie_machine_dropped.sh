# S5954 ([ENG-TDFA] U4d-iv, lane capu4d4; docs/dev/lanes/capu4d4_report.md) -- a VM-free search kept without a match-here entry forgets the machine its own tie walks.
# Detector: tests/compound/check_entries.py (the witness `((?<!b)\s\s+?\n?$)`: every request without match-here is refused with an internal error).
SAB_ID="S5954-split-tie-machine-dropped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="compound"
SAB_DESC='a VM-free search kept without a match-here entry forgets the machine its own tie walks'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5954."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "((?<!b)\\s\\s+?\\n?\$)" | grep "^#define RX_VM_SEARCH \"dfa\"" >/dev/null && echo REACH-SPLIT'
SAB_REACH_EXPECT="REACH-SPLIT"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!(m & CAND_ML) && !dfa_match_entries_emitted(cx) && !pcrec_fit_split(&cx->job->fit))'
SAB_AFTER='    if (!(m & CAND_ML) && !dfa_match_entries_emitted(cx))   /* SABOTAGE S5954 */'
