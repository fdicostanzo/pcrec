import sys
T=sys.argv[1]
def sub(f,a,b,n=1):
    p=T+"/"+f; s=open(p).read(); assert s.count(a)==n,(f,a,s.count(a)); open(p,"w").write(s.replace(a,b))
d="src/ir/dfa.c"
sub(d,"enum { CTXROW_CTX = 0, CTXROW_NOSTART = 1 };","enum { CTXROW_CTX = 0, CTXROW_NOSTART = 1, CTXROW_PRESENT = 2 };")
sub(d,"static const CtxContrib ctx_rows[] = {","""static bool cr_pr_reads(const NState *st)
{ return st->k == N_CTX && ctxfn_reads_absent_prev(st->ctxfn); }
static bool cr_pr_set(const NState *st, const PcrecEnc *e, uint8_t out[32])
{ (void)st; (void)e; memset(out, 0xff, 32); return true; }
static const CtxContrib ctx_rows[] = {
    [CTXROW_PRESENT] = { "present", "every byte: a character is there", cr_pr_reads, cr_pr_set },""")
sub(d,"nfa->lower.island ? r : d->ctx[k].row)) k++;","r) || d->ctx[k].row != r)) k++;")
sub(d,"while (k < d->nctx &&\n                   !ctx_same(","while (k < d->nctx &&\n                   (!ctx_same(")
sub(d,"        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_CTX)\n            d->clsctx = true;","        if (ctx_entry_live(d, k) && d->ctx[k].row != CTXROW_NOSTART)\n            d->clsctx = true;")
sub(d,"    int       ns_bit;\n","    int       ns_bit;\n    int       pr_bit;\n")
sub(d,"    int       ns_bit;     /* list index of the non-start set, or -1 */","    int       ns_bit;     /* list index of the non-start set, or -1 */\n    int       pr_bit;")
sub(d,"sc->cbit, sc->ns_bit, prune,","sc->cbit, sc->ns_bit, sc->pr_bit, prune,")
sub(d,"            sc.ns_bit = k;\n","            sc.ns_bit = k;\n    sc.pr_bit = -1;\n    for (int k = 0; k < d->nctx; k++)\n        if (d->ctx[k].row == CTXROW_PRESENT) sc.pr_bit = k;\n")
sub(d,"unsigned p = (cl->left_abs && ctxfn_reads_absent_prev(st->ctxfn))","unsigned p = (!ctx_bit(cl->left, cl->pr_bit) && ctxfn_reads_absent_prev(st->ctxfn))")
sub(d,"DFA_INVARIANT(cx, !reverse || !ctxfn_reads_absent_prev(nfa->st[i].ctxfn),","DFA_INVARIANT(cx, true || !ctxfn_reads_absent_prev(nfa->st[i].ctxfn),")
sub("src/core/internal.h","return gstart || (ctx && ctxfn_reads_absent_prev(fn));","(void)ctx; (void)fn; return gstart;")
