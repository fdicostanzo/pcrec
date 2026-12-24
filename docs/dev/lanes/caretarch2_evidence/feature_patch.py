"""feature_patch.py TREE -- caretarch2's trial, for a SCRATCH copy of T only (never proposed code): the scan-choice table at the fork,
asked of the NFA; the `present` row, taken ONLY by the machines of a pattern the table sends to the ordinary scan (the attempt machine
keeps today's bytes); the split's admission by property; selection asks a tree-level form; the rung for machines that do not fit; the
set of every CHARACTER on a character-stepped machine. Environment (first letter counts): CARET_ROW=0 no `^` leaves the attempt
scan; CARET_ISL=1 lift the character-stepped refusal, CARET_ISL=bytes the same with the set of every BYTE only; CARET_HOST=1 a row above
`pinned` for a lookbehind product; CARET_FIT=0 no rung; CARET_RM3=0 today's split admission; CARET_ALL=1 no table rows but `gstart`;
CARET_TRACE=1 print the row on stderr."""
import sys, os
T = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__))
def sub(f, a, b, n=1):
    p = T + "/" + f; s = open(p).read(); assert s.count(a) == n, (f, a, s.count(a)); open(p, "w").write(s.replace(a, b))
D = "src/ir/dfa.c"
GE = "extern char *getenv(const char *);"
# back to one question: "holds a start anchor"
sub("src/core/internal.h", "return gstart || (ctx && ctxfn_reads_absent_prev(fn));", "return gstart || (ctx && ctxfn_reads_absent_prev(fn));\n}\nstatic inline bool caret_env(const char *k, char off)\n{ extern char *getenv(const char *); const char *e = getenv(k); return e && e[0] == off;")
# the row
sub(D, "enum { CTXROW_CTX = 0, CTXROW_NOSTART = 1 };", "enum { CTXROW_CTX = 0, CTXROW_NOSTART = 1, CTXROW_PRESENT = 2 };")
sub(D, "static const CtxContrib ctx_rows[] = {", """static bool cr_pr_reads(const NState *st)
{ return st->k == N_CTX && ctxfn_reads_absent_prev(st->ctxfn); }
static bool cr_pr_set(const NState *st, const PcrecEnc *e, uint8_t out[32])
{ (void)st; (void)e; memset(out, 0xff, 32); return true; }
static const CtxContrib ctx_rows[] = {
    [CTXROW_PRESENT] = { "present", "every byte: a character is there", cr_pr_reads, cr_pr_set },""")
sub(D, "            if (!ctx_rows[r].reads(st) || !ctx_rows[r].set(st, e, bits))\n                continue;", "            if (!ctx_rows[r].reads(st) || !ctx_rows[r].set(st, e, bits))\n                continue;\n            if (r == CTXROW_PRESENT && !cx->caret_moved) continue;")
sub(D, "nfa->lower.island ? r : d->ctx[k].row)) k++;", "r) || d->ctx[k].row != r)) k++;")
sub(D, "while (k < d->nctx &&\n                   !ctx_same(", "while (k < d->nctx &&\n                   (!ctx_same(")
sub(D, "        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_CTX)\n            d->clsctx = true;", "        if (ctx_entry_live(d, k) && d->ctx[k].row != CTXROW_NOSTART)\n            d->clsctx = true;")
# "is the left side absent" has one home, sides_of: the row's bit where the machine has it, the walk's own flag where not
sub(D, "    int  natoms;              /* [UCP] U2 context atoms", "    int  pr_bit;              /* the `present` set's list index, or -1 */\n    int  natoms;              /* [UCP] U2 context atoms")
sub(D, "    sd.left_abs  = m->reverse ? false : bot_ok;", "    sd.left_abs  = m->pr_bit >= 0 ? !((sd.left >> m->pr_bit) & 1u) : m->reverse ? false : bot_ok;")
sub(D, "    sd.up_abs    = m->reverse ? sd.left_abs : sd.right_abs;", "    sd.up_abs    = m->reverse ? false : sd.right_abs;")
sub(D, "               .natoms = d->natoms, .atomvec = d->atomvec,\n               .make = bk->make };", "               .pr_bit = -1, .natoms = d->natoms, .atomvec = d->atomvec,\n               .make = bk->make };\n    for (int k = 0; k < d->nctx; k++)\n        if (d->ctx[k].row == CTXROW_PRESENT) m.pr_bit = k;")
sub(D, "DFA_INVARIANT(cx, !reverse || !ctxfn_reads_absent_prev(nfa->st[i].ctxfn),", "DFA_INVARIANT(cx, !reverse || cx->caret_moved || !ctxfn_reads_absent_prev(nfa->st[i].ctxfn),")
# every character: the row's code points, and the two atoms of a byte that decodes to none
sub(D, "                if (r == CTXROW_CTX) { iv = st->wiv; niv = st->wn; }", "                static const PcrecCpRange every[] = { { 0, 0x10FFFFu } };\n                if (r == CTXROW_CTX) { iv = st->wiv; niv = st->wn; }\n                if (r == CTXROW_PRESENT && !caret_env(\"CARET_ISL\", 'b')) { iv = every; niv = 1; }")
sub(D, "        if (ctx_entry_live(d, k) && d->ctx[k].row == CTXROW_CTX)\n            ctxsi[k]", "        if (ctx_entry_live(d, k) && d->ctx[k].row != CTXROW_NOSTART)\n            ctxsi[k]")
sub(D, "                if (a == d->chr_botn) v |= 1u << k;\n            } else if (!bot", "                if (a == d->chr_botn) v |= 1u << k;\n            } else if (bot && d->ctx[k].row == CTXROW_PRESENT && !caret_env(\"CARET_ISL\", 'b')) {\n                v |= 1u << k;\n            } else if (!bot")
# the table's questions, tree level
# "every start after the first follows one byte value": the byte (0..255), LW_ANY where only the start itself is allowed, or LW_NO. The leading
# zero-width factors decide; a context row counts when it cannot hold after a character outside its one-character set.
s = open(T + "/src/facts/startanch.c").read()
s += """
enum { LW_NO = -1, LW_ANY = 256 };
static int lw(const Ast *a)
{
    switch (a->k) {
    case A_CAT: {
        const Ast *f[512]; int n = 0, got = LW_NO;
        PCREC_SPINE_EACH(x, a, A_CAT) { if (n == 512) return LW_NO; f[n++] = x; }
        while (n-- > 0) {                       /* left to right: the spine is walked from its right end */
            int v = lw(f[n]);
            if (v != LW_NO && (got == LW_NO || v == LW_ANY)) got = v;
            if (pcrec_cwmax(f[n]) != 0) break;
        }
        return got;
    }
    case A_CAP: case A_BOOL: case A_ATOMIC: case A_WCLASS: return lw(a->l);
    case A_REP: return a->u.rep.rmin >= 1 ? lw(a->l) : LW_NO;
    case A_ALT: {
        int m = LW_ANY;
        PCREC_SPINE_EACH(b, a, A_ALT) {
            int v = lw(b);
            if (v == LW_NO || (v != LW_ANY && m != LW_ANY && v != m)) return LW_NO;
            if (v != LW_ANY) m = v;
        }
        return m;
    }
    case A_CTX:
        if (pcrec_ctx_class(a) == CTX_PIN_START) return LW_ANY;
        for (unsigned q = 0; q < 3; q++) if (ctxfn_cell(a->u.ctx.fn, 0, q)) return LW_NO;
        return a->u.ctx.n == 1 && a->u.ctx.iv[0].lo == a->u.ctx.iv[0].hi && a->u.ctx.iv[0].lo < 0x80 ? (int)a->u.ctx.iv[0].lo : LW_NO;
    default: return LW_NO;
    }
}
bool caret_line(const Ast *a);
bool caret_line(const Ast *a) { return lw(a) != LW_NO; }
"""
open(T + "/src/facts/startanch.c", "w").write(s)
F = "src/opt/select_engine.c"; s = open(T + "/" + F).read()
i = s.index("static bool bot_outside_looks(const Ast *a)\n{"); j = s.index("\n}\n", i) + 3; w = s[i:j]
g = w.replace("bot_outside_looks", "caret_g").replace("return pcrec_bot_node(false, true, a->u.ctx.fn);", "return false;").replace("static bool", "bool caret_g(const Ast *a);\nbool", 1)
fl = w.replace("bot_outside_looks", "caret_floor").replace("return pcrec_bot_node(false, true, a->u.ctx.fn);", "return pcrec_ctx_class(a) == CTX_PIN_START;").replace("static bool", "bool caret_floor(const Ast *a);\nbool", 1)
s = s[:j] + g + fl + """bool caret_line(const Ast *a);
int pcrec_start_anchor(const Ast *root);
bool caret_attempt(Ctx *cx, const Ast *a);
/* a tree-level upper bound of the fork's "attempt" */
bool caret_attempt(Ctx *cx, const Ast *a)
{
    if (!bot_outside_looks(a)) return false;
    if (caret_env("CARET_ROW", '0') || cx->caret_deny || caret_g(a)) return true;
    if (caret_env("CARET_HOST", '1')) return false;
    if (caret_env("CARET_ALL", '1')) return false;
    return pcrec_start_anchor(a) == PCREC_SANCH_BOT || caret_line(a);
}
""" + s[j:]
s = s.replace("    if (!bot_outside_looks(a)) return ENGM_DFA | ENGM_VM;", "    if (!caret_attempt(cx, a)) return ENGM_DFA | ENGM_VM;")
a = "    (void)cx;\n    return pcrec_start_anchor_of(a);"; assert s.count(a) == 1
s = s.replace("static const Ast *ix_start_anchor(Ctx *cx, const Ast *a)\n{", "bool caret_attempt(Ctx *cx, const Ast *a);\nstatic const Ast *ix_start_anchor(Ctx *cx, const Ast *a)\n{")
s = s.replace(a, "    if ((caret_env(\"CARET_ISL\", '1') || caret_env(\"CARET_ISL\", 'b')) && !caret_attempt(cx, a)) return NULL;\n    return pcrec_start_anchor_of(a);")
open(T + "/" + F, "w").write(s)
sub("src/core/internal.h", "    unsigned char        collapse_reason;", "    bool caret_deny, caret_moved;\n    unsigned char        collapse_reason;")
C = "src/core/compile.c"
sub(C, "            if (!pcrec_nfa_has_bot(&cx.job->nfa)) {   /* M2.7", """            extern bool caret_line(const Ast *); extern int pcrec_start_anchor(const Ast *);
            const char *crow = "no-anchor";
            bool cgo = false, cg = false;
            for (int ci = 0; ci < cx.job->nfa.n; ci++) cg |= cx.job->nfa.st[ci].k == N_GSTART;
            if (pcrec_nfa_has_bot(&cx.job->nfa)) {
                cgo = true;
                if (caret_env("CARET_ROW", '0')) crow = "any-anchor";
                else if (cg) crow = "gstart";
                else if (caret_env("CARET_HOST", '1') && pcrec_look_product_first_lb(&cx)) { crow = "hosted-by-ordinary-only"; cgo = false; cx.caret_moved = true; }
                else if (!caret_env("CARET_ALL", '1') && (pcrec_start_anchor(root) == PCREC_SANCH_BOT || pcrec_emit_one_attempt(&cx))) crow = "pinned";
                else if (!caret_env("CARET_ALL", '1') && caret_line(root)) crow = "line-start";
                else if (cx.caret_deny) crow = "does-not-fit";
                else { crow = "ordinary"; cgo = false; cx.caret_moved = true; }
            }
            if (caret_env("CARET_TRACE", '1')) fprintf(stderr, "CARETROW %s\\n", crow);
            if (!cgo) {   /* M2.7""")
# the rung: before any rung that leaves the DFA
sub(C, "    volatile unsigned char collapse_reason = CR_NONE;", "    volatile unsigned char collapse_reason = CR_NONE;\n    volatile bool caret_deny = false;\n    const uint64_t caret_flags = defo.flags; const PcrecXSet caret_xdeny = xdeny;")
sub(C, "        cx.collapse_reason = collapse_reason;\n", "        cx.collapse_reason = collapse_reason;\n        cx.caret_deny = caret_deny;\n")
sub(C, "            const FitRung *rung = fit_walk(&fs, labels);\n", """            const FitRung *rung = fit_walk(&fs, labels);
            if (cx.caret_moved && !caret_deny && !caret_env("CARET_FIT", '0') &&
                (rung->act == FIT_SEL1_COLLAPSE || rung->act == FIT_SEL1_DROP || rung->act == FIT_DECLINE_DFA)) {
                caret_deny = true;
                defo.flags = caret_flags; xdeny = caret_xdeny; size_drop_rung = SDR_NONE; fit_nseq = 0; fit_fired = 0;   /* the rung starts the ladder again */
                if (caret_env("CARET_TRACE", '1')) fprintf(stderr, "CARETRUNG %s\\n", rung->name);
                job_cleanup(&cx);
                if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
                continue;
            }
""")
# RM-3
s = open(T + "/src/core/compound.c").read(); i = s.index("static bool a1_attempt_all(CompWalk *w)\n{")
s = s[:i] + """extern bool caret_floor(const Ast *); extern int pcrec_start_anchor(const Ast *);
static bool a1_old(CompWalk *w);
static bool a1_attempt_all(CompWalk *w)
{
    Ctx *cx = w->cx;
    if (caret_env("CARET_RM3", '0')) return a1_old(w);
    if (cx->job->fit.chosen != ENGM_DFA || !caret_floor(w->root) || pcrec_start_anchor(w->root) != PCREC_SANCH_NONE) return false;
    if (pcrec_cand_body_route(cx) == CAND_ROUTE_ATTEMPT) return pcrec_cand_plain_locate_asks_next(cx, CAND_ROUTE_ATTEMPT);
    return pcrec_fact_never_matches(cx) == PF_NEVER_NO;
}
""" + s[i:].replace("static bool a1_attempt_all", "static bool a1_old", 1)
open(T + "/src/core/compound.c", "w").write(s)
