# S5504 -- [caret U-A2, re-aimed by U-A4's review r405 F1] a held artifact ships with the listing of the artifact that is thrown away.
#
# WHAT IT BREAKS. `--emit-facts` describes the second compile, another search, where the C file is the first's
# (docs/spec/facts_listing.md 1 par. 3). Until r405 this row let such a compile be held at all; it is now, with its listing.
#
# WHERE IT IS SEEN. tests/codegen/run_facts_checks.sh, [facts-decisions]'s two held witnesses, against the C file's stamps;
# tests/codegen/one_pass_caret_check.py, SHAPES (run_fallback_table.sh section (g)).
SAB_ID="S5504-listing-compile-held"
SAB_FILE="src/core/compile.c"
SAB_SUITES="facts fallbacktable"
SAB_DESC='the listing beside a held artifact that ships is the thrown-away artifact'"'"'s'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5504."
SAB_REACH='"$PCREC" --features all -e utf8 --emit-facts --pattern "(?:^|\\s)\\p{L}+\\d" 2>/dev/null | grep "RX_DFA_SCAN.\"unanchored\"" >/dev/null && echo REACH-HELD-LISTING'
SAB_REACH_EXPECT="REACH-HELD-LISTING"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                run.listing = held_listing;
                held_listing = dropped_listing;'
SAB_AFTER='                (void)dropped_listing;   /* SABOTAGE S5504 */'
