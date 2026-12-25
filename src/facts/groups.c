/* [ENG-TDFA] U3 — THE GROUP OFFSETS: per declared group, can emitted code set
 * it, and where do its two boundaries lie against the match span
 * (docs/design/dfa_engine/fixcap_design.md section 2, rev 3; the fact
 * `group_offsets`, E1 core, `facts.def`).
 *
 * THE VALUE, per group, is section 2.1's first-match table (`go_rows` below):
 * `tracked (read: delivered)` for a reached delivering call's `deliver->to`
 * slot; `dead` where no live occurrence exists; `tracked (<reason>)` for the
 * first reason met; else `fixed`, both boundaries at a consumed anchor
 * (`S+k` from the match start, `E-k` from the match end; section 2.1a). The
 * definition is universal over accepting paths, so it holds for ANY match of
 * the pattern and uses no priority reasoning.
 *
 * ONE WALK, THE LIVENESS WALK'S (section 2.3, r230 F2). Every node is first
 * asked `pcrec_live_arm` (src/opt/atomic.c), the per-node arms
 * `pcrec_has_live_capture` walks: `GROUP` records an occurrence, `DELIVERS`
 * adds the call's `deliver->to` slots to the delivered set D, `PRUNE` (an
 * `A_REP{0,0}`) turns the rest of the subtree into a SCAN that records no
 * occurrence and no delivery; and WHETHER AND WHERE the walk descends is
 * the arm's answer too, the kind being read only for offset arithmetic and
 * a leaf's reasons (`go_visit`; r240 F4). So "some group is not dead" is
 * that predicate's whole-tree answer by construction, and the kind mask's
 * `live_capture` bit is derived from this record (`pcrec_group_offsets_live`;
 * src/facts/kinds.c). A delivering call reached with no `deliver->to` slot,
 * the one shape on which the two could differ, is refused by the composer
 * before E1; here it is an internal-error refusal, never a silent `dead`.
 *
 * THE SCAN half is why a pruned subtree is still visited: the pattern-level
 * reasons are about what the pattern CONTAINS, wherever it sits, because a
 * definition under `{0}` runs where it is called (`(?(DEFINE)(a\K))x(?1)`):
 * a backreference anywhere reads its groups (`read`), a `\K` anywhere moves
 * the reported start (`start-reset`), a callout anywhere observes the slots
 * (`callout`). `verb` (section 2.1) has no row: pcrec parses no backtracking
 * verb, and the row joins with the first producer (D77).
 *
 * COST (section 2.1, r228 S9): O(nodes). Every compound node's BYTE WIDTH is
 * memoised (`go_width`, a node-keyed table in the derivation's scope), and
 * one top-down pass carries each node's offset from S (`so`) and to E (`eo`)
 * as running sums over a spine's elements, never re-summed per child. A
 * spliced call's width is its callee's, read through the same memo, so a
 * chain of calls costs each callee once.
 *
 * WIDTHS ARE BYTES (section 2.1): a class is one byte under a one-byte
 * encoding and on the LOWERED tree (`e == NULL`: the E2 invariance's class
 * arm, the constant 1, where a multi-byte class is an `A_WCLASS` over byte
 * classes); on a utf8 STRUCTURAL tree it is fixed only where every member
 * encodes to the same length. A caseless class is already its folded
 * members (D23), so `(?i)k` holds U+212A and is not fixed there. The four
 * width derivations of section 2.2 are not unified (the register row's
 * trigger is a second byte-width reader); this is the tree's one per-node
 * BYTE width.
 *
 * THE E2 INVARIANCE (`pf_check_e1`, src/facts/facts.c) re-runs this walk on
 * the lowered tree and refuses the compile where any group moved: the utf8
 * class arm checked against the lowering, which shares no code with it. */

#include <stdint.h>
#include <string.h>

#include "core/internal.h"
#include "enc/enc.h"
#include "facts/facts_derive.h"

/* An offset or width that is not a constant: a variable width, an unknown
 * offset, or one past the width ceiling (`PCREC_W_UNBOUNDED`). */
static const long long go_var = -1;

/* One live occurrence's facts: the FIRST occurrence's path reason and
 * boundaries (a second makes the group `repeated`), and the count. */
typedef struct {
    int           nlive;
    unsigned char path;      /* PfGoReason: UNSET_PATH, LOOKAROUND or NONE */
    PfGoBound     start, end;
} GoOcc;

/* One memo slot: a compound node and its byte width. */
typedef struct {
    const Ast *node;
    long long  w;
} GoMemo;

/* The walk's state, all of it scope-owned except the arena record built at
 * the end. */
typedef struct {
    Ctx            *cx;
    Scope          *sc;
    const PcrecEnc *e;       /* NULL: the lowered tree, every class one byte */
    GoMemo         *memo;
    size_t          mcap, mn;
    int             ngroups;
    GoOcc          *occ;     /* [1..ngroups] */
    unsigned char  *read;    /* [1..ngroups]: a backreference names it */
    PcrecKeyMap     lists;   /* the shared member lists already in `read` */
    int             nref;    /* references met, and members read for them */
    long long       members; /* (PCREC_WALK_TRACE) */
    unsigned char  *deliv;   /* [1..ngroups]: in D */
    bool            kreset, callout;
} GoWalk;

/* `a + b` for two known offsets or widths, `go_var` where either is not
 * known or the sum reaches the width ceiling. */
static long long go_add(long long a, long long b)
{
    long long r;
    if (a < 0 || b < 0) return go_var;
    r = pcrec_sat_add(a, b, PCREC_W_UNBOUNDED);
    return r >= PCREC_W_UNBOUNDED ? go_var : r;
}

/* `n` copies of a known width, `go_var` past the ceiling. */
static long long go_mul(long long n, long long w)
{
    long long r;
    if (n < 0 || w < 0) return go_var;
    r = pcrec_sat_mul(n, w, PCREC_W_UNBOUNDED);
    return r >= PCREC_W_UNBOUNDED ? go_var : r;
}

/* The slot for `a` in the memo (its own or the empty one where it would go). */
static GoMemo *go_memo_slot(GoMemo *tab, size_t cap, const Ast *a)
{
    size_t i = (size_t)((((uintptr_t)a >> 4) * 0x9E3779B1u) & (cap - 1));
    while (tab[i].node && tab[i].node != a) i = (i + 1) & (cap - 1);
    return &tab[i];
}

/* Records `a`'s width, doubling the table at half load. */
static void go_memo_put(GoWalk *g, const Ast *a, long long w)
{
    GoMemo *s;
    if (2 * (g->mn + 1) > g->mcap) {
        size_t ncap = g->mcap * 2;
        GoMemo *nt = pcrec_scope_calloc(g->sc, ncap, sizeof *nt);
        for (size_t i = 0; i < g->mcap; i++)
            if (g->memo[i].node) *go_memo_slot(nt, ncap, g->memo[i].node) = g->memo[i];
        pcrec_scope_free(g->sc, g->memo);
        g->memo = nt;
        g->mcap = ncap;
    }
    s = go_memo_slot(g->memo, g->mcap, a);
    if (!s->node) g->mn++;
    s->node = a;
    s->w = w;
}

/* One code point's encoded length under the walk's encoding: 1 on the
 * lowered tree and under a one-byte encoding, its UTF-8 length under utf8,
 * the one multi-byte member (a third is an internal error until it states
 * its rule here). */
static long long go_cp_bytes(const GoWalk *g, unsigned cp)
{
    unsigned char b[4];
    if (!g->e || g->e->max_char_bytes == 1) return 1;
    if (g->e->id != PCREC_ENC_UTF8)
        pcrec_ctx_fail(g->cx, 0, "internal error: [ENG-TDFA] group_offsets has no "
                       "byte-width rule for encoding '%s'", g->e->name);
    return pcrec_utf8_encode(cp, b);
}

/* A class's byte width: every member's encoded length when they agree,
 * else `go_var`. The empty class (it matches nothing) is one byte, what the
 * lowered tree's empty byte class reads. A length is monotone in the code
 * point, so an interval's two ends bound its members'. */
static long long go_class_width(const GoWalk *g, const Ast *a)
{
    long long w = go_var;
    if (a->u.cls.n == 0) return 1;
    for (int i = 0; i < a->u.cls.n; i++) {
        long long lo = go_cp_bytes(g, a->u.cls.iv[i].lo);
        long long hi = go_cp_bytes(g, a->u.cls.iv[i].hi);
        if (lo != hi || (w >= 0 && w != lo)) return go_var;
        w = lo;
    }
    return w;
}

static long long go_width(GoWalk *g, const Ast *a);

/* A compound node's byte width (`go_width` memoises it): a sequence sums,
 * an alternation is fixed where every branch agrees, a repeat is its count
 * of copies (0 for a zero-width body or a zero count, at any count), a
 * spliced call is its callee's (a linked one is not fixed). */
static long long go_width_node(GoWalk *g, const Ast *a)
{
    switch (a->k) {
    case A_CAP: case A_ATOMIC: case A_BOOL: case A_WCLASS:
        return go_width(g, a->l);
    case A_CAT: {
        long long t = 0;
        PCREC_SPINE_EACH(e, a, A_CAT) t = go_add(t, go_width(g, e));
        return t;
    }
    case A_ALT: {
        long long w = -2;
        PCREC_SPINE_EACH(e, a, A_ALT) {
            long long x = go_width(g, e);
            if (x < 0 || (w != -2 && x != w)) return go_var;
            w = x;
        }
        return w;
    }
    case A_REP: {
        long long bw;
        if (a->u.rep.rmax == 0) return 0;
        bw = go_width(g, a->l);
        if (bw == 0) return 0;
        if (a->u.rep.rmin != a->u.rep.rmax) return go_var;
        return go_mul(a->u.rep.rmin, bw);
    }
    case A_CALL:
        return a->u.call.link == CALL_SPLICE && a->u.call.body
             ? go_width(g, a->u.call.body) : go_var;
    case A_CLASS: case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART:
    case A_KRESET: case A_BREF: case A_LOOK: case A_VAR: case A_CALLOUT:
        break;   /* leaves: answered by `go_width` itself */
    }
    return go_var;
}

/* A node's byte width, `go_var` where it is not one constant: leaves
 * directly, every compound node once through the memo. Zero-width nodes
 * (anchors, context nodes, `\G`, `\K`, callouts, lookarounds) are 0; a
 * backreference and a variable are not fixed. */
static long long go_width(GoWalk *g, const Ast *a)
{
    long long w;
    switch (a->k) {
    case A_CLASS:
        return go_class_width(g, a);
    case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART: case A_KRESET:
    case A_CALLOUT: case A_LOOK:
        return 0;
    case A_BREF: case A_VAR:
        return go_var;
    case A_CAP: case A_ATOMIC: case A_BOOL: case A_WCLASS: case A_CAT: case A_ALT:
    case A_REP: case A_CALL:
        break;
    }
    {
        GoMemo *s = go_memo_slot(g->memo, g->mcap, a);
        if (s->node) return s->w;
    }
    w = go_width_node(g, a);
    go_memo_put(g, a, w);
    return w;
}

/* `no` as a group number, refused where the record has no such group. */
static int go_group(const GoWalk *g, int no)
{
    if (no < 1 || no > g->ngroups)
        pcrec_ctx_fail(g->cx, 0, "internal error: [ENG-TDFA] group_offsets met group "
                       "%d of a pattern with %d", no, g->ngroups);
    return no;
}

/* A live occurrence of group `cap->u.cap.no` at offsets `so`/`eo`: counted,
 * and the first one's path reason and boundaries kept. Each boundary ON ITS
 * OWN is S-fixed or E-fixed; the group's own width is needed only to derive
 * one from the other. THE CANONICAL SPELLING (section 2.1, r228 E3): S where
 * S-fixed, else E. */
static void go_occurrence(GoWalk *g, const Ast *cap, long long so, long long eo,
                          unsigned char path)
{
    GoOcc *o = &g->occ[go_group(g, cap->u.cap.no)];
    long long w = go_width(g, cap), k;
    if (o->nlive++) return;
    o->path = path;
    if (so >= 0) o->start = (PfGoBound){ PF_GO_AT_MATCH_START, so };
    else if ((k = go_add(eo, w)) >= 0) o->start = (PfGoBound){ PF_GO_AT_MATCH_END, k };
    if ((k = go_add(so, w)) >= 0) o->end = (PfGoBound){ PF_GO_AT_MATCH_START, k };
    else if (eo >= 0) o->end = (PfGoBound){ PF_GO_AT_MATCH_END, eo };
}

/* A reached delivering call: its plan's `to` slots join D. One with none
 * cannot reach E1 (the composer refuses it, section 2.3), so it is refused
 * here rather than read as delivering nothing. */
static void go_deliver(GoWalk *g, const Ast *call)
{
    const AstDeliver dl = pcrec_call_deliver(call);
    if (dl.n <= 0)
        pcrec_ctx_fail(g->cx, 0, "internal error: [ENG-TDFA] a reached delivering call "
                       "with no deliver_to slot (fixcap_design.md section 2.3)");
    for (int i = 0; i < dl.n; i++)
        g->deliv[go_group(g, dl.to[i])] = 1;
}

static void go_visit(GoWalk *g, const Ast *a, long long so, long long eo,
                     unsigned char path, bool live);

/* A sequence spine's elements, in pattern order, each visited at its own
 * offsets: from S the spine's plus every element before it, to E the
 * spine's plus every element after it (running sums, one pass each way).
 * The element array is taken from the compile's arena (L3: an outer level),
 * not a scope heap entry: no allocator call per spine (r240 F6). Each
 * spine's array is 2 words per element and each node is one spine's element
 * once per derivation, so what this retains until the compile ends is at
 * most 16 bytes per AST node per derivation (two per part: E1, E2). */
static PCREC_OWN_FRAME void go_cat(GoWalk *g, const Ast *a, long long so,
                                   long long eo, unsigned char path, bool live)
{
    int m = 0, i;
    PCREC_SPINE_EACH(e, a, A_CAT) { (void)e; m++; }
    const Ast **el = pcrec_arena_alloc(&g->cx->arena, (size_t)m * sizeof *el);
    long long *eoff = pcrec_arena_alloc(&g->cx->arena, (size_t)m * sizeof *eoff);
    i = m;
    PCREC_SPINE_EACH(e, a, A_CAT) el[--i] = e;
    for (i = m - 1; i >= 0; i--) {
        eoff[i] = eo;
        eo = go_add(eo, go_width(g, el[i]));
    }
    for (i = 0; i < m; i++) {
        go_visit(g, el[i], so, eoff[i], path, live);
        so = go_add(so, go_width(g, el[i]));
    }
}

/* A leaf's pattern-level reasons (a `NONE` arm: nothing below it). They
 * count wherever the leaf sits, a pruned subtree included. */
static void go_note(GoWalk *g, const Ast *a)
{
    switch (a->k) {
    case A_KRESET:
        g->kreset = true;
        return;
    case A_CALLOUT:
        g->callout = true;
        return;
    case A_BREF:
        g->nref++;
        if (a->u.bref.nrefs > 1) {   /* a name's references share its list */
            void **c = pcrec_keymap_at(&g->cx->arena, &g->lists, (uintptr_t)a->u.bref.refs);
            if (*c) return;
            *c = g;
        }
        g->members += a->u.bref.nrefs;
        for (int i = 0; i < a->u.bref.nrefs; i++)
            g->read[go_group(g, a->u.bref.refs[i])] = 1;
        return;
    case A_CLASS: case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART:
    case A_VAR: case A_CALL:
        return;   /* a leaf with no pattern-level reason */
    case A_BOOL:      /* `OPERANDS` */
    case A_WCLASS:
        return;   /* never a `NONE` arm: its byte child is walked (`BODY`) */
    case A_CAP: case A_ATOMIC: case A_LOOK: case A_REP: case A_ALT: case A_CAT:
        return;   /* never a `NONE` arm: `pcrec_live_arm` descends */
    }
}

/* The offsets and path a `BODY` (or `PRUNE`) arm's child `a->l` is walked
 * at. Only this ARITHMETIC is the kind's; whether and where the walk
 * descends is `pcrec_live_arm`'s answer (`go_visit`). */
static void go_body(GoWalk *g, const Ast *a, long long *so, long long *eo,
                    unsigned char *path, bool live)
{
    switch (a->k) {
    case A_LOOK:
        /* the body is no part of the consuming path */
        if (!*path) *path = PF_GR_LOOKAROUND;
        *so = *eo = go_var;
        return;
    case A_REP: {
        /* The LAST iteration sets a group inside: it ends where the repeat
         * ends, and starts after (count - 1) copies of a fixed body; at a
         * zero-width body every earlier copy is empty, at any count (section
         * 2.1's REPEATS). A zero minimum is a path that skips the body. */
        long long bw = go_width(g, a->l);
        if (!live || a->u.rep.rmax == 0) *so = *eo = go_var;
        else if (bw != 0)
            *so = a->u.rep.rmin == a->u.rep.rmax
                ? go_add(*so, go_mul(a->u.rep.rmin - 1, bw)) : go_var;
        if (!*path && a->u.rep.rmin == 0) *path = PF_GR_UNSET_PATH;
        return;
    }
    case A_BOOL:
        return;   /* `OPERANDS`, not `BODY`: `go_visit` places its operands */
    case A_WCLASS:
        /* a wide class's byte child spans the class's own bytes, so it sits
         * at the class's offsets; its width is the child's (`go_width`) */
        return;
    case A_ATOMIC: case A_CAP:
        return;   /* the child spans the wrapper exactly: same offsets */
    case A_CLASS: case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART:
    case A_KRESET: case A_BREF: case A_VAR: case A_CALLOUT: case A_CALL:
    case A_ALT: case A_CAT:
        return;   /* never a `BODY`/`PRUNE` arm: nothing is descended into */
    }
}

/* The walk: `a` sits `so` bytes after S and `eo` bytes before E (`go_var`
 * where not fixed); `path` is the first reason met between the root and
 * here; `live` is false inside a pruned subtree (a SCAN: pattern-level
 * reasons only). EVERY DESCENT DECISION IS `pcrec_live_arm`'s, the one
 * switch `pcrec_has_live_capture` also walks (r240 F4): `NONE` and
 * `DELIVERS` stop, `GROUP`, `BODY` and `PRUNE` go to `a->l`, `SPINE` visits
 * every element. The two walkers differ only where their questions do:
 * that one stops at the first `GROUP`/`DELIVERS` and at a `PRUNE` (its
 * answer is known), this one records the occurrence and goes on, and walks
 * a pruned body as a SCAN. The kind is read only for arithmetic (`go_body`,
 * the spine's offsets) and for a leaf's reasons (`go_note`). Spines
 * iterate; the recursion is one paren level per frame. */
static void go_visit(GoWalk *g, const Ast *a, long long so, long long eo,
                     unsigned char path, bool live)
{
    for (;;) {
        switch (pcrec_live_arm(a)) {
        case PCREC_LIVE_NONE:
            go_note(g, a);
            return;
        case PCREC_LIVE_DELIVERS:
            if (live) go_deliver(g, a);
            return;
        case PCREC_LIVE_GROUP:
            if (live) go_occurrence(g, a, so, eo, path);
            a = a->l;
            continue;
        case PCREC_LIVE_PRUNE:
            live = false;
            go_body(g, a, &so, &eo, &path, live);
            a = a->l;
            continue;
        case PCREC_LIVE_BODY:
            go_body(g, a, &so, &eo, &path, live);
            a = a->l;
            continue;
        /* [CHECKERS] U7b a filter judges the text the left operand took, so
         * its groups sit at no fixed offset, and a `& ~` one's are unset. */
        case PCREC_LIVE_OPERANDS:
            PCREC_FILTER_EACH(f, a)
                go_visit(g, f->body, go_var, go_var,
                         f->neg && !path ? PF_GR_UNSET_PATH : path, live);
            a = a->l;
            continue;
        case PCREC_LIVE_SPINE:
            if (a->k == A_CAT) {
                go_cat(g, a, so, eo, path, live);
            } else {
                unsigned char p = path ? path : PF_GR_UNSET_PATH;
                PCREC_SPINE_EACH(e, a, A_ALT) go_visit(g, e, so, eo, p, live);
            }
            return;
        }
        return;   /* no `default:` (-Wswitch) */
    }
}

/* Section 2.1's per-group table, first match: each row's test reads the
 * walk; the last row (`fixed`) applies when no earlier one does. */
typedef struct {
    unsigned char value, reason;
    bool (*test)(const GoWalk *g, int n);
} GoRow;

static bool go_t_delivered(const GoWalk *g, int n) { return g->deliv[n]; }
static bool go_t_dead(const GoWalk *g, int n)      { return g->occ[n].nlive == 0; }
static bool go_t_unset(const GoWalk *g, int n)     { return g->occ[n].path == PF_GR_UNSET_PATH; }
static bool go_t_look(const GoWalk *g, int n)      { return g->occ[n].path == PF_GR_LOOKAROUND; }
static bool go_t_repeated(const GoWalk *g, int n)  { return g->occ[n].nlive > 1; }
static bool go_t_width(const GoWalk *g, int n)
{
    return !g->occ[n].start.anchor || !g->occ[n].end.anchor;
}
static bool go_t_read(const GoWalk *g, int n)      { return g->read[n]; }
static bool go_t_kreset(const GoWalk *g, int n)    { (void)n; return g->kreset; }
static bool go_t_callout(const GoWalk *g, int n)   { (void)n; return g->callout; }

static const GoRow go_rows[] = {
    { PF_GV_TRACKED, PF_GR_DELIVERED,   go_t_delivered },
    { PF_GV_DEAD,    PF_GR_NONE,        go_t_dead },
    { PF_GV_TRACKED, PF_GR_UNSET_PATH,  go_t_unset },
    { PF_GV_TRACKED, PF_GR_LOOKAROUND,  go_t_look },
    { PF_GV_TRACKED, PF_GR_REPEATED,    go_t_repeated },
    { PF_GV_TRACKED, PF_GR_WIDTH,       go_t_width },
    { PF_GV_TRACKED, PF_GR_READ,        go_t_read },
    { PF_GV_TRACKED, PF_GR_START_RESET, go_t_kreset },
    { PF_GV_TRACKED, PF_GR_CALLOUT,     go_t_callout },
    { PF_GV_FIXED,   PF_GR_NONE,        NULL },
};

GroupOffsets pcrec_group_offsets(Ctx *cx, const Ast *root, const PcrecEnc *e)
{
    Scope sc = pcrec_scope_open(&cx->arena);
    const int ng = (int)cx->ncap;
    /* Plain locals first (L4): the walk record lives in this frame only. */
    GoMemo *memo = pcrec_scope_calloc(&sc, 64, sizeof *memo);
    GoOcc *occ = pcrec_scope_calloc(&sc, (size_t)ng + 1, sizeof *occ);
    unsigned char *read = pcrec_scope_calloc(&sc, (size_t)ng + 1, 1);
    unsigned char *deliv = pcrec_scope_calloc(&sc, (size_t)ng + 1, 1);
    GoWalk g = { .cx = cx, .sc = &sc, .e = e, .memo = memo, .mcap = 64,
                 .ngroups = ng, .occ = occ, .read = read, .deliv = deliv };
    PfGroupOffset *out;
    go_visit(&g, root, 0, 0, PF_GR_NONE, true);
    if (g.nref) pcrec_walk_trace("refread", g.nref, g.members);
    out = pcrec_arena_alloc(&cx->arena, ((size_t)g.ngroups + 1) * sizeof *out);
    for (int n = 1; n <= g.ngroups; n++) {
        const GoRow *r = PCREC_FIRST_ROW(go_rows, row, row->test(&g, n));
        out[n].value  = r->value;
        out[n].reason = r->reason;
        if (r->value != PF_GV_DEAD && g.occ[n].nlive == 1) {
            out[n].start = g.occ[n].start;
            out[n].end   = g.occ[n].end;
        }
    }
    pcrec_scope_close(&sc);
    return (GroupOffsets){ g.ngroups, out };
}

bool pcrec_group_offsets_live(const GroupOffsets *go)
{
    for (int n = 1; n <= go->ngroups; n++)
        if (go->g[n].value != PF_GV_DEAD) return true;
    return false;
}

bool pcrec_group_offsets_resolved(const GroupOffsets *go)
{
    for (int n = 1; n <= go->ngroups; n++)
        if (go->g[n].value == PF_GV_TRACKED) return false;
    return true;
}

bool pcrec_group_offsets_equal(const GroupOffsets *a, const GroupOffsets *b)
{
    if (a->ngroups != b->ngroups) return false;
    for (int n = 1; n <= a->ngroups; n++) {
        const PfGroupOffset *x = &a->g[n], *y = &b->g[n];
        if (x->value != y->value || x->reason != y->reason ||
            x->start.anchor != y->start.anchor || x->start.k != y->start.k ||
            x->end.anchor != y->end.anchor || x->end.k != y->end.k)
            return false;
    }
    return true;
}
