# S4401 -- K178 (lane k178fix, 2026-12-06): the never-match fact read back as the whole-table scan (every state, every view, reachable or not): `a$b`'s accept behind the EOL view's `b` edge, and the product's infeasible-cell seed, hide the never-match again
# Detectors: tests/codegen/run_dfa_stamps.sh's `empty` witnesses `a$b` and `^a$b` (they stamp "unanchored"/"attempt" under the plant), and tests/lookaround/run_product_emit.sh's product_never.rxt FILES row.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4401
SAB_ID='S4401-never-fact-whole-table'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='dfastamps prodemit'
SAB_DESC='the never-match fact scans every state of the machine, not the run-reachable views (K178 reverted)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4401.'
SAB_REACH='"$PCREC" --features all -p rx -o r.c --pattern "a\$b" && grep -q "_DFA_SCAN *\"empty\"" r.c && echo REACH-NEVER-EOL'
SAB_REACH_EXPECT='REACH-NEVER-EOL'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    d->facts.accepts_nowhere = run_accepts_nowhere(cx, d, nfa->prime, reverse);'
SAB_AFTER='    d->facts.accepts_nowhere = table_accepts_nowhere(d); (void)run_accepts_nowhere;   /* SABOTAGE S4401 */'
