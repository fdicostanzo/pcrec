# S3684 ([CHECKERS] U1) -- THE `splice` ROW OF `engine_answer_rows[]` ANSWERS
# THE STAMP.
#
# THE CLAIM (checkers.md §2.3; src/opt/select_engine.c): a `CALL_SPLICE` call
# is one whose callee the call graph PROVED acyclic and small enough to inline,
# so its per-pattern answer is ANY although its registry row is VM_ONLY. The
# table's `splice` row says so; before U1 it was a hand test in the walk, and no
# sabotage row anchored it (S175 is callgraph.c's).
#
# THE SABOTAGE makes the row answer the call's stamp (VM_ONLY), so a spliced
# call excludes the DFA. Witness: `(a)(?1)` under `--no-captures` is
# RX_ENGINE "dfa" today; under the plant it is "vm".
SAB_ID='S3684-engine-answer-splice-row-dropped'
SAB_FILE='src/opt/select_engine.c'
SAB_SUITES='startset recursion rxtsource'
SAB_DESC='engine_answer_rows'"'"' splice row answers the call'"'"'s registry stamp (VM_ONLY) instead of ANY, so a spliced subroutine call forces the VM'
SAB_DOC_FIGURE='MEASURED 2026-12-23: recdiff 1fail/10pass alone sees it (startset, rxtsource, codegen 0fail; codegen is off the row). checkers.md §2.4 (the splice plant). Hand-checked at lane gfu1: --no-captures '"'"'(a)(?1)'"'"' RX_ENGINE dfa -> vm. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3684'
SAB_REACH='"$PCREC" -p rx --features all --no-captures -o "$REACH_TMP/o.c" --pattern "(a)(?1)" && grep -qF "#define RX_ENGINE \"dfa\"" "$REACH_TMP/o.c" && echo REACH-SPLICE-DFA'
SAB_REACH_EXPECT='REACH-SPLICE-DFA'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    { "splice",   ear_splice, ear_any },'
SAB_AFTER='    { "splice",   ear_splice, ear_stamp },   /* SABOTAGE S3684 */'
