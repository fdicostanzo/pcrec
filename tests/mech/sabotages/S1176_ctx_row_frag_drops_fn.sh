#!/usr/bin/env bash
# S1176 ([DD-11.5] P2d, lane ctxp2d; RE-AIMED at P2e, lane ctxp2e) -- THE
# NFA DROPS THE ROW OF EVERY CONTEXT NODE THAT READS NO MEMBERSHIP: the A_CTX
# lowering writes `ctxfn` 0 (the function no position passes) for `^`/`\A`/`\z`.
# P2d planted `frag_ctx_row`, the one-state fragment the two retired AST kinds
# lowered through; P2e deleted it (the pins are A_CTX nodes and take the A_CTX
# arm), so the plant moves there, keeping its intent: every DFA-routed pin dies
# in the closure and `pcrec_nfa_has_start_anchor` stops seeing `^`. `^a` on "a" is
# (0,1) in libpcre2, nomatch under the plant; the VM is untouched.
SAB_ID="S1176-ctx-row-frag-drops-fn"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="harness assertions"
SAB_HARNESS_TARGET="tests/assertions/absolute.rxt"
SAB_DESC='the NFA lowers ^/\A/\z (the context rows that read no membership) to an N_CTX state with truth function 0'
SAB_DOC_FIGURE='OWED (lane ctxp2e): by hand 2026-10-20, tests/assertions/absolute.rxt 193 failed / 676 passed'
SAB_EXPECT='DETECTED'
# RE-ANCHORED 2026-11-11 (lane ucfix): [UCP] U3 added an island-build twin of the site; both are planted.
# RE-ANCHORED 2026-11-21 (lane k152r67): K152 moved the arms out one indent level; the 4-space anchor matches both sites (nfa_ctx's two) as a substring.
SAB_COUNT='2'
SAB_BEFORE='    st->ctxfn = a->u.ctx.fn;'
SAB_AFTER='    st->ctxfn = ctxfn_reads_membership(a->u.ctx.fn) ? a->u.ctx.fn : 0;   /* SABOTAGE S1176 */'
