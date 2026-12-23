/* span.c — the checks an `&` program must pass before any other pass reads
 * its tree, and the anchor resolver ([CHECKERS] U7b).
 *
 * Design: docs/design/checkers/span_row.md, "What the first build refuses"
 * (rows 3 to 8), "Record" and "Anchors".
 *
 * THE PLACE IS THE DESIGN: a tree hook of `compile_driver`, after the composer
 * (which inserts `.rxt` definitions, so an `&` and a call may arrive with it)
 * and before the derivation (which turns every remaining `^` and `\G` into
 * never, because it reads them as the SUBJECT's start; an operand's `^` is the
 * stretch's). After this pass no operand holds an anchor, a `\G`, a
 * lookaround, a `\b` or a call.
 *
 * Three walks: the tree check, the resolver's summaries (bottom-up, kept on
 * the nodes), the resolver's rewrite (top-down). Each is linear in the tree,
 * but for two lookups: the tree check scans the list of inserted definitions
 * once per group numbered above the pattern's own (`pcrec_defwrap_of`), and a
 * class costs at most 256 steps per range (`edge_class`), never one per code
 * point.
 * The spines of CAT and ALT are walked iteratively (D10).
 *
 * THE RECORD (`Ctx.span`, `Ctx.nbools`) NAMES NODES OF THE TREE IN HAND, so a
 * later pass that copies or drops an A_BOOL writes it again
 * (`pcrec_span_record`). Today that is the derivation (derive.c) alone;
 * `pcrec_span_verify` compares the record with the tree behind the last pass
 * before its readers, so a pass that forgets is an internal error. */

#include "core/internal.h"

/* ---- the tree check: rows 3 to 7 ---------------------------------------- */

static bool in_nested(const Ast *a) { return a->k == A_BOOL; }
static bool in_call(const Ast *a)   { return a->k == A_CALL; }
static bool in_gstart(const Ast *a) { return a->k == A_GSTART; }
static bool in_mline(const Ast *a)
{
    return a->k == A_CTX && (a->u.ctx.fn == CTXFN_MLINE_BOL ||
                             a->u.ctx.fn == CTXFN_MLINE_EOL);
}
static bool in_look(const Ast *a)
{
    return a->k == A_LOOK ||
           (a->k == A_CTX && pcrec_ctx_class(a) == CTX_CONTEXT);
}

/* What an operand may not hold, in the refusal table's order: the FIRST row
 * with a hit anywhere in the program answers, at its earliest place. */
enum { SPT_NESTED, SPT_CALL, SPT_GSTART, SPT_MLINE, SPT_LOOK, SPT_N };
typedef struct {
    bool      (*test)(const Ast *a);
    bool        filter_only;   /* only a filter is asked, not the left operand */
    const char *msg;
} SpanTreeRow;
static const SpanTreeRow tree_rows[SPT_N] = {
    [SPT_NESTED] = { in_nested, true,
        "'&' inside a filter of another '&' is not supported yet" },
    [SPT_CALL]   = { in_call, false,
        "a subroutine call into or inside '&' is not supported yet" },
    [SPT_GSTART] = { in_gstart, false,
        "\\G cannot be used inside '&': it reads the search start, not the "
        "matched text" },
    [SPT_MLINE]  = { in_mline, false,
        "a multiline anchor inside '&' is not supported yet" },
    [SPT_LOOK]   = { in_look, false,
        "a lookaround or word boundary inside '&' is not supported yet" },
};

typedef struct {
    Ctx           *cx;
    SpanHit        hit[SPT_N];
    SpanHit        first;      /* the earliest A_BOOL */
    int            nbools;     /* how many there are */
    const Ast    **group;      /* by number: the group's body, NULL if absent */
    bool          *spanned;    /* by number: it holds an `&` or lies in an operand */
    SpanHit       *call;       /* the calls outside every operand */
    size_t         ncall, capcall;
    int            def;        /* where the walk is */
    bool           flat;       /* some chain was flattened */
} SpanWalk;

typedef enum { AT_OUTSIDE, AT_LEFT, AT_FILTER } SpanPlace;

/* Keeps the earlier of `*h` and node `a`: the pattern's own text before any
 * definition's, then the smaller offset. */
static void hit_min(SpanHit *h, const Ast *a, int def)
{
    if (!h->a || def < h->def || (def == h->def && a->reg_at < h->a->reg_at))
        *h = (SpanHit){ a, def };
}

static void note_call(SpanWalk *w, const Ast *a)
{
    if (w->ncall == w->capcall) {
        const size_t cap = w->capcall ? 2 * w->capcall : 8;
        SpanHit *v = pcrec_arena_alloc(&w->cx->arena, cap * sizeof *v);
        for (size_t i = 0; i < w->ncall; i++) v[i] = w->call[i];
        w->call = v;
        w->capcall = cap;
    }
    w->call[w->ncall++] = (SpanHit){ a, w->def };
}

/* Fills the walk's record from `a`, which stands at `place`; returns whether
 * `a` holds an `&`. */
static bool check(SpanWalk *w, const Ast *a, SpanPlace place)
{
    if (place != AT_OUTSIDE)
        for (int r = 0; r < SPT_N; r++)
            if ((place == AT_FILTER || !tree_rows[r].filter_only) &&
                tree_rows[r].test(a))
                hit_min(&w->hit[r], a, w->def);
    switch (a->k) {
    case A_CLASS: case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART:
    case A_KRESET: case A_BREF: case A_VAR: case A_CALLOUT:
        return false;
    case A_CALL:
        if (place == AT_OUTSIDE) note_call(w, a);
        return false;
    case A_REP: case A_ATOMIC: case A_LOOK: case A_WCLASS:
        return check(w, a->l, place);
    case A_CAP: {
        const int no = a->u.cap.no, up = w->def, d = pcrec_defwrap_of(w->cx, no);
        if (d >= 0) w->def = d;
        const bool holds = check(w, a->l, place);
        w->def = up;
        if (!w->group[no]) w->group[no] = a->l;
        if (holds || place != AT_OUTSIDE) w->spanned[no] = true;
        return holds;
    }
    case A_CAT: case A_ALT: {
        bool holds = false;
        PCREC_SPINE_EACH(e, a, a->k) holds |= check(w, e, place);
        return holds;
    }
    case A_BOOL:
        w->nbools++;
        w->flat |= a->u.span->flat;
        hit_min(&w->first, a, w->def);
        PCREC_FILTER_EACH(f, a) check(w, f->body, AT_FILTER);
        check(w, a->l, place == AT_FILTER ? AT_FILTER : AT_LEFT);
        return true;
    }
    return false;   /* unreachable: no `default:`, so -Wswitch finds a new kind */
}

/* ---- row 4's advice ---- */

typedef struct { Ctx *cx; int *to; int n, cap, i; int g; } CallFrame;

static void frame_call(void *ud, const Ast *a)
{
    CallFrame *f = ud;
    if (a->k != A_CALL) return;
    if (f->n == f->cap) {
        const int cap = f->cap ? 2 * f->cap : 4;
        int *v = pcrec_arena_alloc(&f->cx->arena, (size_t)cap * sizeof *v);
        for (int i = 0; i < f->n; i++) v[i] = f->to[i];
        f->to = v;
        f->cap = cap;
    }
    f->to[f->n++] = a->u.call.target;
}

/* Whether writing group `target` out in place of a call would never end: some
 * group its calls reach calls itself, directly or through others. Asked only
 * for a refusal's wording. Depth first over the groups with an explicit
 * stack; a call to a group still on the stack closes a cycle. */
static bool never_written_out(SpanWalk *w, int target)
{
    enum { NEW, OPEN, DONE };
    Ctx *cx = w->cx;
    const size_t ng = (size_t)cx->ncap + 1;
    unsigned char *state = pcrec_arena_alloc(&cx->arena, ng);
    CallFrame *st = pcrec_arena_alloc(&cx->arena, ng * sizeof *st);
    size_t sp = 0;
    for (int g = target;;) {
        if (state[g] == OPEN) return true;
        if (state[g] == NEW && w->group[g]) {
            state[g] = OPEN;
            st[sp] = (CallFrame){ .cx = cx, .g = g };
            pcrec_ast_visit(w->group[g], frame_call, &st[sp]);
            sp++;
        }
        while (sp && st[sp - 1].i == st[sp - 1].n) state[st[--sp].g] = DONE;
        if (!sp) return false;
        g = st[sp - 1].to[st[sp - 1].i++];
    }
}

void pcrec_span_refuse(Ctx *cx, const RxtDef *def, size_t at,
                       const char *msg, const char *more)
{
    if (def)
        pcrec_ctx_fail(cx, at, "definition '%s' (%s:%zu): %s%s",
                       def->name, def->file, def->line, msg, more);
    pcrec_ctx_fail(cx, at, "%s%s", msg, more);
}

const RxtDef *pcrec_hit_def(const Ctx *cx, SpanHit h)
{
    return h.def >= 0 ? cx->defwraps[h.def].def : NULL;
}

/* `pcrec_first_in_text`'s walk at `a`, which stands in the text of `def`. */
static void first_walk(Ctx *cx, const Ast *a, int def, SpanTest test,
                       const void *ud, SpanHit *best)
{
    if (test(cx, a, ud)) hit_min(best, a, def);
    switch (a->k) {
    case A_CLASS: case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART:
    case A_KRESET: case A_BREF: case A_VAR: case A_CALLOUT: case A_CALL:
        return;
    case A_CAP: {
        const int d = pcrec_defwrap_of(cx, a->u.cap.no);
        first_walk(cx, a->l, d >= 0 ? d : def, test, ud, best);
        return;
    }
    case A_REP: case A_ATOMIC: case A_LOOK: case A_WCLASS:
        first_walk(cx, a->l, def, test, ud, best);
        return;
    case A_CAT: case A_ALT:
        PCREC_SPINE_EACH(e, a, a->k) first_walk(cx, e, def, test, ud, best);
        return;
    case A_BOOL:
        first_walk(cx, a->l, def, test, ud, best);
        PCREC_FILTER_EACH(f, a) first_walk(cx, f->body, def, test, ud, best);
        return;
    }
}

SpanHit pcrec_first_in_text(Ctx *cx, const Ast *root, SpanTest test, const void *ud)
{
    SpanHit h = { NULL, -1 };
    first_walk(cx, root, -1, test, ud, &h);
    return h;
}

/* The walk over the whole program `root`; writes the record from it. */
static SpanWalk survey(Ctx *cx, const Ast *root)
{
    const size_t ng = (size_t)cx->ncap + 1;
    SpanWalk w = { .cx = cx, .def = -1 };
    w.group   = pcrec_arena_alloc(&cx->arena, ng * sizeof *w.group);
    w.spanned = pcrec_arena_alloc(&cx->arena, ng * sizeof *w.spanned);
    w.group[0] = root;
    w.spanned[0] = check(&w, root, AT_OUTSIDE);
    cx->span = w.first.a;
    cx->nbools = w.nbools;
    return w;
}

void pcrec_span_record(Ctx *cx, const Ast *root)
{
    if (cx->nbools) (void)survey(cx, root);
}

typedef struct { const Ast *span; int n; bool found; } SpanSeen;
static void seen_visit(void *ud, const Ast *a)
{
    SpanSeen *s = ud;
    if (a->k != A_BOOL) return;
    s->n++;
    s->found |= a == s->span;
}

void pcrec_span_verify(Ctx *cx, const Ast *root)
{
    SpanSeen s = { .span = cx->span };
    pcrec_ast_visit(root, seen_visit, &s);
    if (s.n != cx->nbools || s.found != (s.n > 0))
        pcrec_ctx_fail(cx, 0, "internal error: the '&' record is stale: it "
                       "counts %d, the tree holds %d%s", cx->nbools, s.n,
                       cx->span && !s.found ? ", not the recorded one" : "");
}

static void tree_check(Ctx *cx, const Ast *root)
{
    const int parsed = cx->nbools;
    SpanWalk w = survey(cx, root);
    if (!cx->nbools)
        pcrec_ctx_fail(cx, 0, "internal error: %d '&' parsed, none in the tree",
                       parsed);
    /* row 4's other half: a call from outside, to a group with an `&`. */
    for (size_t i = 0; i < w.ncall; i++)
        if (w.spanned[w.call[i].a->u.call.target])
            hit_min(&w.hit[SPT_CALL], w.call[i].a, w.call[i].def);
    for (int r = 0; r < SPT_N; r++) {
        const SpanHit h = w.hit[r];
        if (!h.a) continue;
        /* a flattened chain's group no longer holds its own text, so whether
         * the call is recursive cannot be read: say nothing */
        const bool advise = r == SPT_CALL && !w.flat &&
                            !never_written_out(&w, h.a->u.call.target);
        pcrec_span_refuse(cx, pcrec_hit_def(cx, h), h.a->reg_at, tree_rows[r].msg,
               advise ? "; write the group out where it is called" : "");
    }
}

/* ---- the resolver: row 8 ------------------------------------------------
 *
 * `^ \A $ \Z \z` in an operand mean the ends of the stretch. Whether one
 * holds is decided by the text between it and its edge, so each is settled
 * here for good: it becomes empty (always true), the empty class (never), or
 * the program is refused.
 *
 * THE SUMMARY of a node (`Ast.edge`) is the set of shapes its text can have:
 * nothing, exactly one newline, anything else. No bit at all is a node that
 * cannot match. It counts every path the tree spells, an anchor inside it as
 * empty text: ONE PASS (design F38), so an anchor this pass will turn into
 * never still counts as a path, which can only refuse more. */
enum { EDGE_EMPTY = 1u << 0, EDGE_NL = 1u << 1, EDGE_OTHER = 1u << 2,
       EDGE_ANY = EDGE_EMPTY | EDGE_NL | EDGE_OTHER };

/* The shapes of `s` followed by `t`. */
static unsigned edge_cat(unsigned s, unsigned t)
{
    if (!s || !t) return 0;
    unsigned r = 0;
    if (s & EDGE_EMPTY) r |= t;
    if (t & EDGE_EMPTY) r |= s;
    if ((s & ~(unsigned)EDGE_EMPTY) && (t & ~(unsigned)EDGE_EMPTY)) r |= EDGE_OTHER;
    return r;
}

/* The shapes of `lo` to `hi` copies of `s` (`hi` < 0: no limit). From two
 * copies on, one more adds no shape. */
static unsigned edge_rep(unsigned s, int lo, int hi)
{
    unsigned r = lo == 0 ? EDGE_EMPTY : 0u;
    if (hi == 0) return EDGE_EMPTY;
    if (lo <= 1) r |= s;
    if (hi < 0 || hi >= 2) r |= edge_cat(s, s);
    return r;
}

/* A class matches one character, never nothing. The newline is the one the
 * convention in force gives `\Z`. */
static unsigned edge_class(const Ctx *cx, const Ast *a)
{
    const unsigned char *nl = pcrec_newline_set(cx);
    unsigned r = 0;
    for (int i = 0; i < a->u.cls.n; i++) {
        const PcrecCpRange iv = a->u.cls.iv[i];
        /* No character past 255 is a newline: they are one answer, not a
         * million steps (`.` under utf8 ends at 0x10FFFF). */
        const unsigned top = iv.hi < 256 ? iv.hi : 255;
        if (iv.hi > 255) r |= EDGE_OTHER;
        for (unsigned c = iv.lo; c <= top && r != (EDGE_NL | EDGE_OTHER); c++)
            r |= cls_has(nl, c) ? EDGE_NL : EDGE_OTHER;
    }
    return r;
}

static unsigned summarise(Ctx *cx, Ast *a);

/* A concatenation's or alternation's summary, one on every node of its left
 * spine: the rewrite reads a prefix's. Leftmost first, so the spine is
 * gathered once. */
static unsigned summarise_spine(Ctx *cx, Ast *a)
{
    size_t n = 0;
    Ast *t = a;
    for (; t->k == a->k; t = t->l) n++;
    Ast **v = pcrec_arena_alloc(&cx->arena, n * sizeof *v);
    unsigned s = summarise(cx, t);
    t = a;
    for (size_t i = n; i-- > 0; t = t->l) v[i] = t;
    for (size_t i = 0; i < n; i++) {
        const unsigned r = summarise(cx, v[i]->r);
        s = a->k == A_CAT ? edge_cat(s, r) : s | r;
        v[i]->edge = (unsigned char)s;
    }
    return s;
}

static unsigned summarise(Ctx *cx, Ast *a)
{
    unsigned s = EDGE_ANY;
    switch (a->k) {
    case A_CLASS:  s = edge_class(cx, a); break;
    case A_WCLASS: s = summarise(cx, a->l); break;
    case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART: case A_KRESET:
    case A_CALLOUT:
        s = EDGE_EMPTY;
        break;
    case A_BREF: case A_VAR: case A_CALL:   /* text this tree does not spell */
        break;
    case A_CAP: case A_ATOMIC:
        s = summarise(cx, a->l);
        break;
    case A_LOOK:
        summarise(cx, a->l);   /* for an `&` inside it */
        s = EDGE_EMPTY;
        break;
    case A_REP:
        s = edge_rep(summarise(cx, a->l), a->u.rep.rmin, a->u.rep.rmax);
        break;
    case A_CAT: case A_ALT:
        return summarise_spine(cx, a);
    case A_BOOL:
        PCREC_FILTER_EACH(f, a) summarise(cx, f->body);
        s = summarise(cx, a->l);
        break;
    }
    a->edge = (unsigned char)s;
    return s;
}

/* What lies left and right of the node being rewritten, up to its stretch's
 * edges. `in` is false outside every operand, where an anchor is the
 * subject's and stays. */
typedef struct { bool in; unsigned l, r; } EdgeView;

/* Settles anchor `a`: `gap` is what lies between it and its edge, `ok` the
 * shapes under which it holds. */
static void settle(Ast *a, unsigned gap, unsigned ok, const Ast **some)
{
    if ((gap & ok) && (gap & ~ok)) {
        if (!*some || a->reg_at < (*some)->reg_at) *some = a;
        return;
    }
    *a = (Ast){ .k = (gap & ok) ? A_EMPTY : A_CLASS };
}

static void resolve(Ast *a, EdgeView v, const Ast **some)
{
    switch (a->k) {
    case A_CLASS: case A_EMPTY: case A_GSTART: case A_KRESET:
    case A_BREF: case A_VAR: case A_CALL: case A_CALLOUT:
        return;
    case A_WCLASS:   /* its byte child spells one character: no anchor */
        return;
    case A_EOL:
        if (v.in) settle(a, v.r, EDGE_EMPTY | EDGE_NL, some);
        return;
    case A_CTX:
        if (!v.in) return;
        switch (pcrec_ctx_class(a)) {
        case CTX_PIN_START: settle(a, v.l, EDGE_EMPTY, some); return;
        case CTX_PIN_END:   settle(a, v.r, EDGE_EMPTY, some); return;
        case CTX_CONTEXT:   return;   /* rows 6 and 7 refused it */
        }
        return;
    case A_CAP: case A_ATOMIC: case A_LOOK:
        resolve(a->l, v, some);
        return;
    case A_REP: {
        /* One body stands for every iteration, so both sides may hold any
         * number of the others. A body that is never entered has nothing to
         * decide: its anchors just go. */
        const int hi = a->u.rep.rmax;
        const unsigned others = edge_rep(a->l->edge, 0, hi < 0 ? -1 : hi - 1);
        if (hi == 0) v.l = v.r = EDGE_EMPTY;
        else { v.l = edge_cat(v.l, others); v.r = edge_cat(others, v.r); }
        resolve(a->l, v, some);
        return;
    }
    case A_CAT: {
        Ast *t = a;
        for (; t->k == A_CAT; t = t->l) {
            const unsigned re = t->r->edge;   /* before the rewrite clears it */
            resolve(t->r, (EdgeView){ v.in, edge_cat(v.l, t->l->edge), v.r }, some);
            v.r = edge_cat(re, v.r);
        }
        resolve(t, v, some);
        return;
    }
    case A_ALT: {
        PCREC_SPINE_EACH(e, a, A_ALT) resolve((Ast *)e, v, some);
        return;
    }
    case A_BOOL: {
        const EdgeView own = { true, EDGE_EMPTY, EDGE_EMPTY };
        PCREC_FILTER_EACH(f, a) resolve(f->body, own, some);
        resolve(a->l, own, some);
        return;
    }
    }
}

Ast *pcrec_span_tree(Ctx *cx, Ast *root)
{
    if (!cx->nbools) return root;
    tree_check(cx, root);
    summarise(cx, root);
    const Ast *some = NULL;
    resolve(root, (EdgeView){ false, 0, 0 }, &some);
    if (some)
        pcrec_ctx_fail(cx, some->reg_at, "this anchor is at the edge of the "
                       "matched text on only some paths, which is not supported "
                       "inside '&'");
    return root;
}
