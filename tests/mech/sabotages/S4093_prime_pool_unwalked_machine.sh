#!/usr/bin/env bash
# S4093 -- [CHECKERS] U2e-2 (a) PRIME pooling (lane u2e2b3c, 2026-12-04; manager ruling R-1): prime_pool_emit pools the priming tables of a primed machine no emitted walk reads (the pre-fix behaviour)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `bar(?=baz)` is an `end-minus-width` artifact whose reverse machine is primed but never walked; its `rx_prime_rev_class`/`rx_prime_rev_next` are defined and unread, and the harness's -Werror compile refuses the artifact (-Wunused-const-variable).
# Reach: the witness is a lever artifact on `end-minus-width` (no reverse walk) carrying (c)'s decode (a product: its reverse machine is the primed lookahead's). The primed-but-unwalked machine itself has no stamp.
# LIMITATION (r172 CHECKS-3, lane u2e2b3cfix): the REACH above prints on the unplanted AND the planted artifact alike and says nothing about the primed reverse machine; the net is LOUD only through tests/harness/run.sh's default `-Werror` GENCFLAGS (product_value.rxt's FILES row). `make asan`/`ubsan`/`san` set GENCFLAGS without -Werror, so under them this plant is silent.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4093
SAB_ID='S4093-prime-pool-unwalked-machine'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='prime_pool_emit pools a primed machine no emitted walk reads: file-scope tables with no reader (-Werror red)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4093.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "bar(?=baz)" && grep -q "^#define RX_DFA_START \"end-minus-width\"" r.c && grep -q "forward_accept_value - 1;" r.c && echo REACH-UNWALKED'
SAB_REACH_EXPECT='REACH-UNWALKED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!prime_machine_walked(cx, d)) continue;'
SAB_AFTER='        if (0 && !prime_machine_walked(cx, d)) continue;   /* SABOTAGE S4093 */'
