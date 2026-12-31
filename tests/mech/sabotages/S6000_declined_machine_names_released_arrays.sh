# S6000 (K284, lane k283b, 2026-12-30) -- A declined optional machine keeps the pointers into the arena its landing
# released: a reader of one (the build trace read `org`) reads freed memory.
# Red on tests/core/product_check.c's one-state-cap line: the declined machine still names a state table.
SAB_ID="S6000-declined-machine-names-released-arrays"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='the decline landing does not drop the declined machine'\''s pointers into the released arena'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S6000."
SAB_REACH_POP='tests/core/product_check.c|^ +else if \(B\.cap1\.st [|][|] B\.cap1\.org [|][|] B\.cap1\.facts\.edge_read [|][|]|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        dfa_forget_released(d);
'
SAB_AFTER='        /* SABOTAGE S6000 */
        if (0) dfa_forget_released(d);
'
