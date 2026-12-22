/* src/facts/landctx.c — [FLIP-LOSSES] unit 4 ((b)1): the LOOKBEHIND
 * DESCRIPTIONS fact and THE LANDMARK CONTEXT (LC) fact
 * (docs/design/dfa_engine/flipcand_design.md rev 2.4, H1; facts_listing.md
 * §4.1.2).
 *
 * TWO DERIVATIONS, ONE FILE, ONE RULE. Every byte set either states comes
 * from desc.c's per-kind description rule (`pcrec_pd_node`) over the
 * lowered, E2-sealed tree, through `lc_desc`, the one describer here (H1
 * "WHY THIS IS NOT A SECOND PRODUCER"): no per-kind choice is re-spelled.
 *
 * `lookbehind_descs` (PF_CORE) lists every POSITIVE lookbehind (`A_LOOK`
 * behind, not negated; an `A_CTX` whose function is the PREV row exactly) in
 * pre-order with its PLACEMENT (THE PLACEMENT RULE: unplaced under a negative
 * lookaround or a zero-admitting repeat; unplaced as one of (b)1's two STAGED
 * omissions, below; else placed with its branch path) and, where placed, its
 * body's width groups. It reads no fact, no option and no walk parameter.
 *
 * `landmark_ctx` (PF_DERIVED) states, per presence entry (each necessary
 * member byte and the run), the context bytes every match has before the
 * entry's hit: the union over the entry's ALIGNMENTS (H1 "THE
 * ALIGNMENTS") of the consumed positions left of the entry's position and
 * the placed lookbehinds' groups, read at offsets -1..-PCREC_LC_MAX_BACK.
 * UNIT (b)1's limits, each a SOUND omission (a position not placed
 * constrains nothing): an entry with a GAP alignment (a bounded
 * variable-width piece with something placed beyond it) is not stated (the
 * design's (b)1/(b)2 split); and the STAGED omissions (flipcand_design.md H1
 * "STAGED IN (b)1", review r258 F2; placing them is [LC-PLACE-STAGED]): a
 * lookbehind nested in another lookaround's body is not placed, nor one in a
 * width-0 body under a copy count the alignment does not fix (the fact lists
 * both `unplaced`), and material right of the entry is read only for the
 * lookbehinds it places (its consumed bytes never narrow an alignment).
 *
 * Walks: spines are iterated (`pcrec_spine_flatten`/`PCREC_SPINE_EACH`) and
 * recursion is one frame per nesting level holding pointers ([DD-10]). */
#include <string.h>

#include "core/internal.h"
#include "facts/desc.h"
#include "facts/facts_derive.h"

/* ---- the node memo: each subtree described (and its lookbehind bearing
 * decided) once per compile --------------------------------------------- */

typedef struct {
    const Ast *k;
    signed char bearing;     /* -1 unknown, else 0/1 */
    bool        dknown;
    PdDesc      d;
} LcSlot;

typedef struct {
    Ctx    *cx;
    PdCfg   pd;
    LcSlot *s;
    size_t  cap, n;
} LcMemo;

/* The memo's slot for node `a`, inserted empty where absent: open addressing,
 * linear probe, doubled into a fresh arena block at half load. */
static LcSlot *lc_slot(LcMemo *m, const Ast *a)
{
    if (2 * (m->n + 1) > m->cap) {
        size_t nc = m->cap ? 2 * m->cap : 64;
        LcSlot *ns = pcrec_arena_alloc(&m->cx->arena, nc * sizeof *ns);
        for (size_t i = 0; i < m->cap; i++) {
            if (!m->s[i].k) continue;
            size_t h = ((uintptr_t)m->s[i].k >> 4) & (nc - 1);
            while (ns[h].k) h = (h + 1) & (nc - 1);
            ns[h] = m->s[i];
        }
        m->s = ns;
        m->cap = nc;
    }
    size_t h = ((uintptr_t)a >> 4) & (m->cap - 1);
    while (m->s[h].k && m->s[h].k != a) h = (h + 1) & (m->cap - 1);
    if (!m->s[h].k) {
        m->s[h] = (LcSlot){ a, -1, false, { -1, PD_WALL, NULL } };
        m->n++;
    }
    return &m->s[h];
}

static void lc_memo_init(LcMemo *m, Ctx *cx)
{
    *m = (LcMemo){ cx, { &pcrec_pd_bytes, PCREC_MAX_REQ_PIECES, PCREC_MAX_REQ_RUN_SCAN },
                   NULL, 0, 0 };
}

/* Is `a` a POSITIVE lookbehind: `A_LOOK` behind and not negated, or the
 * one-character `A_CTX` whose function is the PREV row exactly (r248 F12:
 * MLINE_BOL and BOUNDARY read the previous character too and are not). */
static bool lc_is_lb(const Ast *a)
{
    if (a->k == A_LOOK) return a->u.look.behind && !a->u.look.neg;
    return a->k == A_CTX && a->u.ctx.fn == CTXFN_PREV;
}

static PdDesc lc_desc(LcMemo *m, const Ast *a);

/* The description of `a` computed (no memo read): desc.c's rule at every
 * node, the CAT and ALT spines folded here, a wide class's byte child read
 * for it. A lookaround of either kind is the rule's `zero`. */
static PCREC_OWN_FRAME PdDesc lc_desc_of(LcMemo *m, const Ast *a)
{
    Ctx *cx = m->cx;
    switch (a->k) {
    case A_CAT: {
        PdDesc acc = pcrec_pd_unit();
        PCREC_SPINE_EACH(e, a, A_CAT) acc = pcrec_pd_cat(cx, &m->pd, lc_desc(m, e), acc);
        return acc;
    }
    case A_ALT: {
        PdDesc acc = pcrec_pd_none();
        bool first = true;
        PCREC_SPINE_EACH(e, a, A_ALT) {
            PdDesc d = lc_desc(m, e);
            acc = first ? d : pcrec_pd_alt(cx, &m->pd, acc, d);
            first = false;
        }
        return acc;
    }
    case A_WCLASS:
        return lc_desc(m, a->l);
    case A_CLASS: {
        unsigned char *s = pcrec_arena_alloc(&cx->arena, 32);
        pcrec_cls_bits(cx, a, s);
        return pcrec_pd_node(cx, &m->pd, a, NULL, s);
    }
    case A_CAP:
    case A_ATOMIC:
    case A_REP: {
        PdDesc b = lc_desc(m, a->l);
        return pcrec_pd_node(cx, &m->pd, a, &b, NULL);
    }
    case A_EMPTY:
    case A_EOL:
    case A_CTX:
    case A_GSTART:
    case A_KRESET:
    case A_LOOK:
    case A_CALLOUT:
    case A_BREF:
    case A_VAR:
    case A_CALL:
        return pcrec_pd_node(cx, &m->pd, a, NULL, NULL);
    case A_BOOL: {     /* the left operand's strings, less some: never exact */
        PdDesc b = lc_desc(m, a->l);
        return pcrec_pd_node(cx, &m->pd, a, &b, NULL);
    }
    }
    return pcrec_pd_none();   /* unreachable under -Wswitch */
}

/* `a`'s piece description over the byte alphabet, memoized. */
static PdDesc lc_desc(LcMemo *m, const Ast *a)
{
    LcSlot *s = lc_slot(m, a);
    if (s->dknown) return s->d;
    PdDesc d = lc_desc_of(m, a);
    s = lc_slot(m, a);           /* the recursion may have grown the table */
    s->d = d;
    s->dknown = true;
    return d;
}

/* Does `a` hold a positive lookbehind outside any lookaround body (one a
 * consumed-path alignment could place), memoized. */
static bool lc_bearing(LcMemo *m, const Ast *a)
{
    LcSlot *s = lc_slot(m, a);
    if (s->bearing >= 0) return s->bearing;
    bool b = false;
    switch (a->k) {
    case A_CAT:
    case A_ALT:
        PCREC_SPINE_EACH(e, a, a->k) if (lc_bearing(m, e)) { b = true; break; }
        break;
    case A_CAP:
    case A_BOOL: case A_ATOMIC:     /* no lookbehind stands in an operand (span.c, row 7) */
    case A_WCLASS:
    case A_REP:
        b = lc_bearing(m, a->l);
        break;
    case A_LOOK:
    case A_CTX:
        b = lc_is_lb(a);
        break;
    case A_CLASS:
    case A_EMPTY:
    case A_EOL:
    case A_GSTART:
    case A_KRESET:
    case A_CALLOUT:
    case A_BREF:
    case A_VAR:
    case A_CALL:
        break;
    }
    s = lc_slot(m, a);
    s->bearing = b;
    return b;
}

/* ---- THE LOOKBEHIND DESCRIPTIONS (H1 "THE LOOKBEHIND DESCRIPTIONS AND
 * RM-7" (2)) ----------------------------------------------------------- */

/* One step of a branch path, the enclosing alternations outermost first
 * (`up` the outer one). */
typedef struct LbStep {
    int alt, branch;
    const struct LbStep *up;
    int depth;
} LbStep;

typedef struct {
    LcMemo  *m;
    unsigned onebyte_max;
    int      nalt;
    LbDescs  out;
    int      cap;
} LbWalk;

/* The description an `A_CTX` PREV states: its set as ONE width-1 group,
 * where every member is one byte of the encoding; else none. */
static PdDesc lb_ctx_desc(LbWalk *w, const Ast *a, unsigned char *why)
{
    unsigned char *s = pcrec_arena_alloc(&w->m->cx->arena, 32);
    for (int i = 0; i < a->u.ctx.n; i++) {
        if (a->u.ctx.iv[i].hi > w->onebyte_max) {
            *why = LBD_NOT_ONE_BYTE;
            return pcrec_pd_none();
        }
        for (unsigned c = a->u.ctx.iv[i].lo; c <= a->u.ctx.iv[i].hi; c++)
            s[c >> 3] |= (unsigned char)(1u << (c & 7));
    }
    *why = LBD_DESCRIBED;
    return pcrec_pd_pos(w->m->cx, s);
}

/* The placement state a walk carries down: how many enclosing negative
 * lookarounds, zero-admitting repeats, lookaround bodies and width-0-body
 * repeats of varying count stand over the node. */
typedef struct { int neg, opt, look, zrep; } LbAt;

/* Lists lookbehind `a` (its placement, path and, where placed, description). */
static void lb_record(LbWalk *w, const Ast *a, LbAt at, const LbStep *path)
{
    Ctx *cx = w->m->cx;
    if (w->out.n == w->cap) {
        int nc = w->cap ? 2 * w->cap : 8;
        LbItem *ni = pcrec_arena_alloc(&cx->arena, (size_t)nc * sizeof *ni);
        if (w->out.n) memcpy(ni, w->out.it, (size_t)w->out.n * sizeof *ni);
        w->out.it = ni;
        w->cap = nc;
    }
    LbItem *it = (LbItem *)&w->out.it[w->out.n++];
    memset(it, 0, sizeof *it);
    it->node = a;
    it->place = at.neg ? LB_UNDER_NEGATIVE : at.opt ? LB_UNDER_OPTIONAL
              : at.look ? LB_IN_LOOKAROUND : at.zrep ? LB_ZERO_WIDTH_REPEAT : LB_PLACED;
    it->desc = pcrec_pd_none();
    it->npath = path ? path->depth : 0;
    if (it->npath) {
        LbPathStep *ps = pcrec_arena_alloc(&cx->arena, (size_t)it->npath * sizeof *ps);
        int i = it->npath;
        for (const LbStep *s = path; s; s = s->up) ps[--i] = (LbPathStep){ s->alt, s->branch };
        it->path = ps;
    }
    if (it->place != LB_PLACED) return;
    if (a->k == A_CTX) {
        it->desc = lb_ctx_desc(w, a, &it->dwhy);
    } else {
        it->desc = lc_desc(w->m, a->l);
        it->dwhy = it->desc.ng >= 0 ? LBD_DESCRIBED
                 : it->desc.why == PD_OVER ? LBD_OVER : LBD_NOT_FIXED;
    }
    if (it->desc.ng > 0 && it->desc.g[it->desc.ng - 1].w > w->out.maxw)
        w->out.maxw = it->desc.g[it->desc.ng - 1].w;
}

/* Is `a`'s description width 0 in every group (a body whose copies share one
 * cursor)? */
static bool lb_width0(LcMemo *m, const Ast *a)
{
    PdDesc d = lc_desc(m, a);
    if (d.ng < 1) return false;
    for (int i = 0; i < d.ng; i++)
        if (d.g[i].w) return false;
    return true;
}

/* The pre-order walk: lookbehinds listed outer first, the placement state
 * (`LbAt`, the branch path) carried down. LC reaches a lookbehind only on an
 * alignment's line, so the fact states placed only what a line can meet:
 * never one inside a lookaround body (LC reads a lookaround as width 0), nor
 * one in a width-0 body under a count the alignment does not fix (LC reads
 * such copies as one described piece); both are (b)1's STAGED omissions
 * (flipcand_design.md H1, review r258 F2), sound (a context not stated
 * constrains nothing). */
static PCREC_OWN_FRAME void lb_walk(LbWalk *w, const Ast *a, LbAt at, const LbStep *path)
{
    for (;;) {
        switch (a->k) {
        case A_CAT: {
            Ast **el;
            int n = pcrec_spine_flatten(w->m->cx, a, A_CAT, &el);
            for (int i = 0; i < n; i++) lb_walk(w, el[i], at, path);
            return;
        }
        case A_ALT: {
            Ast **el;
            int n = pcrec_spine_flatten(w->m->cx, a, A_ALT, &el);
            int key = ++w->nalt;
            for (int i = 0; i < n; i++) {
                LbStep st = { key, i + 1, path, path ? path->depth + 1 : 1 };
                lb_walk(w, el[i], at, &st);
            }
            return;
        }
        case A_CAP:
        case A_BOOL: case A_ATOMIC:
        case A_WCLASS:
            a = a->l;
            continue;
        case A_REP:
            at.opt += a->u.rep.rmin == 0;
            at.zrep += a->u.rep.rmin != a->u.rep.rmax && lb_width0(w->m, a->l);
            a = a->l;
            continue;
        case A_LOOK:
            if (lc_is_lb(a)) lb_record(w, a, at, path);
            at.neg += a->u.look.neg;
            at.look++;
            a = a->l;
            continue;
        case A_CTX:
            if (lc_is_lb(a)) lb_record(w, a, at, path);
            return;
        case A_CLASS:
        case A_EMPTY:
        case A_EOL:
        case A_GSTART:
        case A_KRESET:
        case A_CALLOUT:
        case A_BREF:
        case A_VAR:
        case A_CALL:
            return;
        }
    }
}

LbDescs pcrec_lookbehind_descs(Ctx *cx, const Ast *root, unsigned onebyte_max)
{
    LcMemo m;
    lc_memo_init(&m, cx);
    LbWalk w = { &m, onebyte_max, 0, { 0, NULL, 0 }, 0 };
    lb_walk(&w, root, (LbAt){ 0, 0, 0, 0 }, NULL);
    return w.out;
}

/* ---- THE LANDMARK CONTEXT -------------------------------------------- */

/* An edge of the path from the root to a consumed leaf: a CAT whose `l`
 * (CAT_L) or `r` (CAT_R) child holds the leaf, or a REP whose body does. */
enum { LE_CAT_L, LE_CAT_R, LE_REP };
typedef struct LcEdge {
    const Ast *node;
    int        kind;
    long long  bmin, bmax;   /* LE_REP: the body's byte width, after its walk */
    const struct LcEdge *up;
} LcEdge;

/* A consumed leaf an entry's position-0 set meets, with its offset interval
 * from the attempt start in every repeat's FIRST copy. */
typedef struct {
    const Ast    *leaf;
    const LcEdge *edge;
    long long     lo, hi;
} LcCand;

typedef struct {
    int      n;              /* candidates kept */
    bool     over;           /* past the bound: the entry is not stated */
    LcCand  *c;
} LcCands;

/* The P(e) walk's state: the entries' sets, their candidate lists. */
typedef struct {
    LcMemo        *m;
    const ReqSet  *set;
    const ReqRun  *run;
    LcCands        mem[256];
    LcCands        rc;
    int            dead;     /* inside an `X{0}` body: no consumed leaf */
} LcPWalk;

typedef struct { long long lo, hi; } LcIv;

static long long lc_add(long long a, long long b)
{
    return pcrec_sat_add(a, b, PCREC_W_UNBOUNDED);
}

static void lc_cand_put(Ctx *cx, LcCands *l, const LcCand *c)
{
    if (l->over) return;
    if (l->n == PCREC_LC_MAX_ALIGN_UNMEASURED) { l->over = true; return; }
    if (!l->c) l->c = pcrec_arena_alloc(&cx->arena,
                                         PCREC_LC_MAX_ALIGN_UNMEASURED * sizeof *l->c);
    l->c[l->n++] = *c;
}

/* A consumed leaf: joins every entry whose position-0 set it meets. */
static void lc_pleaf(LcPWalk *w, const Ast *a, const LcEdge *e, LcIv off)
{
    if (w->dead) return;
    unsigned char s[32];
    pcrec_cls_bits(w->m->cx, a, s);
    LcCand c = { a, e, off.lo, off.hi };
    for (int b = 0; b < 256; b++)
        if ((s[b >> 3] >> (b & 7)) & 1 && (w->set->bits[b >> 3] >> (b & 7)) & 1)
            lc_cand_put(w->m->cx, &w->mem[b], &c);
    if (w->run->whole_len >= 2) {
        for (int i = 0; i < 32; i++)
            if (s[i] & w->run->pos[0][i]) { lc_cand_put(w->m->cx, &w->rc, &c); break; }
    }
}

static PCREC_OWN_FRAME LcIv lc_pwalk(LcPWalk *w, const Ast *a, const LcEdge *e, LcIv off);

/* A CAT spine, elements in pattern order, each with its edge. */
static PCREC_OWN_FRAME LcIv lc_pwalk_cat(LcPWalk *w, const Ast *a, const LcEdge *e, LcIv off)
{
    Ctx *cx = w->m->cx;
    int k = 0;
    for (const Ast *x = a; x->k == A_CAT; x = x->l) k++;
    const Ast **sp = pcrec_arena_alloc(&cx->arena, (size_t)k * sizeof *sp);
    LcEdge *le = pcrec_arena_alloc(&cx->arena, (size_t)k * sizeof *le);
    LcEdge *re = pcrec_arena_alloc(&cx->arena, (size_t)k * sizeof *re);
    int j = 0;
    for (const Ast *x = a; x->k == A_CAT; x = x->l) sp[j++] = x;
    for (j = 0; j < k; j++) {
        le[j] = (LcEdge){ sp[j], LE_CAT_L, 0, 0, j ? &le[j - 1] : e };
        re[j] = (LcEdge){ sp[j], LE_CAT_R, 0, 0, j ? &le[j - 1] : e };
    }
    LcIv cur = off;
    for (int i = 0; i <= k; i++) {
        const Ast *el = i ? sp[k - i]->r : sp[k - 1]->l;
        const LcEdge *ee = i ? &re[k - i] : &le[k - 1];
        LcIv d = lc_pwalk(w, el, ee, cur);
        cur.lo = lc_add(cur.lo, d.lo);
        cur.hi = lc_add(cur.hi, d.hi);
    }
    return (LcIv){ cur.lo - off.lo >= 0 ? cur.lo - off.lo : 0,
                   cur.hi >= PCREC_W_UNBOUNDED ? PCREC_W_UNBOUNDED : cur.hi - off.hi };
}

/* The byte width interval of `a`, recording every consumed leaf with its
 * first-copy offset interval `off` and its edge path `e`. */
static PCREC_OWN_FRAME LcIv lc_pwalk(LcPWalk *w, const Ast *a, const LcEdge *e, LcIv off)
{
    switch (a->k) {
    case A_CAT:
        return lc_pwalk_cat(w, a, e, off);
    case A_ALT: {
        LcIv r = { PCREC_W_UNBOUNDED, 0 };
        PCREC_SPINE_EACH(b, a, A_ALT) {
            LcIv d = lc_pwalk(w, b, e, off);
            if (d.lo < r.lo) r.lo = d.lo;
            if (d.hi > r.hi) r.hi = d.hi;
        }
        return r;
    }
    case A_CAP:
    case A_BOOL: case A_ATOMIC:
    case A_WCLASS:
        return lc_pwalk(w, a->l, e, off);
    case A_CLASS:
        lc_pleaf(w, a, e, off);
        return (LcIv){ 1, 1 };
    case A_REP: {
        LcEdge *re = pcrec_arena_alloc(&w->m->cx->arena, sizeof *re);
        *re = (LcEdge){ a, LE_REP, 0, 0, e };
        int rmin = a->u.rep.rmin, rmax = a->u.rep.rmax;
        w->dead += rmax == 0;
        LcIv b = lc_pwalk(w, a->l, re, off);
        w->dead -= rmax == 0;
        re->bmin = b.lo;
        re->bmax = b.hi;
        return (LcIv){ pcrec_sat_mul(b.lo, rmin, PCREC_W_UNBOUNDED),
                       rmax < 0 ? (b.hi ? PCREC_W_UNBOUNDED : 0)
                                : pcrec_sat_mul(b.hi, rmax, PCREC_W_UNBOUNDED) };
    }
    case A_LOOK:
        return (LcIv){ 0, 0 };
    case A_EMPTY:
    case A_EOL:
    case A_CTX:
    case A_GSTART:
    case A_KRESET:
    case A_CALLOUT:
    case A_BREF:
    case A_VAR:
    case A_CALL: {
        PdDesc d = pcrec_pd_node(w->m->cx, &w->m->pd, a, NULL, NULL);
        return d.ng < 0 ? (LcIv){ 0, PCREC_W_UNBOUNDED } : (LcIv){ 0, 0 };
    }
    }
    return (LcIv){ 0, PCREC_W_UNBOUNDED };   /* unreachable under -Wswitch */
}

/* ---- the alignments: one LINE each way from the entry's position ------ */

/* The distances a map tracks: offsets -1 .. -LC_TRACK (the cut's count). */
#define LC_TRACK ((int)(8 * sizeof(uint64_t)))
/* A line's pending material, nearest first (top of the stack). */
enum { LI_NODE, LI_COPIES, LI_STOP };
typedef struct {
    unsigned char kind;
    const Ast    *a;
    int           lo, hi;    /* LI_COPIES: the copy count, hi -1 = unbounded */
} LcItem;
/* A line's pending-item bound. Items are popped NEAREST first, so a push that
 * finds the stack full holds the very next material: the line is ENDED where
 * it stands (`full`, read before the next pop as a wall at the cursor), never
 * continued past the item it could not hold (review r258 F1: dropping that
 * item placed farther bytes at the cursor's distance, an over-check). */
#define LC_STACK 48

/* One alignment's map: covered offsets (bit d-1 for offset -d), the sets and
 * exact marks of -1..-PCREC_LC_MAX_BACK, and where a wall ended it. */
typedef struct {
    uint64_t      cov;
    int           end;
    unsigned char ex;
    unsigned char set[PCREC_LC_MAX_BACK][32];
} LcMap;

/* One line under construction: its map, the distance walked, the chain edge
 * consulted next, the instance's copy choice per REP edge, its stack. */
typedef struct {
    LcMap         map;
    bool          right, crossed, full;
    int           dist;
    const LcEdge *edge;
    int           ci;        /* the next REP edge's index into `copy` */
    int           nst;
    LcItem        st[LC_STACK];
} LcLine;

/* The enumeration's shared state for one instance. */
typedef struct {
    LcMemo        *m;
    const LbDescs *lb;
    const int     *copy;     /* per REP edge, chain order: c < rmin, or -1 = tail */
    int            nmaps, nenum;
    bool           gap, over;
    LcMap         *maps;     /* PCREC_LC_MAX_ALIGN_UNMEASURED of them */
} LcEnum;

/* One compile's working storage for every entry's enumeration, allocated
 * once and reused entry after entry (r258 F12: a fixed array per member entry
 * held up to 256 x 16 x 16 maps for the whole compile); an entry's result is
 * copied out into its `LcEntry`, so nothing here outlives `lc_entry`. */
typedef struct {
    LcMap  *maps;            /* an entry's met maps, 16 x 16 */
    LcMap  *lm;              /* an instance's left and right line results, 2 x 16 */
    LcLine *ln;              /* an instance's starting line */
} LcScratch;

static void lc_push(LcLine *l, unsigned char kind, const Ast *a, int lo, int hi)
{
    if (l->nst == LC_STACK) {    /* the next material does not fit: the line ends here */
        l->full = true;
        return;
    }
    l->st[l->nst++] = (LcItem){ kind, a, lo, hi };
}

/* Places one byte set `s` (NULL = unknown, all bytes) at left distance `d`
 * in `l`'s map; false where the meet is empty (no match goes through). */
static bool lc_place(LcEnum *x, LcLine *l, int d, const unsigned char *s, bool exact)
{
    if (d < 1 || d > LC_TRACK) return true;
    if (!l->right && l->crossed) { x->gap = true; return true; }
    uint64_t bit = (uint64_t)1 << (d - 1);
    if (d <= PCREC_LC_MAX_BACK) {
        unsigned char *t = l->map.set[d - 1];
        unsigned char eb = (unsigned char)(1u << (d - 1));
        if (l->map.cov & bit) {
            bool any = false;
            for (int i = 0; i < 32; i++) {
                if (s) t[i] &= s[i];
                any |= t[i] != 0;
            }
            if (!any) return false;
            if (!exact) l->map.ex &= (unsigned char)~eb;
        } else {
            if (s) memcpy(t, s, 32);
            else memset(t, 0xFF, 32);
            if (exact) l->map.ex |= eb;
        }
    }
    l->map.cov |= bit;
    return true;
}

/* Places group `g`, right-aligned at left distance `d0` (its last position
 * at `d0 + 1`), for a left line; for a right line, at right distance `d0`
 * past the entry's position (its positions left of the entry only). */
static bool lc_place_group(LcEnum *x, LcLine *l, const PdGroup *g, int d0)
{
    for (long long i = 0; i < g->w && i < LC_TRACK + d0 + 1; i++) {
        int d = l->right ? (int)(i - d0) : (int)(d0 + 1 + i);
        const unsigned char *s = i < g->n ? g->pos[g->n - 1 - i] : NULL;
        if (!lc_place(x, l, d, s, g->exact && i < g->n)) return false;
    }
    return true;
}

static void lc_line_run(LcEnum *x, LcLine *l, int depth);

/* A finished line: its map kept (an over-bound count marks the entry). */
static void lc_line_done(LcEnum *x, LcLine *l)
{
    x->nenum++;
    if (x->nenum > PCREC_LC_MAX_ALIGN_UNMEASURED) { x->over = true; return; }
    x->maps[x->nmaps++] = l->map;
}

/* Runs one fork of `l`: a copy whose top item was replaced by the choice. */
static void lc_fork(LcEnum *x, const LcLine *l, int depth, const PdGroup *g, bool lb,
                    const Ast *push)
{
    LcLine *f = pcrec_arena_alloc(&x->m->cx->arena, sizeof *f);
    *f = *l;
    if (g) {
        if (lb) {
            if (!lc_place_group(x, f, g, f->dist)) { x->nenum++; return; }
        } else {
            if (!f->right) {
                if (!lc_place_group(x, f, g, f->dist)) { x->nenum++; return; }
            }
            f->dist = (int)(f->dist + g->w > LC_TRACK * 2 ? LC_TRACK * 2 : f->dist + g->w);
            /* a variable piece's own positions are placed; what lies beyond
             * it moves with its width (a GAP, unit (b)1) */
            f->crossed = true;
        }
    }
    if (push) lc_push(f, LI_NODE, push, 0, 0);
    lc_line_run(x, f, depth + 1);
}

/* The piece `d` at the line's cursor: one group placed, several a choice. */
static void lc_piece(LcEnum *x, LcLine *l, int depth, PdDesc d, bool *stop)
{
    if (d.ng < 0) {                   /* a wall: the map ends here */
        if (!l->right) l->map.end = l->dist;
        *stop = true;
        return;
    }
    if (d.ng == 1) {
        if (!l->right && !lc_place_group(x, l, &d.g[0], l->dist)) {
            x->nenum++;
            *stop = true;
            l->nst = -1;
            return;
        }
        l->dist += (int)(d.g[0].w > LC_TRACK * 2 ? LC_TRACK * 2 : d.g[0].w);
        return;
    }
    for (int i = 0; i < d.ng; i++) lc_fork(x, l, depth, &d.g[i], false, NULL);
    *stop = true;
    l->nst = -1;
}

/* The described copies `X{lo,hi}` of `body` as ONE piece (no lookbehind of
 * the body placed): the union over the counts of the body's powers. */
static PdDesc lc_copies_desc(LcEnum *x, const Ast *body, int lo, int hi)
{
    Ctx *cx = x->m->cx;
    if (hi < 0) return pcrec_pd_none();
    PdDesc b = lc_desc(x->m, body), acc = pcrec_pd_none();
    if (b.ng < 0) return b;
    for (int c = lo; c <= hi; c++) {
        PdDesc p = pcrec_pd_pow(cx, &x->m->pd, b, c);
        acc = c == lo ? p : pcrec_pd_alt(cx, &x->m->pd, acc, p);
        if (acc.ng < 0) return acc;
        if (c - lo > x->m->pd.max_groups && hi > c) {
            bool w0 = true;
            for (int i = 0; i < b.ng; i++) w0 &= b.g[i].w == 0;
            if (!w0) return pcrec_pd_none();
            break;
        }
    }
    return acc;
}

/* The lookbehind `a` at the line's cursor: placed per the fact (one fork per
 * stated width group), or nothing where the fact leaves it unplaced. */
static void lc_lookbehind(LcEnum *x, LcLine *l, int depth, const Ast *a, bool *stop)
{
    const LbItem *it = NULL;
    for (int i = 0; i < x->lb->n; i++)
        if (x->lb->it[i].node == a) { it = &x->lb->it[i]; break; }
    if (!it || it->place != LB_PLACED || it->desc.ng < 1) return;   /* the fact's placement */
    if (l->right) {
        /* a lookbehind right of the entry places only where it reaches left */
        if (it->desc.g[it->desc.ng - 1].w <= l->dist) return;
        if (l->crossed) { x->gap = true; return; }
    }
    if (it->desc.ng == 1) {
        if (!lc_place_group(x, l, &it->desc.g[0], l->dist)) {
            x->nenum++;
            *stop = true;
            l->nst = -1;
        }
        return;
    }
    for (int i = 0; i < it->desc.ng; i++) lc_fork(x, l, depth, &it->desc.g[i], true, NULL);
    *stop = true;
    l->nst = -1;
}

/* The next path edge's material for the line, or false at the root. */
static bool lc_line_edge(LcEnum *x, LcLine *l)
{
    const LcEdge *e = l->edge;
    if (!e) return false;
    l->edge = e->up;
    switch (e->kind) {
    case LE_CAT_L:
        if (l->right) lc_push(l, LI_NODE, e->node->r, 0, 0);
        return true;
    case LE_CAT_R:
        if (!l->right) lc_push(l, LI_NODE, e->node->l, 0, 0);
        return true;
    }
    int rmin = e->node->u.rep.rmin, rmax = e->node->u.rep.rmax;
    int c = x->copy[l->ci++];
    if (!l->right) {
        if (c >= 0) lc_push(l, LI_COPIES, e->node->l, c, c);
        else lc_push(l, LI_COPIES, e->node->l, rmin, rmax < 0 ? -1 : rmax - 1);
    } else {
        if (c >= 0) lc_push(l, LI_COPIES, e->node->l, rmin - 1 - c, rmax < 0 ? -1 : rmax - 1 - c);
        else lc_push(l, LI_COPIES, e->node->l, 0, rmax < 0 ? -1 : rmax - 1 - rmin);
    }
    return true;
}

/* Walks line `l` to its end, forking at every choice; each finished line's
 * map joins `x->maps`. */
static void lc_line_run(LcEnum *x, LcLine *l, int depth)
{
    for (;;) {
        bool stop = false;
        if (x->over || x->gap) return;
        if (l->full) {                /* a wall at the cursor: nothing beyond is read */
            if (!l->right) l->map.end = l->dist;
            break;
        }
        if (depth > PCREC_LC_MAX_ALIGN_UNMEASURED) { x->over = true; return; }
        if (l->right ? l->dist >= x->lb->maxw : l->dist >= LC_TRACK) break;
        if (!l->nst && !lc_line_edge(x, l)) break;
        if (!l->nst) continue;
        LcItem it = l->st[--l->nst];
        if (it.kind == LI_STOP) break;
        if (it.kind == LI_COPIES) {
            if (it.lo == it.hi) {
                int n = it.lo > PCREC_LC_MAX_BACK + 1 ? PCREC_LC_MAX_BACK + 1 : it.lo;
                if (n < it.lo) lc_push(l, LI_STOP, NULL, 0, 0);
                for (int i = 0; i < n; i++) lc_push(l, LI_NODE, it.a, 0, 0);
            } else {
                lc_piece(x, l, depth, lc_copies_desc(x, it.a, it.lo, it.hi), &stop);
            }
            if (stop) { if (l->nst >= 0) break; return; }
            continue;
        }
        const Ast *a = it.a;
        switch (a->k) {
        case A_CAT:
            if (l->right) { lc_push(l, LI_NODE, a->r, 0, 0); lc_push(l, LI_NODE, a->l, 0, 0); }
            else          { lc_push(l, LI_NODE, a->l, 0, 0); lc_push(l, LI_NODE, a->r, 0, 0); }
            continue;
        case A_ALT:
            if (lc_bearing(x->m, a)) {
                PCREC_SPINE_EACH(b, a, A_ALT) lc_fork(x, l, depth, NULL, false, b);
                return;
            }
            lc_piece(x, l, depth, lc_desc(x->m, a), &stop);
            break;
        case A_CAP:
        case A_BOOL: case A_ATOMIC:
        case A_WCLASS:
            lc_push(l, LI_NODE, a->l, 0, 0);
            continue;
        case A_CLASS:
            lc_piece(x, l, depth, lc_desc(x->m, a), &stop);
            break;
        case A_REP:
            lc_push(l, LI_COPIES, a->l, a->u.rep.rmin, a->u.rep.rmax);
            continue;
        case A_LOOK:
        case A_CTX:
            if (lc_is_lb(a)) lc_lookbehind(x, l, depth, a, &stop);
            break;
        case A_EMPTY:
        case A_EOL:
        case A_GSTART:
        case A_KRESET:
        case A_CALLOUT:
        case A_BREF:
        case A_VAR:
        case A_CALL:
            lc_piece(x, l, depth, pcrec_pd_node(x->m->cx, &x->m->pd, a, NULL, NULL), &stop);
            break;
        }
        if (stop) {
            if (l->nst < 0) return;   /* forked or dropped: its forks finished */
            break;                    /* a wall: the line ends here */
        }
    }
    lc_line_done(x, l);
}

/* The left and the right lines of one instance (leaf `c`, copy choice
 * `copy`), every alignment's map met and appended to `out`; false where the
 * entry is not stated (`*why`). */
static bool lc_instance(LcMemo *m, const LbDescs *lb, const LcScratch *sc, const LcCand *c,
                        const int *copy, LcMap *out, int *nout, int *nenum, unsigned char *why)
{
    LcEnum L = { m, lb, copy, 0, 0, false, false, sc->lm };
    LcEnum R = { m, lb, copy, 0, 0, false, false, sc->lm + PCREC_LC_MAX_ALIGN_UNMEASURED };
    LcLine *ln = sc->ln;
    memset(ln, 0, sizeof *ln);
    ln->map.end = LC_TRACK;
    ln->edge = c->edge;
    lc_line_run(&L, ln, 0);
    memset(ln, 0, sizeof *ln);
    ln->map.end = LC_TRACK;
    ln->right = true;
    ln->edge = c->edge;
    if (!L.gap && !L.over) lc_line_run(&R, ln, 0);
    if (L.gap || R.gap) { *why = LC_NOT_GAP; return false; }
    *nenum += L.nenum * (R.nenum ? R.nenum : 1);
    if (L.over || R.over || *nenum > PCREC_LC_MAX_ALIGN_UNMEASURED) {
        *why = LC_NOT_CAP;
        return false;
    }
    for (int i = 0; i < L.nmaps; i++) {
        for (int j = 0; j < (R.nenum ? R.nmaps : 1); j++) {
            LcMap a = L.maps[i];
            bool live = true;
            if (R.nenum) {
                const LcMap *r = &R.maps[j];
                for (int d = 1; d <= PCREC_LC_MAX_BACK && live; d++) {
                    uint64_t bit = (uint64_t)1 << (d - 1);
                    if (!(r->cov & bit)) continue;
                    unsigned char eb = (unsigned char)(1u << (d - 1));
                    if (a.cov & bit) {
                        bool any = false;
                        for (int k = 0; k < 32; k++) any |= (a.set[d - 1][k] &= r->set[d - 1][k]) != 0;
                        live = any;
                        if (!(r->ex & eb)) a.ex &= (unsigned char)~eb;
                    } else {
                        memcpy(a.set[d - 1], r->set[d - 1], 32);
                        a.ex = (unsigned char)((a.ex & ~eb) | (r->ex & eb));
                    }
                }
                a.cov |= r->cov;
            }
            if (live) out[(*nout)++] = a;
        }
    }
    return true;
}

/* The LC of one entry: its candidates expanded to instances (one per copy
 * choice of every repeat on the path) inside its window [wlo, whi], the
 * alignments enumerated, united. */
static LcEntry *lc_entry(LcMemo *m, const LbDescs *lb, const LcScratch *sc, const LcCands *cs,
                         long long wlo, long long whi)
{
    Ctx *cx = m->cx;
    LcEntry *e = pcrec_arena_alloc(&cx->arena, sizeof *e);
    memset(e, 0, sizeof *e);
    if (cs->over) { e->st = LC_NOT_CAP; return e; }
    LcMap *maps = sc->maps;
    int nmaps = 0, nenum = 0, ninst = 0;
    for (int ci = 0; ci < cs->n; ci++) {
        const LcCand *c = &cs->c[ci];
        const LcEdge *reps[PCREC_LC_MAX_ALIGN_UNMEASURED];
        int nrep = 0;
        long long ncomb = 1;
        for (const LcEdge *g = c->edge; g; g = g->up) {
            if (g->kind != LE_REP) continue;
            int rmin = g->node->u.rep.rmin, rmax = g->node->u.rep.rmax;
            long long k = rmin + (rmax < 0 || rmax > rmin);
            if (nrep == PCREC_LC_MAX_ALIGN_UNMEASURED) { e->st = LC_NOT_CAP; return e; }
            reps[nrep++] = g;
            ncomb *= k;
            if (ncomb > PCREC_LC_MAX_ALIGN_UNMEASURED) { e->st = LC_NOT_CAP; return e; }
        }
        int copy[PCREC_LC_MAX_ALIGN_UNMEASURED];
        for (long long comb = 0; comb < ncomb; comb++) {
            long long q = comb, lo = c->lo, hi = c->hi;
            for (int r = 0; r < nrep; r++) {
                const LcEdge *g = reps[r];
                int rmin = g->node->u.rep.rmin, rmax = g->node->u.rep.rmax;
                int k = rmin + (rmax < 0 || rmax > rmin);
                int ch = (int)(q % k);
                q /= k;
                if (ch < rmin) {
                    copy[r] = ch;
                    lo = lc_add(lo, pcrec_sat_mul(g->bmin, ch, PCREC_W_UNBOUNDED));
                    hi = lc_add(hi, pcrec_sat_mul(g->bmax, ch, PCREC_W_UNBOUNDED));
                } else {
                    copy[r] = -1;
                    lo = lc_add(lo, pcrec_sat_mul(g->bmin, rmin, PCREC_W_UNBOUNDED));
                    hi = rmax < 0 ? (g->bmax ? PCREC_W_UNBOUNDED : hi)
                       : lc_add(hi, pcrec_sat_mul(g->bmax, rmax - 1, PCREC_W_UNBOUNDED));
                }
            }
            if (lo > whi || hi < wlo) continue;
            if (++ninst > PCREC_LC_MAX_ALIGN_UNMEASURED) { e->st = LC_NOT_CAP; return e; }
            if (!lc_instance(m, lb, sc, c, copy, maps, &nmaps, &nenum, &e->st)) return e;
        }
    }
    if (!ninst) { e->st = LC_EMPTY; return e; }
    if (!nmaps) { e->st = LC_NEVER; return e; }
    int wt = LC_TRACK;
    for (int i = 0; i < nmaps; i++) {
        int len = 0;
        while (len < maps[i].end && len < LC_TRACK && (maps[i].cov >> len & 1)) len++;
        if (len < wt) wt = len;
    }
    e->w = (unsigned char)(wt < PCREC_LC_MAX_BACK ? wt : PCREC_LC_MAX_BACK);
    e->cut = (unsigned char)(wt - e->w);
    e->st = e->w ? LC_STATED : LC_EMPTY;
    for (int d = 0; d < e->w; d++) {
        bool same = true, ex = true;
        for (int i = 0; i < nmaps; i++) {
            for (int k = 0; k < 32; k++) e->set[d][k] |= maps[i].set[d][k];
            if (i && memcmp(maps[i].set[d], maps[0].set[d], 32)) same = false;
            ex &= (maps[i].ex >> d) & 1;
        }
        if (same && ex) e->exact |= (unsigned char)(1u << d);
    }
    /* A stated position no byte can fill (an empty class, `[^\x00-\xff]` in byte mode) means no alignment
     * matches: the entry never takes part in a match. State NEVER, no context: an empty term is not a context
     * the kit takes (it refuses the span), and withholding a context is always answer-safe. */
    for (int d = 0; d < e->w; d++) {
        bool any = false;
        for (int k = 0; k < 32; k++) any |= e->set[d][k] != 0;
        if (!any) {
            memset(e->set, 0, sizeof e->set);
            e->w = 0; e->cut = 0; e->exact = 0; e->st = LC_NEVER;
            break;
        }
    }
    return e;
}

LandCtx pcrec_landmark_ctx(Ctx *cx, const Ast *root, const LbDescs *lb, const ReqSet *set,
                           const ReqRun *run)
{
    LandCtx out;
    memset(&out, 0, sizeof out);
    LcMemo m;
    lc_memo_init(&m, cx);
    LcPWalk *w = pcrec_arena_alloc(&cx->arena, sizeof *w);
    memset(w, 0, sizeof *w);
    *w = (LcPWalk){ .m = &m, .set = set, .run = run };
    lc_pwalk(w, root, NULL, (LcIv){ 0, 0 });
    LcScratch sc = {
        pcrec_arena_alloc(&cx->arena, PCREC_LC_MAX_ALIGN_UNMEASURED * PCREC_LC_MAX_ALIGN_UNMEASURED *
                                      sizeof *sc.maps),
        pcrec_arena_alloc(&cx->arena, 2 * PCREC_LC_MAX_ALIGN_UNMEASURED * sizeof *sc.lm),
        pcrec_arena_alloc(&cx->arena, sizeof *sc.ln),
    };
    for (int b = 0; b < 256; b++) {
        if (!((set->bits[b >> 3] >> (b & 7)) & 1)) continue;
        out.member[b] = lc_entry(&m, lb, &sc, &w->mem[b], 0, set->maxoff[b]);
    }
    if (run->whole_len >= 2) {
        int lo, hi;
        pcrec_run_cons(run, &lo, &hi);
        LcEntry *e;
        if (run->whole_maxoff < 0) {          /* LC IS NOT STATED (i): K < 0 */
            e = pcrec_arena_alloc(&cx->arena, sizeof *e);
            memset(e, 0, sizeof *e);
            e->st = LC_NOT_KNEG;
        } else if (lo > 0 || lo == hi) {      /* THE EMPTY CLAUSE (r248 F1) */
            e = pcrec_arena_alloc(&cx->arena, sizeof *e);
            memset(e, 0, sizeof *e);
            e->st = LC_EMPTY;
        } else {
            e = lc_entry(&m, lb, &sc, &w->rc, pcrec_run_omin(run), run->whole_maxoff);
        }
        out.run = e;
    }
    return out;
}
