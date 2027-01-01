# S6126 (K287, lane k287) -- the census's own BARE rule switched off: the tree census stays green, so only the planted bare
# calls of run_gen_timeout_tests.sh section 8 can tell.
SAB_ID="S6126-census-bare-rule-off"
SAB_FILE="tests/lib/scan_bare_tmp.py"
SAB_SUITES="gentimeout"
SAB_DESC="scan_bare_tmp.py no longer refuses a call without a template in a rooted file"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6126."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if not own and not dry and (tflag or not plain):'
SAB_AFTER='            if False:   # SABOTAGE S6126'
