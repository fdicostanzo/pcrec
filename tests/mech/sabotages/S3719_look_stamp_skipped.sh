# S3719 ([CHECKERS] U1, review r143 F6) -- THE `lookaround` ROW'S ACTION
# DOES NOT STAMP ITS A_LOOK.
#
# THE CLAIM (checkers.md §2.3; internal.h `Ast.reg`): an A_LOOK's stamp is
# its NAME and OFFSET carrier only (RX_ENGINE_WHY, the `--engine=dfa`
# refusal); its engines are its lowering row's mask. So an unstamped A_LOOK is
# still DFA-excluding, and the engine verdict has no name to give it: a loud
# internal error in `forces_registry` ("a DFA-excluding node carries no
# registry stamp to name it"), never a NULL read. No row anchored the A_LOOK
# stamp call before r143.
#
# THE SABOTAGE skips `pcrec_ast_stamp` in `look_build_look`. Every lookaround
# the `lookaround` row builds then refuses. REACH: `bar(?=baz)` names
# `(?=...)` in RX_ENGINE_WHY today.
SAB_ID='S3719-look-stamp-skipped'
SAB_FILE='src/parse/ctxnode.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/lookaround/lookahead.rxt'
SAB_DESC='the lookaround row'"'"'s LOOK action builds its A_LOOK unstamped, so the engine verdict finds a DFA-excluding node with no registry row to name it and refuses loudly'
SAB_DOC_FIGURE='review r143 F6. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S3719'
# re-aimed by u3s2 ([CHECKERS] U3 step 2, 2026-12-08): the probe means the VM path, so it carries the
# `product` row's deny (a default no-op until the flip; under a simulated flip the undenied probe misses)
SAB_REACH='"$PCREC" -fno-long-lookaround-dfa -p rx --features all -o "$REACH_TMP/o.c" --pattern "bar(?=baz)" && grep -q "RX_ENGINE_WHY .*=[.][.][.]) at pattern offset 3" "$REACH_TMP/o.c" && echo REACH-LOOK-NAMED'
SAB_REACH_EXPECT='REACH-LOOK-NAMED'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='    pcrec_ast_stamp(a, in->rw, in->at);'
SAB_AFTER='    /* SABOTAGE S3719: the A_LOOK is not stamped */'
