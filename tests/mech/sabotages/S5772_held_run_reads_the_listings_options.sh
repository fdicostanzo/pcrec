# S5772 -- [ENG-ABS-CARET, r405 F1, lane caretua5] after `--emit-facts` was written the compile goes on with the listing's options.
#
# WHAT IT BREAKS. The listing names stamps at the caller's prefix, the decisions are recorded at the placeholder: with the
# listing's view left in place the held run's "is my match-here search-filter" finds no DFA_MATCH, so the held artifact is
# dropped and the listing describes another search than the C file.
#
# WHERE IT IS SEEN. tests/codegen/run_facts_checks.sh, [facts-decisions]'s two held witnesses; one_pass_caret_check.py SHAPES.
SAB_ID="S5772-held-run-reads-the-listings-options"
SAB_FILE="src/core/compile.c"
SAB_SUITES="facts fallbacktable"
SAB_DESC='with --emit-facts the held one-pass artifact is dropped where the C file ships it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5772."
SAB_REACH='"$PCREC" --features all -e utf8 --emit-facts --pattern "(?:^|\\\\s)\\\\p{L}+\\\\d" 2>/dev/null | grep "RX_DFA_SCAN.\\"unanchored\\"" >/dev/null && echo REACH-HELD-LISTING'
SAB_REACH_EXPECT="REACH-HELD-LISTING"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            facts_hook(&cx, &this_run->listing);
            cx.opt = &defo;'
SAB_AFTER='            facts_hook(&cx, &this_run->listing);   /* SABOTAGE S5772 */'
