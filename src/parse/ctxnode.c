/* [UCP] U2 T3 — A LOOKAROUND'S LOWERING (docs/design/ucp_design.md §0.1,
 * §2.2): the recognizer that turns every lookaround whose body's LANGUAGE is
 * a set of single characters into ONE context node, A_CTX.
 *
 * WHY A NODE AND NOT A REWRITE (§2.2): `(?<=C)` at a position is "the
 * previous character is in C" and `(?!C)` is "the next one is not" — exactly
 * the two-sided question `\b` already asks, over a different set. The DFA
 * answers it on its class axis (src/ir/dfa.c's context-set list), so a
 * pattern whose only VM-forcing construct is such a lookaround moves VM ->
 * DFA with no island and no new machinery; the VM tests it as one guarded
 * byte read (emit_vm.c's `vm_ctx`).
 *
 * THE PREDICATE IS OVER THE LANGUAGE, NOT THE SYNTAX: `(?<=a|b)` and
 * `(?=[ab])` are the same node — [ENG-ISL] STEP 1's recorded lesson (the
 * per-branch predicate was measured wrong, alt_dispatch_study.md). And it is
 * asked HERE, by the lookaround port at construction, rather than by a
 * separate pass over the finished tree: the body is complete when the port
 * builds the node, and a node born as A_CTX is never stamped with the
 * lookaround rows' VM_ONLY mask: it carries its offset (`Ast.reg_at`) and no
 * row, so it is never named as a reason for the VM.
 *
 * THE TABLE (§0.1's rule): an ordered first-match list of rows, each a name,
 * a deny flag, a one-line predicate and its test, walked by `pcrec_look_lower`
 * (`PCREC_FIRST_ROW`); a denied or non-applying row is transparent and the
 * last row is always true. Each row also carries its ACTION (every row
 * builds its node, the fallback's A_LOOK included) and its per-host columns
 * (checkers.md §2.1); a node's row is read back only through
 * `pcrec_look_row_of`. `--list-axes`' `ctx-node` rows are a plain read of it
 * (src/dump/axes_dump.c).
 *
 * THE BYTE-EXPRESSIBILITY CONJUNCT IS U2's, NOT THE DESIGN'S LANGUAGE ROW.
 * §0.1's T3 row 1 is language-only; §2.3 then sends a non-byte-expressible
 * context set to the island (U3) or the VM decode (U4). Neither exists in
 * U2, so a node built for such a set would have no engine that can read it:
 * the row admits a set only when `pcrec_enc_set_bytes` says every member is
 * one byte of the encoding, and the lookaround keeps today's VM lowering
 * otherwise — which is exact, `back_step` refusing ill-formed bytes (the
 * `(?<=[^a])a` on `80 61` hazard cell). U3/U4 drop the conjunct. */

#include <string.h>

#include "core/internal.h"
#include "enc/enc.h"

/* Accumulate the LANGUAGE of `a` into `acc` when it is a set of single
 * characters; false when it is anything else (a width other than exactly one
 * character, an assertion, a capture, a reference, a call). Iterative on both
 * spines (K20's discipline). */
static bool lang_charset(const Ast *a, PcrecCpSet *acc)
{
    for (;;) {
        switch (a->k) {
        case A_CLASS:
            pcrec_cpset_add_set(acc, a->u.cls.iv, a->u.cls.n);
            return true;
        case A_ALT:
            while (a->k == A_ALT) {
                if (!lang_charset(a->r, acc)) return false;
                a = a->l;
            }
            continue;
        /* A parsed concatenation holds no empty that carries nothing
         * (p_cat drops them, [FLAG-SPELL]), so `(?:)a` and `(?i)a` reach
         * here as `a`, and a concatenation is two or more items that each
         * carry something: never a single character. */
        case A_CAT:
            return false;
        case A_REP:
            if (a->u.rep.rmin != 1 || a->u.rep.rmax != 1) return false;
            a = a->l;
            continue;
        /* An atomic group over a set of single characters has no choice point
         * to cut: every alternative consumes exactly one character, so its
         * language is its body's. */
        case A_ATOMIC:
            a = a->l;
            continue;
        /* Capture-bearing (§6's own sabotage row), zero-width, or consuming
         * text whose width is not one character: not this row's language. */
        case A_CAP:
        case A_EMPTY:
        case A_EOL: case A_CTX: case A_GSTART:
        case A_KRESET: case A_LOOK:
        case A_BREF: case A_VAR: case A_CALL: case A_CALLOUT:
        /* [CLS-TREE] S3: made below the lowering, never at parse time.
         * Declining is the sound answer: its child is BYTES, not the
         * characters this set is made of. */
        case A_BOOL: case A_WCLASS:
            return false;
        }
        return false;   /* unreachable under -Wswitch (make strict) */
    }
}

/* The truth function a lookaround of this direction and polarity asks of
 * its set: `(?<=C)` prev, `(?<!C)` not prev, `(?=C)` next, `(?!C)` not next. */
static uint16_t look_fn(bool behind, bool neg)
{
    if (behind) return neg ? CTXFN_NOT_PREV : CTXFN_PREV;
    return neg ? CTXFN_NOT_NEXT : CTXFN_NEXT;
}

/* `ctx-node`'s test: the body's language is a set of single characters and
 * that set is byte-expressible under the compile's encoding. */
static bool t3_ctx_applies(Ctx *cx, const Ast *body, PcrecLookEvidence *ev)
{
    pcrec_cpset_init(&ev->set, &cx->arena);
    if (!lang_charset(body, &ev->set)) return false;
    uint8_t bits[32];
    return pcrec_enc_set_bytes(pcrec_enc_by_id(cx->opt->encoding),
                               ev->set.iv, ev->set.n, bits);
}

static bool t3_always(Ctx *cx, const Ast *body, PcrecLookEvidence *ev)
{
    (void)cx; (void)body; (void)ev;
    return true;
}

/* `pcrec_look_product_body_ok` (internal.h): checkers.md §6.1's admission
 * as a walk over the PARSED body (before the encoding lowering: classes are
 * code-point sets, so `A_WCLASS` cannot occur and declines if it does).
 * Iterative on both spines (K20's discipline, `lang_charset`'s shape). */
bool pcrec_look_product_body_ok(const Ast *a)
{
    for (;;) {
        switch (a->k) {
        case A_CLASS: case A_EMPTY:
            return true;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            while (a->k == k) {
                if (!pcrec_look_product_body_ok(a->r)) return false;
                a = a->l;
            }
            continue;
        }
        /* a bounded repeat only (§6.1: an unbounded lookahead body is U6's;
         * every lookbehind body is bounded already) */
        case A_REP:
            if (a->u.rep.rmax < 0) return false;
            a = a->l;
            continue;
        /* a cut is erased to a superset by the kept builder (§3.3, r126 A3);
         * a capture is the tagged checker's (U6); an assertion, a nested
         * lookaround or `\G` inside is the nested contract's (§3.3); a
         * reference, a call, a callout, a variable and `\K` have no
         * automaton; `A_WCLASS` is made below this pass */
        case A_ATOMIC: case A_CAP:
        case A_EOL: case A_CTX: case A_GSTART: case A_LOOK:
        case A_KRESET: case A_BREF: case A_CALL: case A_VAR: case A_CALLOUT:
        case A_BOOL: case A_WCLASS:
            return false;
        }
        return false;   /* unreachable under -Wswitch (make strict) */
    }
}

/* [CHECKERS] `product`'s test: the body is admitted. The row's default since
 * U3 step 4 (checkers.md "U3: the default flip"): no lever gates it; its
 * deny and its `-fprefilter` yield are the row's own columns, read by
 * `look_row_admits`, and the size policy declines past the cells budget. */
static bool t3_product_applies(Ctx *cx, const Ast *body, PcrecLookEvidence *ev)
{
    (void)cx; (void)ev;
    return pcrec_look_product_body_ok(body);
}

/* [CHECKERS] (checkers.md §2.1): today's two rows; `product` (U2) and
 * `end-mark` (U4) join with the units that admit them. The last row always
 * applies. ENGM_* spelled out: the registry's `ANY_ENGINE`/`VM_ONLY` are
 * registry.c's own. The `lookaround` row's mask is THE ONE SOURCE of the
 * lookaround's VM_ONLY decision (the engine verdict's `look-row`, §2.3);
 * registry.c's 18 `pcrec_laport_group` rows DISPLAY the same value, a tie
 * tests/registry/registry_check.c asserts. */
const PcrecLookRow pcrec_look_rows[] = {
    { "ctx-node", 0,
      "the body is capture-free and assertion-free, its LANGUAGE is a set of "
      "single characters, and every member is one byte of the encoding "
      "(ucp_design.md §2.3)",
      t3_ctx_applies, LOOK_BUILD_CTX, LOOK_DFA_CTX, LOOK_VM_CTX,
      ENGM_DFA | ENGM_VM, LOOK_REACH_ONE, 0, PCREC_XKEY(CTX_NODE) },
    /* [CHECKERS] U2e THE CHECKER PRODUCT's row (checkers.md §2.1, §6.1),
     * on by default since U3 step 4. Its DFA host is the checker
     * product (an `N_CHK` under a PRODUCT record, an epsilon under ERASE),
     * its VM host today's inline code. The mask is the node's engine slot's
     * ONE home (U2e-2 (f)); the selection's admission rows that narrow it
     * are `attempt-look` (ENG_ATTEMPT cannot prime it) and the island's
     * product exclusion (src/opt/select_engine.c). */
    { "product", PCREC_NO_LONG_LOOKAROUND_DFA,
      /* r164 R-9: tuning.md §2.32¶1 row 2's `applies` cell, word for word
       * (checkers.md §6.1 is the admission's design) */
      "the body is capture-free, assertion-free, "
      "cut-free and reference-free, with every repeat bounded; a body row 1 "
      "admits takes row 1 first unless the ctx-node denial removes it; "
      "`-fprefilter` also removes the row",
      t3_product_applies, LOOK_BUILD_LOOK, LOOK_DFA_CHECKER, LOOK_VM_INLINE,
      ENGM_DFA | ENGM_VM, LOOK_REACH_WIDTHS,
      /* U3 step 2 (r193 F1): a forced VM hybrid keeps it on the VM */
      PCREC_FORCE_PREFILTER, NULL },
    { "lookaround", 0,
      "always (fallback) — today's A_LOOK lowering: a VM sub-match",
      t3_always, LOOK_BUILD_LOOK, LOOK_DFA_NONE, LOOK_VM_INLINE,
      ENGM_VM, LOOK_REACH_WIDTHS, 0, NULL },
};
const int pcrec_look_nrows = (int)(sizeof pcrec_look_rows / sizeof pcrec_look_rows[0]);

/* The CHARACTERS reach column of row `r` for a lookaround of direction
 * `behind` with width table `w[0..nbr)`: what `pcrec_lb_raise`
 * takes (PCRE2's `max_lookbehind`, per assertion, never summed through
 * nesting, utf_valid_design.md §1.4). A lookahead reaches 0 characters
 * before; a pending width table (NULL) reaches 0 until the judging walk
 * settles it and raises. */
static int look_reach(const PcrecLookRow *r, bool behind, const LookWidth *w,
                      int nbr)
{
    if (!behind) return 0;
    switch (r->reach) {
    case LOOK_REACH_ONE:
        return 1;
    case LOOK_REACH_WIDTHS: {
        int hi = 0;
        for (int i = 0; w && i < nbr; i++)
            if (w[i].hi > hi) hi = w[i].hi;
        return hi;
    }
    }
    return 0;   /* unreachable under -Wswitch (make strict) */
}

/* `pcrec_look_row_of` (internal.h): the lowering row recorded on an A_LOOK,
 * the ONE read of the field; the first reader in pass order (the reach raise,
 * then engine selection) fails loudly on a skipped writer or a non-lookaround. */
const PcrecLookRow *pcrec_look_row_of(Ctx *cx, const Ast *a)
{
    if (a->k != A_LOOK || !a->u.look.row)
        pcrec_ctx_fail(cx, 0, "internal error: a lookaround's lowering row was "
                       "read from a node that has none");
    return a->u.look.row;
}

/* `pcrec_look_is_product` (internal.h): the node is a lookaround its recorded
 * row hosts as a checker product; any other node answers false. */
bool pcrec_look_is_product(Ctx *cx, const Ast *a)
{
    return a->k == A_LOOK && pcrec_look_row_of(cx, a)->dfa_host == LOOK_DFA_CHECKER;
}

/* `pcrec_look_reach_chars` (internal.h): the column read through the node's
 * own row; its raising caller is the judging walk in
 * src/parse/mod_lookaround.c (`lj_walk`, at either of its timings), the only
 * place a lookbehind's width table is settled. */
int pcrec_look_reach_chars(Ctx *cx, const Ast *look)
{
    return look_reach(pcrec_look_row_of(cx, look), look->u.look.behind,
                      look->u.look.widths, look->u.look.nbranch);
}

/* Does row `r` admit `body` under `cx`: a row denied, or yielding to a
 * caller's forced route (`yields_to`), is TRANSPARENT (the walk continues
 * past it), else its test, which fills `ev`. */
static bool look_row_admits(Ctx *cx, const PcrecLookRow *r, const Ast *body,
                            PcrecLookEvidence *ev)
{
    if (pcrec_denied(pcrec_cx_denies(cx), r->deny, r->xdeny)) return false;
    if (r->yields_to && pcrec_opt_has(cx->opt, r->yields_to)) return false;
    return r->applies(cx, body, ev);
}

/* `LOOK_BUILD_CTX`'s action: the context node over the admitted set, the
 * reach raised unless nested (the ctx-node's width-independent 1), and the as-written lookaround recorded for
 * `pcrec_callout_sites`' `once` rule (internal.h `u.ctx.written`). Unstamped:
 * the lookaround rows' VM_ONLY is a per-ROW conservative fact and this node's
 * per-PATTERN answer is "any engine". */
static Ast *look_build_ctx(Ctx *cx, const PcrecLookRow *r, const PcrecLookIn *in,
                           const PcrecLookEvidence *ev)
{
    Ast *cn = pcrec_ast_ctx(cx, ev->set.iv, ev->set.n, look_fn(in->behind, in->neg));
    cn->reg_at = in->at;   /* no row: only a refusal inside an `&` names it */
    cn->u.ctx.lookbehind = in->behind;
    /* One nested in another lookbehind is counted by the judging walk, if at
     * all (K168's rule, `Ctx.lb_max`). */
    if (cx->lb_open == 0)
        pcrec_lb_raise(cx, look_reach(r, in->behind, NULL, in->nbranch));
    if (!in->atomic) {
        Ast *w = pcrec_ast_node(cx, A_LOOK);
        w->l = in->body;
        w->u.look.behind = in->behind;
        w->u.look.neg    = in->neg;
        w->u.look.atomic = false;
        w->u.look.at     = in->at;
        w->u.look.row    = r;
        cn->u.ctx.written = w;
    }
    return cn;
}

/* [CHECKERS] U3 step 1 PRODUCT-NODE-RECORD: keeps the attempt's earliest
 * (least `reg_at`) product node and product lookbehind (`Ctx.product`), the
 * record the selection's askers read instead of walking the tree. */
static void look_record_product(Ctx *cx, const Ast *a)
{
    if (!cx->product.first || a->reg_at < cx->product.first->reg_at)
        cx->product.first = a;
    if (a->u.look.behind &&
        (!cx->product.first_lb || a->reg_at < cx->product.first_lb->reg_at))
        cx->product.first_lb = a;
}

/* `LOOK_BUILD_LOOK`'s action: the A_LOOK, its three flags (D62 state, read by
 * `vm_look`), its offset, its ROW, and the stamp from the DISPATCHING registry
 * row (SR-8/D67: the row's `syntax` names the construct in `RX_ENGINE_WHY` and the
 * `--engine=dfa` refusal, and `reg_at` is its offset, K110; the VM_ONLY
 * DECISION is the row's `mask`, not the stamp's). */
static Ast *look_build_look(Ctx *cx, const PcrecLookRow *r, const PcrecLookIn *in)
{
    Ast *a = pcrec_ast_node(cx, A_LOOK);
    a->l = in->body;
    a->u.look.behind  = in->behind;
    a->u.look.neg     = in->neg;
    a->u.look.atomic  = in->atomic;
    a->u.look.at      = in->at;
    a->u.look.nested  = cx->lb_open > 0;
    a->u.look.widths  = NULL;   /* pending: the judging walk settles it */
    a->u.look.nbranch = in->nbranch;
    a->u.look.row     = r;
    pcrec_ast_stamp(a, in->rw, in->at);
    if (r->dfa_host == LOOK_DFA_CHECKER) look_record_product(cx, a);
    return a;
}

/* `pcrec_look_lower` (internal.h): the first admitting row's action. */
Ast *pcrec_look_lower(Ctx *cx, const PcrecLookIn *in)
{
    PcrecLookEvidence ev;
    const PcrecLookRow *r = PCREC_FIRST_ROW(pcrec_look_rows, x,
                                            look_row_admits(cx, x, in->body, &ev));
    switch (r->act) {
    case LOOK_BUILD_CTX:  return look_build_ctx(cx, r, in, &ev);
    case LOOK_BUILD_LOOK: return look_build_look(cx, r, in);
    }
    pcrec_ctx_fail(cx, 0, "internal error: a lookaround lowering row has no action");
}
