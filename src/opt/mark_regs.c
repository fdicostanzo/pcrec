/* src/opt/mark_regs.c -- [ENG-TDFA] from the origins of a finish's threads to
 * registers (docs/design/dfa_engine/tag_design.md section 1).
 *
 * A SLOT is one mark's value as one thread of one view of one state knows it.
 * The origins say, for every step, which slot of the state before each slot of
 * the state after takes its value from. The passes:
 *
 *   edges     the machine's distinct steps, and its starts
 *   live      the slots a reading at E can depend on; the rest are dropped
 *   ties      in every state, which slots stand at a constant distance from each
 *             other on EVERY path: the greatest fixed point, by splitting sets
 *             (`canon`). The position, the start and "unset" are slots 0, 1, 2,
 *             so a slot tied to one of them needs no register
 *   registers one for each other set; a set and the set it comes from share one
 *             where no state holds both, loops first; then greedy colouring
 *   lists     what is left to do on each step, ordered to run one at a time
 *   readings  the marks at E, by state and by what stands at E
 *   merge     src/opt/minimize.c, on (byte class, list) and the readings
 *   ends      after the merge: a loop's list, and where a walk may stop early
 *
 * COST. The worklist of `ties` is first in, first out: a state is then
 * looked at about twice where groups follow one another (`(.*),(.*)`), 5 to 14
 * times where they are nested in loops (`(a(b)*)*`, 8 to 48 deep); last in,
 * first out it grows with the square of the slots. Every slot looked at is
 * charged to the subset budget, in all passes, so each is bounded. */

#include <stdlib.h>
#include <string.h>

#include "opt/mark_regs.h"

enum { S_POS, S_START, S_UNSET, S_FIRST };   /* the slots every state has */

/* A step, or a start (`from` < 0). `src` lists the threads of `from` its byte
 * moves; `feed` where each live slot of `to` takes its value: a slot of `from`,
 * S_POS (the mark is crossed now) or S_UNSET. */
typedef struct {
    int  from, to, rec, nsrc;
    int *src, *feed;
    int  list;
    int  next_in;       /* the next edge into `to`, or -1 */
} Edge;

/* One state's part of the pass: its slots are `num[0 .. nthread * nmark)`, the
 * number of a live one or 0; its sets are `rep[i]`, the lowest slot of slot
 * i's set, and `off[i]`, i's value less that one's. */
typedef struct {
    int *voff;          /* by view: its first thread; the accept is its last */
    int  nthread;
    int *num, n;        /* n: slots, the fixed three among them */
    int *live;          /* by live slot from S_FIRST on: its place in `num` */
    int *rep, *off;     /* NULL: not met yet */
    int *node, nnode;   /* the nodes of its sets above the fixed ones */
    int *nodeof;        /* by slot that leads such a set: its node */
    int  first_in;      /* its first in-edge, or -1 */
    int  id;            /* its number once the others are dropped, or -1 */
} RState;

/* A register-to-be: the states of a tied set and of those that share with it. */
typedef struct {
    int state, slot;
    int parent, pot;    /* union-find: value(node) = value(parent) + pot */
    int next, last;     /* the members of a root */
    int color;
} Node;

typedef struct { int a, b, off, pri; } Move;   /* value(b) after = value(a) before + off */

/* The pass. A local of `pcrec_mark_regs`: what it points at in the pass's scope
 * goes with the scope, and nothing reads it after. */
typedef struct {
    Ctx              *cx;
    const Nfa        *nfa;
    Dfa              *d;
    PcrecOrigins     *o;
    int               nm, ncell;
    uint8_t          *crossed;     /* by chain and mark: the chain crosses it */
    RState           *st;
    Edge             *e;
    int               ne, ecap;
    int              *cellof;      /* state * ncell + cell: its edge, or -1 */
    int               start[2][1 + PCREC_MAX_CTX_ATOMS];
    Node             *nd;
    int               nn;
    int               maxslot;
    PcrecTuples      *lists, *reads;
    PcrecMarkRegs    *r;
} Regs;

/* Doubles heap table `p` of the pass's scope from `*cap` entries of `sz`. */
static void *grow(Scope *sc, void *p, int *cap, size_t sz)
{
    const int n = *cap ? *cap * 2 : 64;
    void *q = pcrec_scope_malloc(sc, (size_t)n * sz);
    if (*cap) memcpy(q, p, (size_t)*cap * sz);
    if (p) pcrec_scope_free(sc, p);
    *cap = n;
    return q;
}

/* The analysis pays from the subset budget its machine was built on: `n` units. */
static void charge(Regs *g, long long n) { pcrec_subset_charge(g->cx, g->d, n); }

/* ---- edges ---- */

int pcrec_fin_preset(const Nfa *nfa, const Dfa *d, int s, int cell, int *out)
{
    const bool last = cell == d->ncls;
    const int c = last ? d->org->nlcls : cell;
    const DView *v = pcrec_fin_view(d, s, last ? d->natoms : d->catom[c]);
    int n = 0;
    for (int i = 0; i < v->nlist; i++)
        if (cls_has(nfa->st[v->list[i]].cls, d->rep[c])) out[n++] = i;
    return n;
}

/* Lays out the threads of each state a walk enters, view after view, each
 * view's accept after its list: the order of a record's cells. */
static void lay_states(Regs *g, Scope *sc)
{
    const int nw = g->d->natoms + 2;
    long long total = 0;
    for (int s = 0; s < g->d->n; s++) {
        RState *t = &g->st[s];
        t->first_in = t->id = -1;
        if (g->o->entered[s] == PCREC_FIN_NEVER) continue;
        t->voff = pcrec_arena_alloc(&g->cx->arena, (size_t)(nw + 1) * sizeof(int));
        for (int w = 0; w < nw; w++)
            t->voff[w + 1] = t->voff[w] + 1
                + (w < nw - 1 ? pcrec_fin_view(g->d, s, w)->nlist : 0);
        t->nthread = t->voff[nw];
        total += (long long)t->nthread * g->nm;
        if (t->nthread * g->nm > g->maxslot) g->maxslot = t->nthread * g->nm;
    }
    charge(g, total);
    g->maxslot += S_FIRST;
    int *num = pcrec_scope_calloc(sc, (size_t)total + 1, sizeof(int));
    for (int s = 0; s < g->d->n; s++) {
        g->st[s].num = num;
        num += g->st[s].nthread * g->nm;
    }
}

static int add_edge(Regs *g, Scope *sc, int from, int to, int rec, const int *src, int nsrc)
{
    if (g->ne == g->ecap) g->e = grow(sc, g->e, &g->ecap, sizeof *g->e);
    Edge *e = &g->e[g->ne];
    *e = (Edge){ .from = from, .to = to, .rec = rec, .nsrc = nsrc, .next_in = g->st[to].first_in };
    if (nsrc) {
        int *own = pcrec_scope_malloc(sc, (size_t)nsrc * sizeof(int));
        memcpy(own, src, (size_t)nsrc * sizeof(int));
        e->src = own;
    }
    g->st[to].first_in = g->ne;
    return g->ne++;
}

/* Every distinct step once, however many classes take it, and the starts. */
static void find_edges(Regs *g, Scope *sc)
{
    const Dfa *d = g->d;
    int *cellof = pcrec_scope_malloc(sc, (size_t)d->n * (size_t)g->ncell * sizeof(int));
    g->cellof = cellof;
    int *src = pcrec_scope_malloc(sc, (size_t)g->maxslot * sizeof(int));
    for (int f = 0; f < 2; f++)
        for (int k = 0; k <= d->natoms; k++)
            g->start[f][k] = g->o->start[f][k] < 0 ? -1
                : add_edge(g, sc, -1, g->o->start[f][k], g->o->startrec[f][k], NULL, 0);
    for (int s = 0; s < d->n; s++) {
        const int first = g->ne;
        for (int c = 0; c < g->ncell; c++) {
            const int to = d->st[s].tr[c];
            int *cell = &cellof[(size_t)s * (size_t)g->ncell + (size_t)c];
            *cell = -1;
            if (to < 0) continue;
            const int n = pcrec_fin_preset(g->nfa, d, s, c, src);
            const int v0 = g->st[s].voff[c == d->ncls ? d->natoms : d->catom[c]];
            charge(g, n);
            for (int i = 0; i < n; i++) src[i] += v0;
            for (int i = first; i < g->ne && *cell < 0; i++)
                if (g->e[i].rec == d->st[s].org[c] && g->e[i].nsrc == n
                    && !memcmp(g->e[i].src, src, (size_t)n * sizeof(int)))
                    *cell = i;
            if (*cell < 0) *cell = add_edge(g, sc, s, to, d->st[s].org[c], src, n);
        }
    }
}

/* Where slot `slot` (thread * nmark + mark) of edge `e`'s target takes its value:
 * -1 the position (the thread crosses the mark on the way), -2 unset, else the
 * slot of the source state. */
static int origin_of(const Regs *g, const Edge *e, int slot)
{
    const int th = slot / g->nm, m = slot % g->nm;
    const int *pair = g->o->rec + g->o->off[e->rec] + 1 + 2 * th;
    if (g->crossed[(size_t)pair[1] * (size_t)g->nm + (size_t)m]) return -1;
    return e->from < 0 ? -2 : e->src[pair[0]] * g->nm + m;
}

/* ---- live ---- */

/* Can a walk end in state `s` with view `w` holding at E? */
static bool reads(const Regs *g, int s, int w)
{
    const int how = g->o->entered[s];
    return how != PCREC_FIN_NEVER && (how == PCREC_FIN_ROW || w == g->d->natoms + 1)
        && pcrec_fin_view(g->d, s, w)->accept;
}

/* Marks the slots a reading depends on, from the readings back over the steps,
 * and numbers them. */
static void find_live(Regs *g, Scope *sc)
{
    typedef struct { int s, slot; } Todo;
    int n = 0, cap = 0;
    Todo *todo = NULL;
#define NEED(S, I) do {                                                     \
        if (!g->st[S].num[I]) {                                             \
            g->st[S].num[I] = 1;                                            \
            if (n == cap) todo = grow(sc, todo, &cap, sizeof *todo);         \
            todo[n++] = (Todo){ (S), (I) };                                 \
        } } while (0)
    for (int s = 0; s < g->d->n; s++)
        for (int w = 0; g->st[s].voff && w < g->d->natoms + 2; w++)
            for (int m = 0; reads(g, s, w) && m < g->nm; m++)
                NEED(s, (g->st[s].voff[w + 1] - 1) * g->nm + m);
    while (n) {
        const Todo t = todo[--n];
        for (int i = g->st[t.s].first_in; i >= 0; i = g->e[i].next_in) {
            const int o = origin_of(g, &g->e[i], t.slot);
            charge(g, 1);
            if (o >= 0) NEED(g->e[i].from, o);
        }
    }
#undef NEED
    for (int s = 0; s < g->d->n; s++) {
        RState *t = &g->st[s];
        t->n = S_FIRST;
        for (int i = 0; t->voff && i < t->nthread * g->nm; i++)
            if (t->num[i]) t->num[i] = t->n++;
        int *live = pcrec_scope_malloc(sc, (size_t)t->n * sizeof(int));
        t->live = live;
        for (int i = 0; t->voff && i < t->nthread * g->nm; i++)
            if (t->num[i]) t->live[t->num[i]] = i;
    }
    for (int i = 0; i < g->ne; i++) {
        Edge *e = &g->e[i];
        const RState *t = &g->st[e->to];
        charge(g, t->n);
        g->r->slots += t->n;
        int *feed = pcrec_scope_malloc(sc, (size_t)t->n * sizeof(int));
        feed[S_POS] = S_POS;
        feed[S_START] = S_START;
        feed[S_UNSET] = S_UNSET;
        for (int k = S_FIRST; k < t->n; k++) {     /* the charged ones alone */
            const int o = origin_of(g, e, t->live[k]);
            feed[k] = o == -1 ? S_POS : o == -2 ? S_UNSET : g->st[e->from].num[o];
        }
        e->feed = feed;
    }
}

/* ---- ties ---- */

/* Slot i while two accounts of a state meet. The new one says its value is `v`
 * more than that of set `a`; the one so far, that it is some z' more than that of
 * set `x`, and z = v - z'. Slots are tied by both exactly if (a, x, z) agree. */
typedef struct { int a, x, z, v; } Key;

typedef struct {
    Key *k;
    int *rep, *off;     /* the sets as they would be */
    int *tab, *stamp;   /* open-addressed, by (a, x, z): the first slot that has it */
    int  cap, now;
} Meet;

/* Reads the sets off `m->k[0..n)`: each slot joins the first it is tied to. */
static void canon(Meet *m, int n)
{
    m->now++;
    for (int i = 0; i < n; i++) {
        const Key *k = &m->k[i];
        uint32_t h = fnv1a_32_mix(fnv1a_32_mix(fnv1a_32_mix(fnv1a_32_init(), (uint32_t)k->a),
                                               (uint32_t)k->x), (uint32_t)k->z);
        h ^= h >> 15;
        for (;; h++) {
            const int at = (int)(h & (uint32_t)(m->cap - 1));
            if (m->stamp[at] != m->now) {
                m->stamp[at] = m->now;
                m->tab[at] = i;
            }
            const int j = m->tab[at];
            if (m->k[j].a != k->a || m->k[j].x != k->x || m->k[j].z != k->z) continue;
            m->rep[i] = j;
            m->off[i] = k->v - m->k[j].v;
            break;
        }
    }
}

/* Lays the account of state `s` that edge `e` gives, already in `m->k` (a, v),
 * over the one so far; true if that splits a set. */
static bool meet(Regs *g, Scope *sc, Meet *m, int s)
{
    RState *t = &g->st[s];
    const bool first = !t->rep;
    charge(g, t->n);
    g->r->looked += t->n;
    for (int i = 0; i < t->n; i++) {
        m->k[i].x = first ? 0 : t->rep[i];
        m->k[i].z = first ? 0 : m->k[i].v - t->off[i];
    }
    canon(m, t->n);
    if (first) {
        int *sets = pcrec_scope_malloc(sc, 2 * (size_t)t->n * sizeof(int));
        t->rep = sets;
        t->off = sets + t->n;
    } else if (!memcmp(t->rep, m->rep, (size_t)t->n * sizeof(int))
               && !memcmp(t->off, m->off, (size_t)t->n * sizeof(int)))
        return false;
    memcpy(t->rep, m->rep, (size_t)t->n * sizeof(int));
    memcpy(t->off, m->off, (size_t)t->n * sizeof(int));
    return true;
}

/* What edge `e` says of its target's slot `i`, in terms of the source's sets, the
 * position being the one BEFORE the byte: set `*a`, plus the returned constant.
 * A start's source has the position and the start in one set. */
static int account(const Regs *g, const Edge *e, int i, int *a)
{
    const int q = e->feed[i];
    if (e->from < 0) {
        *a = q == S_UNSET ? S_UNSET : S_POS;
        return 0;
    }
    const RState *t = &g->st[e->from];
    *a = t->rep[q];
    return t->off[q] + (q == S_POS);
}

/* `ties` of the header: fills every state's `rep` and `off`. Starts from "all
 * slots of a state are tied" and splits until no step disagrees. */
static void find_ties(Regs *g, Scope *sc)
{
    const int n = g->d->n;
    int cap = 64;
    while (cap < 2 * g->maxslot) cap *= 2;
    Key *key = pcrec_scope_malloc(sc, (size_t)g->maxslot * sizeof *key);
    int *sets = pcrec_scope_malloc(sc, 2 * (size_t)g->maxslot * sizeof(int));
    int *tab = pcrec_scope_calloc(sc, 2 * (size_t)cap, sizeof(int));
    Meet m = { .k = key, .rep = sets, .off = sets + g->maxslot, .tab = tab, .stamp = tab + cap,
               .cap = cap };

    /* by source state its edges, which are consecutive; the starts are first */
    int *out = pcrec_scope_malloc(sc, (size_t)(n + 1) * sizeof(int));
    int nstart = 0;
    while (nstart < g->ne && g->e[nstart].from < 0) nstart++;
    for (int s = 0, i = nstart; s <= n; s++) {
        while (i < g->ne && g->e[i].from < s) i++;
        out[s] = i;
    }
    int *queue = pcrec_scope_malloc(sc, (size_t)(n + 1) * sizeof(int));
    uint8_t *queued = pcrec_scope_calloc(sc, (size_t)n, 1);
    int head = 0, tail = 0;
    for (int i = 0, end = nstart;;) {
        for (; i < end; i++) {
            const Edge *e = &g->e[i];
            const int to = e->to;
            for (int k = 0; k < g->st[to].n; k++) m.k[k].v = account(g, e, k, &m.k[k].a);
            if (!meet(g, sc, &m, to) || queued[to]) continue;
            queued[to] = 1;
            queue[tail] = to;
            tail = tail == n ? 0 : tail + 1;
        }
        if (head == tail) break;
        const int s = queue[head];
        head = head == n ? 0 : head + 1;
        queued[s] = 0;
        i = out[s];
        end = out[s + 1];
    }
}

/* ---- registers ---- */

/* The root of node `x`; `*pot` is value(x) less the root's. */
static int find(Node *nd, int x, int *pot)
{
    int r = x, p = 0;
    for (; nd[r].parent != r; r = nd[r].parent) p += nd[r].pot;
    *pot = p;
    while (nd[x].parent != r && x != r) {
        const int up = nd[x].parent, mine = nd[x].pot;
        nd[x].parent = r;
        nd[x].pot = p;
        p -= mine;
        x = up;
    }
    return r;
}

static int move_cmp(const void *x, const void *y)
{
    const Move *a = x, *b = y;
    if (a->pri != b->pri) return a->pri < b->pri ? -1 : 1;
    if (a->a != b->a) return a->a < b->a ? -1 : 1;
    if (a->b != b->b) return a->b < b->b ? -1 : 1;
    return (a->off > b->off) - (a->off < b->off);
}

typedef struct { int root, degree; } Degree;

static int degree_cmp(const void *x, const void *y)
{
    const Degree *a = x, *b = y;
    if (a->degree != b->degree) return a->degree > b->degree ? -1 : 1;
    return (a->root > b->root) - (a->root < b->root);
}

/* Lets a set share the register of the set it comes from where no state holds
 * both: a step that stays on its state first, then one back, then the others. */
static void share(Regs *g, Scope *sc, const Move *mv, int nmv)
{
    Node *nd = g->nd;
    int *held = pcrec_scope_calloc(sc, (size_t)g->d->n, sizeof(int));
    for (int i = 0; i < nmv; i++) {
        int pa, pb;
        const int a = find(nd, mv[i].a, &pa), b = find(nd, mv[i].b, &pb);
        if (a == b) continue;
        bool both = false;
        int seen = 0;
        for (int x = a; x >= 0; x = nd[x].next, seen++) held[nd[x].state] = i + 1;
        for (int x = b; x >= 0 && !both; x = nd[x].next, seen++) both = held[nd[x].state] == i + 1;
        charge(g, seen);
        if (both) continue;
        nd[b].parent = a;
        nd[b].pot = pa + mv[i].off - pb;
        nd[nd[a].last].next = b;
        nd[a].last = nd[b].last;
    }
}

/* Gives every root the lowest register no other set of its states has, the most
 * crowded first, and of those free one that spares a copy. */
static void colour(Regs *g, Scope *sc, const Move *mv, int nmv)
{
    Node *nd = g->nd;
    int pot, nroot = 0;
    Degree *root = pcrec_scope_malloc(sc, (size_t)(g->nn + 1) * sizeof *root);
    int *met = pcrec_scope_malloc(sc, (size_t)(g->nn + 1) * sizeof(int));
    int *used = pcrec_scope_malloc(sc, (size_t)(g->nn + 1) * sizeof(int));
    for (int x = 0; x < g->nn; x++) met[x] = used[x] = -1;
    for (int x = 0; x < g->nn; x++) {
        nd[x].color = -1;
        if (nd[x].parent != x) continue;
        int deg = 0;
        for (int y = x; y >= 0; y = nd[y].next) {
            const RState *t = &g->st[nd[y].state];
            charge(g, t->nnode);
            for (int i = 0; i < t->nnode; i++) {
                const int z = find(nd, t->node[i], &pot);
                if (z != x && met[z] != x) met[z] = x, deg++;
            }
        }
        root[nroot++] = (Degree){ x, deg };
    }
    qsort(root, (size_t)nroot, sizeof *root, degree_cmp);

    /* by root, the roots a copy joins it to */
    int *first = pcrec_scope_malloc(sc, (size_t)(g->nn + 1) * sizeof(int));
    int *next = pcrec_scope_malloc(sc, (size_t)(2 * nmv + 1) * sizeof(int));
    for (int x = 0; x < g->nn; x++) first[x] = -1;
    for (int i = 2 * nmv - 1; i >= 0; i--) {
        const int x = find(nd, i & 1 ? mv[i / 2].b : mv[i / 2].a, &pot);
        next[i] = first[x];
        first[x] = i;
    }
    for (int i = 0; i < nroot; i++) {
        const int x = root[i].root;
        for (int y = x; y >= 0; y = nd[y].next) {
            const RState *t = &g->st[nd[y].state];
            for (int k = 0; k < t->nnode; k++) {
                const int c = nd[find(nd, t->node[k], &pot)].color;
                if (c >= 0) used[c] = x;
            }
        }
        int c = -1;
        for (int k = first[x]; k >= 0 && c < 0; k = next[k]) {
            const int want = nd[find(nd, k & 1 ? mv[k / 2].a : mv[k / 2].b, &pot)].color;
            if (want >= 0 && used[want] != x) c = want;
        }
        if (c < 0) for (c = 0; used[c] == x;) c++;
        nd[x].color = c;
        if (c >= g->r->nreg) g->r->nreg = c + 1;
    }
}

/* `registers` of the header: a node for each tied set that needs one, merged
 * where a step only passes the value on, then coloured (`nreg`). */
static void find_registers(Regs *g, Scope *sc)
{
    int cap = 0, nmv = 0, mcap = 0;
    Move *mv = NULL;
    for (int s = 0; s < g->d->n; s++) {
        RState *t = &g->st[s];
        if (!t->rep) continue;
        int *node = pcrec_scope_malloc(sc, 2 * (size_t)t->n * sizeof(int));
        t->node = node;
        t->nodeof = node + t->n;
        for (int i = S_FIRST; i < t->n; i++) {
            if (t->rep[i] != i) continue;
            if (g->nn == cap) g->nd = grow(sc, g->nd, &cap, sizeof *g->nd);
            g->nd[g->nn] = (Node){ .state = s, .slot = i, .parent = g->nn, .next = -1, .last = g->nn };
            t->nodeof[i] = g->nn;
            t->node[t->nnode++] = g->nn++;
        }
    }
    int *at = pcrec_scope_malloc(sc, (size_t)g->maxslot * sizeof(int));
    for (int i = 0; i < g->ne; i++) {
        const Edge *e = &g->e[i];
        if (e->from < 0) continue;
        const RState *s = &g->st[e->from], *t = &g->st[e->to];
        for (int k = 0; k < s->nnode; k++) at[g->nd[s->node[k]].slot] = s->node[k];
        for (int k = 0; k < t->nnode; k++) {
            int a;
            const int off = account(g, e, g->nd[t->node[k]].slot, &a);
            if (a < S_FIRST) continue;
            if (nmv == mcap) mv = grow(sc, mv, &mcap, sizeof *mv);
            mv[nmv++] = (Move){ at[a], t->node[k], off,
                                e->from == e->to ? 0 : e->to <= e->from ? 1 : 2 };
        }
    }
    if (nmv) qsort(mv, (size_t)nmv, sizeof *mv, move_cmp);
    share(g, sc, mv, nmv);
    colour(g, sc, mv, nmv);
}

/* ---- lists ---- */

/* The register and constant that hold set `rep` of state `s`. */
static int reg_of(const Regs *g, int s, int rep, int *k)
{
    return g->nd[find(g->nd, g->st[s].nodeof[rep], k)].color;
}

/* Puts the copies among `op[0..n)` into an order that runs one at a time as if all
 * at once, to `out`, the other operations after them; the cells written. A copy
 * waits until nobody still has to read its target. Where all wait, they are
 * cycles, and one target's old value moves to the spare register. */
static int order_ops(Regs *g, Scope *sc, const int *op, int n, int *out)
{
    enum { D, K, S, V, C = PCREC_MO_CELLS };
    const int spare = g->r->nreg;
    int nout = 0, left = 0;
    int *readers = pcrec_scope_calloc(sc, (size_t)spare + 1, sizeof(int));
    int *writer = pcrec_scope_malloc(sc, ((size_t)spare + 1) * sizeof(int));
    int *src = pcrec_scope_malloc(sc, (size_t)(n + 1) * sizeof(int));
    int *ready = pcrec_scope_malloc(sc, (size_t)(n + 1) * sizeof(int));
    int nready = 0;
    for (int i = 0; i <= spare; i++) writer[i] = -1;
    for (int i = 0; i < n; i++) {
        src[i] = -1;                       /* no copy, or done */
        if (op[C * i + K] != PCREC_MO_REG) continue;
        left++;
        src[i] = op[C * i + S];
        writer[op[C * i + D]] = i;
        if (src[i] != op[C * i + D]) readers[src[i]]++;
    }
    for (int i = 0; i < n; i++)
        if (src[i] >= 0 && !readers[op[C * i + D]]) ready[nready++] = i;
    for (int cycle = 0; left;) {
        if (!nready) {
            while (src[cycle] < 0) cycle++;
            const int d = op[C * cycle + D];
            const int save[C] = { spare, PCREC_MO_REG, d, 0 };
            memcpy(out + nout, save, sizeof save);
            nout += C;
            for (int i = 0; i < n; i++)
                if (src[i] == d) src[i] = spare;
            readers[d] = 0;
            ready[nready++] = cycle;
        }
        const int i = ready[--nready], from = src[i];
        const int one[C] = { op[C * i + D], PCREC_MO_REG, from, op[C * i + V] };
        memcpy(out + nout, one, sizeof one);
        nout += C;
        left--;
        src[i] = -1;
        if (from != spare && from != one[D] && --readers[from] == 0
            && writer[from] >= 0 && src[writer[from]] >= 0)
            ready[nready++] = writer[from];
    }
    for (int i = 0; i < n; i++)
        if (op[C * i + K] != PCREC_MO_REG) {
            memcpy(out + nout, op + C * i, C * sizeof(int));
            nout += C;
        }
    pcrec_scope_free(sc, ready);
    pcrec_scope_free(sc, src);
    pcrec_scope_free(sc, writer);
    pcrec_scope_free(sc, readers);
    return nout;
}

/* Operations by their target. */
static int op_cmp(const void *x, const void *y)
{
    const int *a = x, *b = y;
    return (*a > *b) - (*a < *b);
}

/* The list each edge runs. */
static void find_lists(Regs *g, Scope *sc)
{
    int *op = pcrec_scope_malloc(sc, (size_t)g->maxslot * PCREC_MO_CELLS * sizeof(int));
    int *out = pcrec_scope_malloc(sc, (size_t)g->maxslot * 2 * PCREC_MO_CELLS * sizeof(int));
    for (int i = 0; i < g->ne; i++) {
        Edge *e = &g->e[i];
        const RState *t = &g->st[e->to];
        int n = 0;
        charge(g, t->nnode + 1);
        for (int k = 0; k < t->nnode; k++) {
            int a, p, q;                    /* the register holds the set's value - p */
            const int slot = g->nd[t->node[k]].slot;
            const int dst = g->nd[find(g->nd, t->node[k], &p)].color;
            const int v = account(g, e, slot, &a);
            int o[PCREC_MO_CELLS] = { dst, PCREC_MO_CONST, 0, -1 + v - p };
            if (a == S_POS) {
                o[1] = PCREC_MO_POS;
                o[3] = v - (e->from >= 0) - p;
            } else if (a == S_START) {
                o[1] = PCREC_MO_START;
                o[3] = v - p;
            } else if (a != S_UNSET) {
                o[1] = PCREC_MO_REG;
                o[2] = reg_of(g, e->from, a, &q);
                o[3] = q + v - p;
                if (o[2] == dst && !o[3]) continue;
            }
            memcpy(op + PCREC_MO_CELLS * n++, o, sizeof o);
        }
        qsort(op, (size_t)n, PCREC_MO_CELLS * sizeof(int), op_cmp);
        e->list = pcrec_tuple_id(g->lists, out, order_ops(g, sc, op, n, out));
    }
}

/* ---- readings, and the machine that is left ---- */

/* The marks of slot row `th` of state `s`, as a reading (`PCREC_MV_*`), or -1 where
 * the view does not accept. */
static int reading(Regs *g, int s, int w, int *val)
{
    if (!reads(g, s, w)) return -1;
    const RState *t = &g->st[s];
    const int th = t->voff[w + 1] - 1;
    charge(g, g->nm);
    for (int m = 0; m < g->nm; m++) {
        const int i = t->num[th * g->nm + m], a = t->rep[i], v = t->off[i];
        int *c = val + PCREC_MV_CELLS * m, p;
        c[0] = PCREC_MV_UNSET;
        c[1] = c[2] = 0;
        if (a == S_POS) c[0] = PCREC_MV_END, c[2] = -v;
        else if (a == S_START) c[0] = PCREC_MV_START, c[2] = v;
        else if (a != S_UNSET) c[0] = PCREC_MV_REG, c[1] = reg_of(g, s, a, &p), c[2] = p + v;
    }
    for (int m = 0; m < g->nm; m += 2) {
        int *c = val + PCREC_MV_CELLS * m;
        if (c[0] == PCREC_MV_UNSET || c[PCREC_MV_CELLS] == PCREC_MV_UNSET)
            memset(c, 0, 2 * PCREC_MV_CELLS * sizeof(int));
    }
    return pcrec_tuple_id(g->reads, val, PCREC_MV_CELLS * g->nm);
}

/* Rewrites the machine to the states a walk enters, with lists and readings for
 * origins and threads: what the minimizer merges. */
static void rebuild(Regs *g, Scope *sc)
{
    Dfa *d = g->d;
    PcrecOrigins *o = g->o;
    int *val = pcrec_scope_malloc(sc, (size_t)(PCREC_MV_CELLS * g->nm) * sizeof(int));
    int n = 0;
    for (int s = 0; s < d->n; s++)
        if (g->st[s].voff) g->st[s].id = n++;
    for (int s = 0; s < d->n; s++) {
        if (g->st[s].id < 0) continue;
        DState *b = &d->st[s];
        b->op = pcrec_arena_alloc(&g->cx->arena, (size_t)g->ncell * sizeof(int));
        for (int c = 0; c < g->ncell; c++) {
            const int e = g->cellof[(size_t)s * (size_t)g->ncell + (size_t)c];
            if (e < 0) continue;
            b->op[c] = g->e[e].list;
            b->tr[c] = g->st[b->tr[c]].id;
        }
        b->read = pcrec_arena_alloc(&g->cx->arena, (size_t)(d->ncls + 2) * sizeof(int));
        for (int c = 0; c < d->ncls; c++) b->read[c] = reading(g, s, d->catom[c], val);
        b->read[d->ncls] = o->has_nl ? reading(g, s, d->natoms, val) : -1;
        b->read[d->ncls + 1] = reading(g, s, d->natoms + 1, val);
    }
    for (int s = 0; s < d->n; s++) {
        if (g->st[s].id < 0) continue;
        DState b = d->st[s];
        b.up = pcrec_arena_alloc(&g->cx->arena, (size_t)d->natoms * sizeof(DView));
        b.org = NULL;
        b.eolvar = b.endvar = -1;
        d->st[g->st[s].id] = b;
    }
    for (int f = 0; f < 2; f++)
        for (int k = 0; k <= d->natoms; k++) {
            g->r->startop[f][k] = 0;
            if (g->start[f][k] < 0) continue;
            g->r->startop[f][k] = g->e[g->start[f][k]].list;
            o->start[f][k] = g->st[o->start[f][k]].id;
        }
    d->s0 = o->start[0][0];
    for (int u = 0; u < d->natoms; u++) d->s1u[u] = d->s1g[u] = o->start[0][1 + u];
    d->n = n;
    o->entered = NULL;
    o->rec = o->off = o->chain = NULL;
    o->nrec = o->nchain = 0;
}

/* ---- ends ---- */

/* The list state `s` may run once, when its loop ends, instead of at every byte: of
 * the lists of its steps to itself that read no register they write, the one that
 * most bytes share. The newline joins only if a last newline would too. `sum`
 * (by list, all zero between calls) counts each list's bytes. */
static int loop_of(const Dfa *d, const PcrecMarkRegs *r, int s, int *sum, uint8_t *in)
{
    const DState *b = &d->st[s];
    const PcrecOrigins *o = d->org;
    int size[256] = { 0 }, best = -1, most = 0;
    for (int i = 0; i < 256; i++) size[d->clsmap[i]]++;
#define STAYS(C, L) (b->tr[C] == s && pcrec_dfa_step_op(b, C) == (L) \
        && !(o->has_nl && (C) == o->nlcls                             \
             && (b->tr[d->ncls] != s || pcrec_dfa_step_op(b, d->ncls) != (L))))
    for (int c = 0; c < d->ncls; c++) {
        const int l = pcrec_dfa_step_op(b, c);
        if (STAYS(c, l)) sum[l] += size[c];
    }
    for (int c = 0; c < d->ncls; c++) {
        const int l = pcrec_dfa_step_op(b, c);
        if (!r->shift[l] && sum[l] > most) most = sum[l], best = l;
    }
    for (int c = 0; c < d->ncls; c++) sum[pcrec_dfa_step_op(b, c)] = 0;
    for (int c = 0; best >= 0 && c < d->ncls; c++) {
        in[c] = STAYS(c, best);
        if (o->has_nl && c == o->nlcls) in[d->ncls] = in[c];
    }
#undef STAYS
    return best;
}

/* By state, the reading a walk can stop with: no step it can still take writes, and
 * every end it can still reach reads the same (D247: a mark at a fixed distance
 * from E is the same, E being known). -1: none. */
static void find_settled(Regs *g, int *settled)
{
    const int NONE = -1, MANY = -2;     /* no end found yet; no stop here */
    const Dfa *d = g->d;
    const int ncell = pcrec_dfa_ncell(d);
    for (int s = 0; s < d->n; s++) {
        settled[s] = NONE;
        for (int c = 0; c < d->ncls + 2; c++) {
            const int v = d->st[s].read[c];
            if (v >= 0) settled[s] = settled[s] == NONE || settled[s] == v ? v : MANY;
        }
        for (int c = 0; c < ncell; c++)
            if (d->st[s].tr[c] >= 0 && pcrec_dfa_step_op(&d->st[s], c)) settled[s] = MANY;
    }
    for (bool more = true; more;) {      /* a state changes twice at most */
        more = false;
        charge(g, (long long)d->n * ncell);
        for (int s = d->n - 1; s >= 0; s--)
            for (int c = 0; c < ncell && settled[s] != MANY; c++) {
                const int t = d->st[s].tr[c] < 0 ? NONE : settled[d->st[s].tr[c]];
                if (t == NONE || t == settled[s]) continue;
                settled[s] = settled[s] == NONE ? t : MANY;
                more = true;
            }
    }
    for (int s = 0; s < d->n; s++)
        if (settled[s] < 0) settled[s] = -1;
}

void pcrec_mark_regs(Ctx *cx, const Nfa *nfa, Dfa *d, int nmark, PcrecMarkRegs *r)
{
    memset(r, 0, sizeof *r);
    Regs g = { .cx = cx, .nfa = nfa, .d = d, .o = d->org, .nm = nmark,
               .ncell = pcrec_dfa_ncell(d), .r = r };
    g.lists = pcrec_tuples_open(cx, d);
    g.reads = pcrec_tuples_open(cx, d);
    (void)pcrec_tuple_id(g.lists, NULL, 0);
    Scope sc = pcrec_scope_open(&cx->arena);
    charge(&g, (long long)g.o->nchain * nmark);
    uint8_t *crossed = pcrec_scope_calloc(&sc, (size_t)g.o->nchain, (size_t)nmark);
    for (int k = 1; k < g.o->nchain; k++) {      /* a chain comes after its parent */
        uint8_t *x = crossed + (size_t)k * (size_t)nmark;
        memcpy(x, crossed + (size_t)g.o->chain[2 * k] * (size_t)nmark, (size_t)nmark);
        x[g.o->chain[2 * k + 1]] = 1;
    }
    RState *st = pcrec_scope_calloc(&sc, (size_t)d->n, sizeof *st);
    g.crossed = crossed;
    g.st = st;
    lay_states(&g, &sc);
    find_edges(&g, &sc);
    find_live(&g, &sc);
    find_ties(&g, &sc);
    find_registers(&g, &sc);
    find_lists(&g, &sc);
    rebuild(&g, &sc);
    pcrec_scope_close(&sc);

    r->op = pcrec_tuples(g.lists, &r->opoff, &r->nlist);
    r->val = pcrec_tuples(g.reads, &r->valoff, &r->nreading);
    uint8_t *shift = pcrec_arena_alloc(&cx->arena, (size_t)r->nlist);
    for (int l = 0; l < r->nlist; l++)
        for (int i = r->opoff[l]; i < r->opoff[l + 1]; i += PCREC_MO_CELLS)
            for (int j = r->opoff[l]; r->op[i + 1] == PCREC_MO_REG && j < r->opoff[l + 1];
                 j += PCREC_MO_CELLS)
                shift[l] |= r->op[j] == r->op[i + 2];
    r->shift = shift;
    pcrec_minimize_dfa(cx, d);

    int *settled = pcrec_arena_alloc(&cx->arena, (size_t)d->n * sizeof(int));
    int *loop = pcrec_arena_alloc(&cx->arena, (size_t)d->n * sizeof(int));
    uint8_t *in = pcrec_arena_alloc(&cx->arena, (size_t)d->n * (size_t)g.ncell);
    find_settled(&g, settled);
    int *sum = pcrec_arena_alloc(&cx->arena, (size_t)r->nlist * sizeof(int));
    for (int s = 0; s < d->n; s++)
        loop[s] = loop_of(d, r, s, sum, in + (size_t)s * (size_t)g.ncell);
    r->settled = settled;
    r->loop = loop;
    r->incell = in;
}
