/* [RUN-POS-SET] THE ALTERNATION OWNER: one rewrite procedure for an
 * alternation's branch list (docs/design/alt_normal_form.md §3.2, §3.3; D-next
 * in §12). A pure function from a branch list in PREFERENCE ORDER and the
 * caller's RULE SET to a rewritten list; it reads no option and no prior (a
 * denied rule is removed from the rule set by the caller, §11), allocates only
 * new nodes, and knows no encoding: a position is a class node, whose interval
 * list is a set over whatever alphabet the caller's level has (code points
 * above the lowering, bytes inside it).
 *
 * TWO CALLERS, TWO RULE SETS (§3.3 "Rule sets per caller"). The lowering
 * (`lower_class_utf8`, byte level) hands its UTF-8 boxes with {M}; altcls
 * (code-point level, before the call graph) hands every alternation spine it
 * walks with {M, P, S}. THE PROCEDURE over one list is ROUNDS of M to its
 * fixpoint, then P, then S; P's rests and S's heads are themselves lists the
 * procedure runs on (`anf_list`, recursion on split depth only, bounded by
 * `PCREC_MAX_ALTCLS_FACTOR_DEPTH`); a round that P or S changed is followed
 * by another, and every rule strictly lowers the list's position count, so
 * the rounds end.
 *
 * WHAT M DOES. Two MERGEABLE branches (fixed-position set sequences: a class,
 * or a left-nested `A_CAT` spine of classes) of one width `w` that are equal
 * at every position but `p` become one branch with the union at `p`. The later
 * branch `j` MOVES UP into the earlier slot `i`, past every branch `m` between
 * them, and the one adjacency test (`anf_passes`, §3.2's table) decides
 * whether that move can change an answer. ORDER, declared (§3.3 "Order"): for
 * each width ascending, positions LAST FIRST, sweeps repeated until a full
 * sweep folds nothing. The result is a reproducible reduction, not a canonical
 * form; Gate U1b pins its box counts on the widest classes.
 *
 * DUPLICATES. A mergeable branch identical at every position to an EARLIER
 * mergeable branch is dead whatever lies between, so it is dropped with no
 * reach test (§3.3 step 1, r7 SIM-1). WHY: the later copy is tried only when
 * the earlier one has failed at this start. A set sequence consumes the same
 * characters every time and writes nothing, and backtracking puts back what
 * the branches between wrote (a capture, `\K`, what a call left), so the
 * later copy hands the same continuation the same state and fails too; a
 * branch between that ends the attempt never lets it run. That holds of two
 * copies in the list as it stands, so also of a copy that a fold made: folds
 * keep the list's answers. Copies are looked for once before the sweeps, and
 * in them wherever two branches meet (`anf_merge_pass`).
 *
 * P, PREFIX FACTORING. A maximal run of at least two CONSECUTIVE branches
 * whose first spine element is an equal class becomes `K(?:rests)`, `K` the
 * longest run of equal leading CLASS elements (fixed-width, capture-free,
 * single-way: §3.2's condition by construction; never read through a
 * zero-width node, r7 SND-3), a branch equal to `K` an EMPTY in its slot.
 *
 * S, SUFFIX FACTORING. A maximal run of at least two ADJACENT branches whose
 * last spine elements are IDENTICAL nodes (`anf_node_same`: a kind it does
 * not compare is never identical, the sound direction) becomes `(?:heads)C`,
 * `C` the longest common identical suffix (right distributivity keeps the
 * tried order exactly, §3.2).
 *
 * THE ADJACENCY HEAD of a branch that is not mergeable (any `m` the test
 * meets) is the description module's head column (src/facts/desc.h
 * `PdHead`), built here by one walk per branch (`anf_head`) and read by rows
 * 1 and 2; its arms are §3.5 FIX-2's table.
 *
 * COST. Grouping is by a hash of the all-but-`p` key, taken in one step from
 * the branch's hash sum, and a pass reads the branches of its own width only,
 * so a sweep costs the list's text, one count of the whole list for each width
 * in which two branches meet on one key (`anf_others`), and the adjacency
 * checks of each attempted fold. A span whose every live branch is mergeable
 * of width `w` passes row 2 whole, read in O(1) from a prefix count; only a
 * span holding another width or a non-mergeable branch walks its branches. The lowering's
 * boxes come in ascending code point, so their widths are contiguous and
 * every span takes the O(1) path. A mixed-width user list walks (§3.3 SIM-3),
 * and folds that enable folds ask for sweep after sweep, so the WORK of one
 * call (one alternation, in one attempt of the compile) is bounded by
 * `PCREC_MAX_ALTNF_WORK`. CHARGED IN UNITS (`anf_tick`): adjacency tests and
 * their interval comparisons, the class and node comparisons of P and S, and
 * the length of the list once per round of each. CHARGED AS READS, many to a
 * unit (`anf_tick_reads`): the branches a pass reads, the pass itself, the
 * count of the whole list per width, the heads a bucket chain walks past, and
 * the positions compared of two branches whose keys are equal by accident, and
 * the intervals compared of two classes whose hashes are, and the list of a
 * class this pass has widened, when a later branch is compared with it
 * (`anf_same_at`).
 * Past it the call starts no new fold or run and leaves the rest of its lists
 * as they are (a decline, never a refusal). So a charge added here can move
 * emitted bytes: a list that ends at the limit keeps less. NOT CHARGED: what is linear in a
 * list's text and done once per round of it (describing it, its tables by
 * branch and by width); the comparison that confirms a fold, or a pair the
 * reach test then refuses; the branches a span walk skips, or passes on row 2
 * without a comparison (linear per fold); and the unions of a fold or of a
 * head over an alternation (GROWING CLASSES; `anf_alt_head`).
 *
 * EQUAL CLASSES. An interval is read twice when its class enters the call or is
 * left by a pass that widened it, to hash it and to confirm the class's record
 * (`AnfCls`), and never to compare two branches: that is one pointer a position
 * (K203), but for a class the pass in hand has widened (`anf_same_at`). Finding
 * the record walks a tree on the hash's bits, at most 32 records and then those
 * whose whole hash is the same, which are charged. P still pays the interval
 * count of the classes it compares, more than a pointer test costs: that charge
 * decides which lists are finished, and it did not move with the test.
 *
 * GROWING CLASSES. A position that folds widen keeps ONE set from its first fold
 * in a merge to the merge's end (`AnfGrow`): a fold adds the later branch's
 * intervals to it, a pass hashes it once as it ends, and its node gets the list
 * once, when the merge ends. A new class for each fold kept a copy of the list
 * for each, and read it all again (K211). So `n` folds at one position in one
 * pass cost what the `n` branches hold; a merge's sweeps add one read of a
 * widened class for each pass that widened it, beside the pass's own reads. The
 * list is copied when its growth starts, and again only where another position
 * came to the same set.
 *
 * THE CONFIRMING COMPARISON steps over `w` positions and is not charged; the
 * reach test after it costs one unit or more, whatever `w` is. What bounds it,
 * for `m` branches of width `w`:
 *   - A branch that stays makes at most ONE a pass: the first refusal ends its
 *     walk. The head it met differs from it at `p`, because an equal one drops
 *     it. So in a sweep that folds nothing, the branches compared at `p` are
 *     neighbours with different classes in a group that agrees everywhere else;
 *     their share of the list is at most the entropy of position `p` given the
 *     others, and over all `p` those add up to at most `log2 m`. That is
 *     `m log2 m` comparisons for the `m w` reads the sweep is charged: `log2 m`
 *     positions a read, on average. WITHOUT the drop, two equal branches that
 *     a refusal keeps apart meet at all `w` positions of every sweep.
 *   - A branch that folds makes one for each head it passes, each paid by a
 *     reach test, in one pass of the call: then it is dead.
 *   - A fold in the middle of a sweep ends one branch and changes another; those
 *     two can meet other branches at each position besides, at most
 *     `3 min(m, w)` comparisons a fold, and a call makes fewer than `m` folds.
 *
 * SHAPE. A branch is an `AnfSeq`, a sequence of its elements, from the first
 * line of the procedure to the last; the rests P makes and the heads S makes
 * are windows on it, and a tree is built only for a branch the finished list
 * keeps: a spine per level copies the text once per level (K197). */
#include "../core/internal.h"
#include "facts/desc.h"

#include <limits.h>
#include <string.h>

/* A hash: of one class, or (a sum of them) of a branch or of all of it but one
 * position. 64 bits, both: with 32, unequal branches that agree are found by
 * enumeration, and so are two code points with one class hash. 64-bit pairs
 * can still be searched for, so a false match is charged (`anf_key_confirm`). */
typedef uint64_t AnfKey;

/* A DISTINCT CLASS of one call: every element that holds this set points at
 * this one record, so two elements are equal exactly when their pointers are
 * and no comparison of branches reads an interval (K203). It holds the interval
 * list and not a node: nodes of one set differ in what else they carry (their
 * branch count), so a branch keeps its own node and the record never reaches
 * the tree. The record relies on its list never being written while a position
 * has it: a published list never is (cpset.c `pcrec_cpset_publish`), and a
 * growing one is taken back from its record first (`anf_grow`). */
typedef struct AnfCls AnfCls;
typedef struct AnfGrow AnfGrow;
struct AnfCls {
    AnfKey              h;      /* the hash of the list (anf_cls_hash) */
    const PcrecCpRange *iv;
    int                 n;      /* -1: retired, equal to no class (anf_grow) */
    AnfGrow            *grow;   /* the growth that came to this set last, or NULL */
    AnfCls             *kid[4]; /* the records below it, by its level's two bits
                                 * of the spread hash (`anf_cls_of`) */
};

/* A branch as the sequence of its spine elements. The arrays are SHARED: what
 * is left of a branch after its prefix is a window on the same arrays, so a
 * split costs no copy and the tree is built once, at the end (K197). A fold
 * writes its position IN PLACE: the windows one split takes of a branch are
 * disjoint (P reads `[0, k)` of it after the rests `[k, n)` were rewritten, S
 * reads `[n - s, n)` after the heads `[0, n - s)`), a joined sequence is a
 * copy, and the nodes themselves are never written. `el[0]` is never an
 * `A_CAT`: a cut that would leave one in front opens it (`anf_seq_part`), as
 * re-reading the built spine would. */
typedef struct {
    Ast     **el;       /* the elements, left to right; an empty branch holds
                         * one `A_EMPTY` */
    AnfCls  **cl;       /* each class element's record (anf_cls_of); other
                         * elements have none */
    int       n;
    Ast      *node;     /* the tree this sequence is, or NULL: not built */
} AnfSeq;

/* One branch of the list under rewrite. */
typedef struct {
    AnfSeq     *seq;    /* the branch; a fold rewrites it in place */
    const Ast **pos;    /* MERGEABLE: its `w` class nodes, left to right (`seq->el`) */
    AnfCls    **cl;     /* MERGEABLE: one record per position (`seq->cl`) */
    AnfKey      sum;    /* MERGEABLE: `anf_mix` over every position */
    int         w;      /* MERGEABLE: its width in positions */
    bool        merge;  /* a fixed-position set sequence */
    bool        dead;   /* folded into a head, or dropped as a duplicate */
    bool        hd_set; /* NOT MERGEABLE: `hd` is computed (on first need) */
    PdHead      hd;     /* NOT MERGEABLE: its adjacency head (§3.5) */
} AnfBr;

/* A GROWING CLASS: a position of a branch that folds are widening, from its
 * first fold in a merge to the merge's end (header, GROWING CLASSES). `node`
 * is the branch's class node there; it is this growth's own, and gets its list
 * when the merge ends. */
struct AnfGrow {
    PcrecCpSet  set;
    Ast        *node;
    AnfBr      *b;
    AnfCls      rec;    /* OPEN: the branch's record while the list changes. It
                         * is not in the tree and has no hash */
    bool        open;
    AnfGrow    *next;       /* the merge's growths */
    AnfGrow    *next_open;  /* those the pass in hand opened */
};

/* What one call did, for the growth witnesses of tests/resource
 * (`pcrec_walk_trace`); no decision reads it. */
typedef struct {
    long long ivs, ivsteps;     /* intervals hashed; those read by the hash or
                                 * by a comparison of two lists */
    long long finds, walked;    /* class lookups; the records they walked past */
    long long clashes;          /* records with the hash looked for, another list */
    long long pairs, positions; /* branches compared; the positions stepped over */
    long long folds, copied;    /* classes widened; intervals copied to do it */
    long long heads, headivs;   /* heads united; the intervals of the unions */
} AnfTrace;

/* One call's state: the rules, the work spent against the bound, the split
 * depth of the list in hand, and the caller's counters. */
typedef struct {
    Ctx            *cx;
    Arena          *tmp;     /* what dies with the call: the class records and
                              * every sequence's array of them */
    PcrecAnfRules   rules;
    PdCfg           pd;
    long long       work;
    long long       reads;   /* reads charged and not yet a whole unit of `work` */
    int             depth;
    int            *widths;  /* `anf_merge`'s two tables by width, kept for the
                              * next merge: a pair per list and round is as
                              * large as the widest branch every time (K197) */
    int             widthcap;   /* the entries each of the two has */
    AnfCls         *cls;     /* the distinct classes: a tree (`anf_cls_of`) */
    AnfGrow        *grown;   /* the growths of the merge in hand */
    AnfGrow        *opened;  /* those of them the pass in hand opened */
    AnfTrace        tr;
    PcrecAnfStats  *st;
} AnfRun;

/* Has the call spent its bound? From then on no new fold or run starts. */
static bool anf_spent(const AnfRun *r)
{
    return r->work > (long long)PCREC_MAX_ALTNF_WORK;
}

/* Charges `n` units of work; false once the call is over its bound. */
static bool anf_tick(AnfRun *r, long long n)
{
    r->work += n;
    return !anf_spent(r);
}

/* THE PRICE OF A READ. A merge pass takes one step per branch it reads, and
 * `ANF_READS_PER_UNIT` of them make one unit. A step costs about what a unit
 * does, so this is no ratio of costs: at par the whole bound is a few
 * milliseconds of reads. The price is set by what a give-up costs, which is the
 * rest of the compile on an unmerged list, and most often a refusal: it is
 * high enough that a list the merge finishes in a few seconds is finished. The
 * bound is per CALL. A compile makes one call per alternation and attempt, and
 * their times add up (K198 has the measurements, and the cure to build before
 * this number moves again). A pass costs `ANF_PASS_READS` more than the reads
 * it makes (clearing its buckets). A plain count over the list hashes nothing
 * and is charged one read for `ANF_COUNTS_PER_READ` branches. */
#define ANF_READS_PER_UNIT 512
#define ANF_PASS_READS     3
#define ANF_COUNTS_PER_READ 8

/* Charges `n` reads; the remainder under a whole unit is carried. */
static bool anf_tick_reads(AnfRun *r, long long n)
{
    r->reads += n;
    long long units = r->reads / ANF_READS_PER_UNIT;
    r->reads -= units * ANF_READS_PER_UNIT;
    return anf_tick(r, units);
}

/* Key `k` with every bit of it carried to the top; two keys stay two. */
static AnfKey anf_spread(AnfKey k)
{
    return (k ^ (k >> 32)) * 0x9e3779b97f4a7c15u;
}

/* The bucket of key `k` of `mask` + 1. A branch key is a SUM, and terms that
 * agree in their low bits are easy to find, so the bucket is not the low bits
 * of the key. */
static unsigned anf_slot(AnfKey k, unsigned mask)
{
    return (unsigned)(anf_spread(k) >> 32) & mask;
}

/* A hash of a class's `n` intervals `iv`, the key unit of the grouping. */
static AnfKey anf_cls_hash(const PcrecCpRange *iv, int n)
{
    AnfKey h = 0xcbf29ce484222325u;
    for (int i = 0; i < n; i++) {
        h = (h ^ iv[i].lo) * 0x100000001b3u;
        h = (h ^ iv[i].hi) * 0x100000001b3u;
    }
    return h ^ (AnfKey)n;
}

/* The first of the `n` intervals at which lists `x` and `y` differ, or `n`. */
static int anf_iv_diff(const PcrecCpRange *x, const PcrecCpRange *y, int n)
{
    int i = 0;
    while (i < n && x[i].lo == y[i].lo && x[i].hi == y[i].hi) i++;
    return i;
}

/* Do classes `a` and `b` hold the same set? Published lists are normalized
 * (sorted, disjoint, non-adjacent), so equal sets are equal lists. It READS the
 * lists, and counts that in `r` (NULL: the head column's callbacks, which have
 * no call): two elements of branches compare their records instead. */
static bool anf_cls_eq(AnfRun *r, const Ast *a, const Ast *b)
{
    if (a == b) return true;
    if (a->u.cls.n != b->u.cls.n) return false;
    int d = anf_iv_diff(a->u.cls.iv, b->u.cls.iv, a->u.cls.n);
    if (r) r->tr.ivsteps += d;
    return d == a->u.cls.n;
}

/* The record of the set `iv[0..n)`, made on its first use in this call. The records
 * are a tree: each level takes the next two bits of the spread hash, so two
 * hashes part within 32 levels, and only records of ONE hash stand further
 * down, in a chain. COST: two reads of each interval, one to hash it and
 * one to confirm the record found, and at most 32 records walked past. A table
 * of buckets has no such bound: classes that share a bucket are enumerated in a
 * second, and to charge that walk took the bound from the merge (review r297
 * F1). A record with the hash looked for and another list is a false match; it
 * takes a search to build, and like a branch's (`anf_key_confirm`) it is charged
 * what its comparison read. Past the work bound nothing is looked up: the class
 * then equals no other, and no new fold or run would start. */
static AnfCls *anf_cls_of(AnfRun *r, const PcrecCpRange *iv, int n)
{
    AnfKey h = anf_cls_hash(iv, n), bits = anf_spread(h);
    r->tr.ivs += n;
    r->tr.ivsteps += n;
    r->tr.finds++;
    AnfCls **slot = &r->cls;
    for (; *slot && !anf_spent(r); slot = &(*slot)->kid[bits >> 62], bits <<= 2) {
        AnfCls *e = *slot;
        r->tr.walked++;
        if (e->h != h) continue;
        int d = e->n == n ? anf_iv_diff(e->iv, iv, n) : 0;
        r->tr.ivsteps += d;
        if (e->n == n && d == n) return e;
        r->tr.clashes++;
        anf_tick_reads(r, 1 + d);
    }
    AnfCls *e = pcrec_arena_alloc(r->tmp, sizeof *e);
    *e = (AnfCls){ .h = h, .iv = iv, .n = n };
    if (!*slot) *slot = e;   /* else the bound stopped the walk half way */
    return e;
}

/* Do the lists `x[0..xn)` and `y[0..yn)` share no member? A merge walk. */
static bool anf_iv_disjoint(const PcrecCpRange *xs, int xn, const PcrecCpRange *ys, int yn)
{
    int i = 0, k = 0;
    while (i < xn && k < yn) {
        const PcrecCpRange *x = &xs[i], *y = &ys[k];
        if (x->hi < y->lo) i++;
        else if (y->hi < x->lo) k++;
        else return false;
    }
    return true;
}

/* A new class node holding the union of `a` and `b`. */
static Ast *anf_cls_union(Ctx *cx, const Ast *a, const Ast *b)
{
    Ast *u = pcrec_ast_node(cx, A_CLASS);
    PcrecCpSet s;
    pcrec_cpset_init(&s, &cx->arena);
    pcrec_cpset_add_set(&s, a->u.cls.iv, a->u.cls.n);
    pcrec_cpset_add_set(&s, b->u.cls.iv, b->u.cls.n);
    pcrec_cpset_publish(&s, u);
    return u;
}

/* The code-point alphabet of the head column: a position is a class node. */
static const void *anf_pd_join(Ctx *cx, const void *a, const void *b)
{
    return anf_cls_eq(NULL, a, b) ? a : anf_cls_union(cx, a, b);
}

static bool anf_pd_same(const void *a, const void *b)
{
    return anf_cls_eq(NULL, a, b);
}

static const PdAlpha anf_pd_cls = { anf_pd_join, anf_pd_same };

/* The code-point position of leaf `a` for the head: a class is its own
 * node; a `A_WCLASS` (a byte-level piece of a lowered class) is no
 * code-point position, so the head walls there. */
static const void *anf_head_pos(void *env, const Ast *a)
{
    (void)env;
    return a->k == A_CLASS ? a : NULL;
}

static PdHead anf_head(AnfRun *r, const Ast *a);

/* The heads `x` and `y` of two alternatives united. */
static PdHead anf_head_join(AnfRun *r, PdHead x, PdHead y)
{
    PdHead h = pcrec_ph_alt(r->cx, &r->pd, x, y);
    for (int i = 0; i < h.h; i++) r->tr.headivs += ((const Ast *)h.pos[i])->u.cls.n;
    r->tr.heads++;
    return h;
}

/* The adjacency head of the alternation `a`: its branches' heads united as a
 * binary counter unites them, a group of `2^i` branches only with one as large.
 * A union copies both classes, so taking the branches one by one kept a copy of
 * the growing class for each (K211's shape); this way a member is copied once a
 * level. */
static PdHead anf_alt_head(AnfRun *r, const Ast *a)
{
    PdHead *part = pcrec_arena_alloc(r->tmp, 32 * sizeof *part);
    unsigned n = 0;
    int top = 0;
    PCREC_SPINE_EACH(e, a, A_ALT) {
        PdHead h = anf_head(r, e);
        for (unsigned c = n; c & 1; c >>= 1) h = anf_head_join(r, h, part[--top]);
        part[top++] = h;
        n++;
    }
    PdHead acc = part[--top];
    while (top) acc = anf_head_join(r, acc, part[--top]);
    return acc;
}

/* THE ADJACENCY HEAD of `a` (§3.5 FIX-2's column; desc.h `PdHead`), one walk:
 * spines iterative, recursion on nesting only. Each node's head is the
 * head's per-kind rule (desc.c `pcrec_ph_node`, its one spelling, read at
 * code-point level through `anf_head_pos`); this walk folds the spines. */
static PdHead anf_head(AnfRun *r, const Ast *a)
{
    switch (a->k) {
    case A_CLASS:
        return pcrec_ph_node(r->cx, a, NULL, anf_head_pos, NULL);
    case A_WCLASS:    /* its own arm (wclass census [5b]) */
        return pcrec_ph_node(r->cx, a, NULL, anf_head_pos, NULL);
    case A_EMPTY:
    case A_EOL:
    case A_CTX:
    case A_GSTART:
    case A_KRESET:
    case A_CALLOUT:
    case A_BREF:
    case A_VAR:
    case A_CALL:
        return pcrec_ph_node(r->cx, a, NULL, anf_head_pos, NULL);
    case A_LOOK:
    case A_CAP:
    case A_BOOL: case A_ATOMIC:
    case A_REP: {
        PdHead b = anf_head(r, a->l);
        return pcrec_ph_node(r->cx, a, &b, anf_head_pos, NULL);
    }
    case A_CAT: {
        PdHead acc = pcrec_ph_unit();
        PCREC_SPINE_EACH(e, a, A_CAT)
            acc = pcrec_ph_cat(r->cx, &r->pd, anf_head(r, e), acc);
        return acc;
    }
    case A_ALT:
        return anf_alt_head(r, a);
    }
    return pcrec_ph_wall(0, false, 0, true);   /* unreachable under -Wswitch */
}

/* The adjacency head of branch `s`: `anf_head`'s `A_CAT` arm over the
 * elements, which need no spine built for them. */
static PdHead anf_seq_head(AnfRun *r, const AnfSeq *s)
{
    if (s->n == 1) return anf_head(r, s->el[0]);
    PdHead acc = pcrec_ph_unit();
    for (int i = s->n - 1; i >= 0; i--)
        acc = pcrec_ph_cat(r->cx, &r->pd, anf_head(r, s->el[i]), acc);
    return acc;
}

/* Position `i`'s term in a branch's hash sum: class hash `h` bound to its
 * place, so equal classes at other positions add another term. */
static AnfKey anf_mix(AnfKey h, int i)
{
    AnfKey x = h + ((AnfKey)i + 1) * 0x9e3779b97f4a7c15u;
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9u;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebu;
    return x ^ (x >> 31);
}

/* ---- branches as element sequences ------------------------------------- */

/* Fresh arrays for a sequence of `n` elements. */
static AnfSeq anf_seq_new(AnfRun *r, int n)
{
    AnfSeq s = { .n = n };
    s.el = pcrec_arena_alloc(&r->cx->arena, (size_t)n * sizeof *s.el);
    s.cl = pcrec_arena_alloc(r->tmp, (size_t)n * sizeof *s.cl);
    return s;
}

/* The sequence of tree `a`. */
static AnfSeq anf_seq_of(AnfRun *r, Ast *a)
{
    AnfSeq s = { .node = a };
    s.n = pcrec_spine_flatten(r->cx, a, A_CAT, &s.el);
    s.cl = pcrec_arena_alloc(r->tmp, (size_t)s.n * sizeof *s.cl);
    for (int i = 0; i < s.n; i++)
        if (s.el[i]->k == A_CLASS) s.cl[i] = anf_cls_of(r, s.el[i]->u.cls.iv, s.el[i]->u.cls.n);
    return s;
}

/* `a`'s first `an` elements followed by `b`'s from `from` on, in arrays of
 * their own. What stands behind another element is kept as it is, an `A_CAT`
 * included: only the front is opened, and `a`'s front is open. */
static AnfSeq anf_seq_join(AnfRun *r, const AnfSeq *a, int an, const AnfSeq *b, int from)
{
    int bn = b->n - from;
    AnfSeq s = anf_seq_new(r, an + bn);
    memcpy(s.el, a->el, (size_t)an * sizeof *s.el);
    memcpy(s.cl, a->cl, (size_t)an * sizeof *s.cl);
    if (bn) {
        memcpy(s.el + an, b->el + from, (size_t)bn * sizeof *s.el);
        memcpy(s.cl + an, b->cl + from, (size_t)bn * sizeof *s.cl);
    }
    return s;
}

/* The `n` elements of `s` from `from` on: a window on `s`'s arrays, an EMPTY
 * branch when `n` is 0. An `A_CAT` in front is opened, which copies. */
static AnfSeq anf_seq_part(AnfRun *r, const AnfSeq *s, int from, int n)
{
    if (n == 0) return anf_seq_of(r, pcrec_ast_node(r->cx, A_EMPTY));
    AnfSeq v = { s->el + from, s->cl + from, n, n == 1 ? s->el[from] : NULL };
    if (v.el[0]->k != A_CAT) return v;
    AnfSeq in = anf_seq_of(r, v.el[0]);
    return n == 1 ? in : anf_seq_join(r, &in, in.n, &v, 1);
}

/* The tree of `s`, built on the first ask. */
static Ast *anf_seq_tree(Ctx *cx, AnfSeq *s)
{
    if (!s->node) s->node = pcrec_spine_build(cx, A_CAT, s->el, s->n);
    return s->node;
}

/* ---- rule M ------------------------------------------------------------- */

/* Fills `b` from branch `s`: a fixed-position set sequence (every element is a
 * class) is MERGEABLE and gets its positions; anything else is kept whole and
 * only ever passed over. */
static void anf_describe(AnfBr *b, AnfSeq *s)
{
    memset(b, 0, sizeof *b);
    b->seq = s;
    if (s->n == 1 && s->el[0]->k == A_EMPTY) {   /* the empty sequence, width 0 (r7 SIM-5) */
        b->merge = true;
        return;
    }
    int w = s->n;
    for (int i = 0; i < w; i++) {
        if (s->el[i]->k != A_CLASS) return;
        b->sum += anf_mix(s->cl[i]->h, i);
    }
    b->pos = (const Ast **)s->el;
    b->cl = s->cl;
    b->w = w;
    b->merge = true;
}

/* The hash of the all-but-`p` key of mergeable branch `b` (`p` = -1: every
 * position): the branch's sum less position `p`'s term, so a pass costs one
 * step per branch and not its width. It only proposes; `anf_key_diff` decides. */
static AnfKey anf_key(const AnfBr *b, int p)
{
    return p < 0 ? b->sum : b->sum - anf_mix(b->cl[p]->h, p);
}

/* The first position other than `p` at which mergeable branches `a` and `b` of
 * one width differ, or that width when there is none (`p` = -1: no position
 * is left out). */
static int anf_key_diff(const AnfBr *a, const AnfBr *b, int p)
{
    int i = 0;
    while (i < a->w && (i == p || a->cl[i] == b->cl[i])) i++;
    return i;
}

/* Are `a` and `b`, whose key hashes are equal, equal at every position but `p`?
 * A different pair is a false match, which can be built on purpose, so the
 * positions its comparison read are charged: no loop over a chain is bounded
 * by the hash alone. The whole width would be too much: such pairs mostly
 * differ early. */
static bool anf_key_confirm(AnfRun *r, const AnfBr *a, const AnfBr *b, int p)
{
    int d = a->w == b->w ? anf_key_diff(a, b, p) : 0;
    r->tr.pairs++;
    r->tr.positions += d;
    if (a->w == b->w && d == a->w) return true;
    anf_tick_reads(r, 1 + d);
    return false;
}

/* THE ADJACENCY TEST (§3.2, first match): may mergeable branch `j` move up
 * past live branch `m`? Row 1: `m`'s head is disjoint from `j` at some
 * position both have, so `m` cannot match where `j` does. Row 2: every way of
 * `m` consumes exactly `j`'s width and `m` writes nothing, so only a
 * same-span match is possible and nothing observable differs. Row 3:
 * anything else REFUSES. A mergeable `m` is its own head (a set sequence:
 * one width, no capture, no `\K`); any other `m` is read through its
 * adjacency head (`anf_head`). */
static bool anf_passes(AnfRun *r, AnfBr *m, const AnfBr *j)
{
    if (!m->merge && !m->hd_set) {
        m->hd = anf_seq_head(r, m->seq);
        m->hd_set = true;
    }
    int mh = m->merge ? m->w : m->hd.h;
    int h = mh < j->w ? mh : j->w;
    for (int p = 0; p < h; p++) {
        const Ast *hp = m->merge ? NULL : m->hd.pos[p];
        const PcrecCpRange *mv = hp ? hp->u.cls.iv : m->cl[p]->iv;
        int mn = hp ? hp->u.cls.n : m->cl[p]->n;
        if (!anf_tick(r, 1 + mn + j->cl[p]->n)) return false;
        if (anf_iv_disjoint(mv, mn, j->cl[p]->iv, j->cl[p]->n)) return true;   /* row 1 */
    }
    if (m->merge) return m->w == j->w;                      /* row 2 / 3 */
    return m->hd.minw == j->w && m->hd.bounded && m->hd.maxw == j->w &&
           !m->hd.writes;                                   /* row 2 / 3 */
}

/* Does `j = b[to]` reach slot `from`: does it pass the adjacency test against
 * every live branch strictly between? `other` is the prefix count of branches
 * that are not mergeable of `j`'s width (row 2's whole-span fast path). */
static bool anf_reach(AnfRun *r, AnfBr *b, const int *other, int from, int to)
{
    if (!anf_tick(r, 1)) return false;
    if (other[to] - other[from + 1] == 0) return true;
    for (int m = from + 1; m < to; m++)
        if (!b[m].dead && !anf_passes(r, &b[m], &b[to])) return false;
    return true;
}

/* An open-addressing-free bucket map from a key hash to the latest HEAD with
 * that hash; heads with one hash chain through `prev` in list order. */
typedef struct {
    int      *bucket;   /* [mask + 1]: latest head index, or -1 */
    int      *prev;     /* [n]: the previous head in the same bucket, or -1 */
    AnfKey   *key;      /* [n]: the head's key hash */
    unsigned  mask;
} AnfHeads;

/* Empties `t` for a pass over `n` branches (at most what it was made for). */
static void anf_heads_clear(AnfHeads *t, int n)
{
    unsigned sz = 16;
    while (sz < 2u * (unsigned)n) sz <<= 1;
    t->mask = sz - 1;
    for (unsigned i = 0; i < sz; i++) t->bucket[i] = -1;
}

/* An empty head map for a list of `n` branches: ONE per merge, cleared per
 * pass. There are (widths x positions x sweeps) passes, and a map each was a
 * third of a wide alternation's memory (K154). */
static void anf_heads_init(Ctx *cx, AnfHeads *t, int n)
{
    size_t sz = 16;
    while (sz < 2u * (size_t)n) sz <<= 1;
    t->bucket = pcrec_arena_alloc(&cx->arena, sz * sizeof *t->bucket);
    t->prev   = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *t->prev);
    t->key    = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *t->key);
    anf_heads_clear(t, n);
}

/* The bucket of key `k`. */
static int *anf_bucket(const AnfHeads *t, AnfKey k)
{
    return &t->bucket[anf_slot(k, t->mask)];
}

/* Drops every mergeable branch identical to an earlier live mergeable one;
 * returns how many. Past the work bound the rest is not looked at. */
static int anf_drop_dups(AnfRun *r, AnfHeads *t, AnfBr *b, int n)
{
    int drops = 0;
    anf_heads_clear(t, n);
    for (int j = 0; j < n && !anf_spent(r); j++) {
        if (b[j].dead || !b[j].merge) continue;
        AnfKey k = anf_key(&b[j], -1);
        int *slot = anf_bucket(t, k);
        bool dup = false;
        int steps = 0;
        for (int h = *slot; h >= 0 && !dup && !anf_spent(r); h = t->prev[h], steps++)
            dup = t->key[h] == k && anf_key_confirm(r, &b[h], &b[j], -1);
        anf_tick_reads(r, steps);
        if (dup) { b[j].dead = true; drops++; continue; }
        t->key[j] = k;
        t->prev[j] = *slot;
        *slot = j;
    }
    return drops;
}

/* One merge's working state over the list `b[0..n)`. */
typedef struct {
    AnfBr   *b;
    int      n;
    AnfHeads t;
    int     *other;     /* [n + 1]: how many live branches before each slot are
                         * not mergeable of the width in hand */
    int      counted;   /* the width `other` is filled for; 0 = none yet */
    bool     met;       /* two branches of the width in hand had one key in this sweep */
} AnfMerge;

/* `m->other` for width `w`, filled on the first ask: most passes find no two
 * branches with one key and never read it. A fold of width `v` kills a branch
 * of width `v` and asked for `v`'s counts first, so counts still held for `w`
 * have seen no other width's fold and are current. */
static const int *anf_others(AnfRun *r, AnfMerge *m, int w)
{
    if (m->counted == w) return m->other;
    anf_tick_reads(r, 1 + m->n / ANF_COUNTS_PER_READ);
    for (int i = 0; i < m->n; i++)
        m->other[i + 1] = m->other[i] + (!m->b[i].dead && !(m->b[i].merge && m->b[i].w == w));
    m->counted = w;
    return m->other;
}

/* ---- growing classes ----------------------------------------------------- */

/* The growth of branch `b`'s class at `p`, OPEN: a fold may add to its set. The
 * position's first fold in a merge gives it a node of its own and copies its
 * list. A later pass goes on in the same list, which it takes back from the
 * record. Only this position has that record: another that came to the set would
 * have made the record its own (`anf_settle`), and this one then starts again
 * with a copy. */
static AnfGrow *anf_grow(AnfRun *r, AnfBr *b, int p)
{
    AnfCls *c = b->cl[p];
    AnfGrow *g = c->grow;
    bool own = g && g->node == b->pos[p];
    if (own && g->open) return g;
    if (!own) {
        g = pcrec_arena_alloc(r->tmp, sizeof *g);
        g->node = pcrec_ast_node(r->cx, A_CLASS);
        g->b = b;
        g->next = r->grown;
        r->grown = g;
        pcrec_cls_set_branches(r->cx, g->node, pcrec_cls_branches(r->cx, b->pos[p]));
        b->pos[p] = g->node;
        pcrec_cpset_init(&g->set, &r->cx->arena);
        pcrec_cpset_add_set(&g->set, c->iv, c->n);
        r->tr.copied += c->n;
    }
    if (own && c->iv == g->set.iv) c->n = -1;
    b->sum -= anf_mix(c->h, p);
    g->rec = (AnfCls){ .grow = g };
    g->open = true;
    g->next_open = r->opened;
    r->opened = g;
    b->cl[p] = &g->rec;
    return g;
}

/* Rule M's fold: widens branch `b`'s class at `p` by branch `j`'s there, and
 * counts the branches it now stands for (`pcrec_cls_branches`), so a reader can
 * count the chain the fold replaced. */
static void anf_fold(AnfRun *r, AnfBr *b, const AnfBr *j, int p)
{
    AnfGrow *g = anf_grow(r, b, p);
    pcrec_cpset_add_set(&g->set, j->cl[p]->iv, j->cl[p]->n);
    g->rec.iv = g->set.iv;
    g->rec.n = g->set.n;
    pcrec_cls_set_branches(r->cx, g->node, pcrec_cls_branches(r->cx, g->node) +
                                           pcrec_cls_branches(r->cx, j->pos[p]));
    r->tr.folds++;
    r->tr.copied += j->cl[p]->n;
}

/* Ends the pass at position `p`: each class it widened is hashed, once, and
 * gets its record back. Until here nothing asked for the hash: the keys of this
 * pass leave position `p` out. */
static void anf_settle(AnfRun *r, int p)
{
    for (AnfGrow *g = r->opened; g; g = g->next_open) {
        AnfCls *c = anf_cls_of(r, g->set.iv, g->set.n);
        c->grow = g;
        g->b->cl[p] = c;
        g->b->sum += anf_mix(c->h, p);
        g->open = false;
    }
    r->opened = NULL;
}

/* Ends the merge: each grown class's list goes to its node and is never written
 * again. */
static void anf_publish(AnfRun *r)
{
    for (AnfGrow *g = r->grown; g; g = g->next) {
        pcrec_cpset_publish(&g->set, g->node);
        g->node = NULL;
    }
    r->grown = NULL;
}

/* Do head `h` and the later branch `j`, equal at every other position, have one
 * class at `p` too? A record answers, but for a class this pass has widened:
 * that one's list is read, and charged. */
static bool anf_same_at(AnfRun *r, const AnfBr *h, const AnfBr *j, int p)
{
    const AnfCls *x = h->cl[p], *y = j->cl[p];
    if (!x->grow || x != &x->grow->rec) return x == y;
    if (x->n != y->n) return false;
    int d = anf_iv_diff(x->iv, y->iv, x->n);
    r->tr.ivsteps += d;
    anf_tick_reads(r, d);
    return d == x->n;
}

/* One (width `w`, position `p`) pass of step M over the `nm` branches `mem`,
 * the live mergeable ones of width `w` in list order: each folds into the
 * EARLIEST head of its all-but-`p` group it can reach (heads tried from the
 * last backwards, stopping at the first refusal: reach is monotone), or
 * becomes a head. One EQUAL to the head it meets, which only a fold can have
 * made, is dropped there with no reach test (the header's DUPLICATES).
 * Returns the folds made. Past the work bound the rest of
 * `mem` is not looked at. */
static int anf_merge_pass(AnfRun *r, AnfMerge *m, const int *mem, int nm, int w, int p)
{
    AnfBr *b = m->b;
    AnfHeads *t = &m->t;
    anf_heads_clear(t, nm);
    int folds = 0;
    for (int x = 0; x < nm && !anf_spent(r); x++) {
        int j = mem[x];
        if (b[j].dead) continue;
        AnfKey k = anf_key(&b[j], p);
        int *slot = anf_bucket(t, k);
        int into = -1, steps = 0;
        bool dup = false;    /* equal to its head: a duplicate a fold made */
        for (int h = *slot; h >= 0 && !anf_spent(r); h = t->prev[h], steps++) {
            if (t->key[h] != k || !anf_key_confirm(r, &b[h], &b[j], p)) continue;
            m->met = true;
            if (anf_same_at(r, &b[h], &b[j], p)) { into = h; dup = true; break; }
            if (!anf_reach(r, b, anf_others(r, m, w), h, j)) break;
            into = h;
        }
        anf_tick_reads(r, steps);
        if (into >= 0) {
            if (!dup) anf_fold(r, &b[into], &b[j], p);
            b[into].seq->node = NULL;
            b[j].dead = true;
            folds++;
            continue;
        }
        t->key[j] = k;
        t->prev[j] = *slot;
        *slot = j;
    }
    anf_settle(r, p);
    return folds;
}

/* Step M to its fixpoint (§3.3): duplicates dropped, then every width
 * ascending and every position last first, swept until nothing folds. A pass
 * reads the branches of its own width only, one step each. A width with one
 * live branch has nothing to fold; nor has one where a whole sweep met no two
 * branches with one key, and only a fold of that width can change its keys, so
 * it leaves the later sweeps. THE CHARGE (K198): folds that keep enabling folds
 * can ask for a sweep per fold, so a pass is charged, as it starts, the
 * branches it reads, at the price of a read (`anf_tick_reads`); `anf_others`
 * is charged the list it counts. */
static int anf_merge(AnfRun *r, AnfBr *b, int n)
{
    Ctx *cx = r->cx;
    int maxw = 0;
    for (int i = 0; i < n; i++)
        if (b[i].merge && b[i].w > maxw) maxw = b[i].w;
    AnfMerge m = { .b = b, .n = n };
    m.other = pcrec_arena_alloc(&cx->arena, (size_t)(n + 1) * sizeof *m.other);
    anf_heads_init(cx, &m.t, n);
    int folds = anf_drop_dups(r, &m.t, b, n);

    /* `mem[at[w] .. at[w] + cnt[w])`: the live mergeable branches of width `w`. */
    int *mem = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *mem);
    if (r->widthcap < maxw + 2) {
        r->widthcap = 2 * (maxw + 2);
        r->widths = pcrec_arena_alloc(&cx->arena, 2 * (size_t)r->widthcap * sizeof *r->widths);
    }
    int *at = r->widths, *cnt = r->widths + r->widthcap;
    memset(at, 0, (size_t)(maxw + 2) * sizeof *at);
    memset(cnt, 0, (size_t)(maxw + 2) * sizeof *cnt);
    for (int i = 0; i < n; i++)
        if (b[i].merge && !b[i].dead) at[b[i].w + 1]++;
    for (int w = 0; w <= maxw; w++) at[w + 1] += at[w];
    for (int i = 0; i < n; i++)
        if (b[i].merge && !b[i].dead) mem[at[b[i].w] + cnt[b[i].w]++] = i;

    /* `ws[0 .. nw)`: the widths the next sweep visits, ascending. */
    int *ws = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *ws), nw = 0;
    for (int w = 1; w <= maxw; w++)
        if (cnt[w] > 1) ws[nw++] = w;

    for (;;) {
        int swept = 0, kept = 0;
        for (int x = 0; x < nw; x++) {
            int w = ws[x], *mw = mem + at[w], live = 0;
            for (int y = 0; y < cnt[w]; y++)
                if (!b[mw[y]].dead) mw[live++] = mw[y];
            cnt[w] = live;
            if (live < 2) continue;
            m.met = false;
            for (int p = w - 1; p >= 0 && anf_tick_reads(r, ANF_PASS_READS + live); p--)
                swept += anf_merge_pass(r, &m, mw, live, w, p);
            if (m.met) ws[kept++] = w;
        }
        nw = kept;
        folds += swept;
        if (swept == 0 || anf_spent(r)) break;
    }
    return folds;
}

/* Step M over the list `br[0..*n)`, compacted in place; returns the folds
 * (a dropped duplicate counts as one). */
static int anf_merge_list(AnfRun *r, AnfSeq *br, int *n)
{
    AnfBr *b = pcrec_arena_alloc(&r->cx->arena, (size_t)*n * sizeof *b);
    for (int i = 0; i < *n; i++) anf_describe(&b[i], &br[i]);
    int nf = anf_merge(r, b, *n);
    anf_publish(r);
    int out = 0;
    for (int i = 0; i < *n; i++)
        if (!b[i].dead) br[out++] = br[i];
    *n = out;
    return nf;
}

/* ---- rules P and S ----------------------------------------------------- */

/* Are nodes `a` and `b` IDENTICAL for suffix factoring (§3.2: the same node,
 * every capture index included)? Only kinds whose whole payload is compared
 * here can be; any other kind is never identical (a decline, the sound
 * direction): a capture (no two branches share an index, branch reset being
 * refused), a lookaround, a callout, a call, `\K`. Spines walk iteratively. */
static bool anf_node_same(AnfRun *r, const Ast *a, const Ast *b)
{
    for (;;) {
        if (a == b) return true;
        if (a->k != b->k || !anf_tick(r, 1)) return false;
        switch (a->k) {
        case A_CLASS:
            if (!anf_tick(r, a->u.cls.n)) return false;
            return anf_cls_eq(r, a, b);
        case A_EMPTY:
            return true;
        case A_CTX:
            if (a->u.ctx.fn != b->u.ctx.fn || a->u.ctx.anchor != b->u.ctx.anchor ||
                a->u.ctx.written || b->u.ctx.written ||
                a->u.ctx.n != b->u.ctx.n || !anf_tick(r, a->u.ctx.n)) return false;
            for (int i = 0; i < a->u.ctx.n; i++)
                if (a->u.ctx.iv[i].lo != b->u.ctx.iv[i].lo ||
                    a->u.ctx.iv[i].hi != b->u.ctx.iv[i].hi) return false;
            return true;
        case A_REP:
            if (a->u.rep.rmin != b->u.rep.rmin || a->u.rep.rmax != b->u.rep.rmax ||
                a->u.rep.greedy != b->u.rep.greedy ||
                a->u.rep.possessive != b->u.rep.possessive) return false;
            a = a->l;
            b = b->l;
            continue;
        case A_CAT:
        case A_ALT:
            if (!anf_node_same(r, a->r, b->r)) return false;
            a = a->l;
            b = b->l;
            continue;
        case A_EOL:
        case A_GSTART:
        case A_KRESET:
        case A_LOOK:
        case A_BREF:
        case A_VAR:
        case A_CALLOUT:
        case A_CALL:
        case A_CAP:
        case A_BOOL: case A_ATOMIC:
        case A_WCLASS:
            return false;
        }
        return false;   /* unreachable under -Wswitch */
    }
}

static int anf_list(AnfRun *r, AnfSeq *br, int n);

/* The list `sub[0..m)` a rule just created, run through the procedure one
 * split deeper (past the depth bound it stays as it is), then spelled as
 * the element sequence it contributes to its branch: nothing (no elements)
 * for a lone EMPTY, a lone branch's own, else one alternation. */
static AnfSeq anf_sublist(AnfRun *r, AnfSeq *sub, int m)
{
    if (r->depth < PCREC_MAX_ALTCLS_FACTOR_DEPTH) {
        r->depth++;
        m = anf_list(r, sub, m);
        r->depth--;
    }
    if (m == 1 && sub[0].el[0]->k == A_EMPTY && sub[0].n == 1) return (AnfSeq){ 0 };
    if (m == 1) return sub[0];
    Ast **node = pcrec_arena_alloc(&r->cx->arena, (size_t)m * sizeof *node);
    for (int i = 0; i < m; i++) node[i] = anf_seq_tree(r->cx, &sub[i]);
    return anf_seq_of(r, pcrec_spine_build(r->cx, A_ALT, node, m));
}

/* Rule P over `br[0..*n)`; true when it factored a run. */
static bool anf_prefix(AnfRun *r, AnfSeq *br, int *n)
{
    Ctx *cx = r->cx;
    int out = 0, i = 0;
    bool changed = false;
    while (i < *n) {
        int j = i + 1;
        if (br[i].el[0]->k == A_CLASS)
            while (j < *n && br[j].el[0]->k == A_CLASS && anf_tick(r, 1 + br[j].el[0]->u.cls.n) &&
                   br[i].cl[0] == br[j].cl[0]) j++;
        if (j - i < 2) { br[out++] = br[i++]; continue; }
        int k = 1;
        for (;;) {
            bool all = true;
            for (int x = i; x < j && all; x++)
                all = br[x].n > k && br[x].el[k]->k == A_CLASS && br[i].n > k &&
                      br[i].el[k]->k == A_CLASS && anf_tick(r, 1 + br[x].el[k]->u.cls.n) &&
                      br[i].cl[k] == br[x].cl[k];
            if (!all) break;
            k++;
        }
        AnfSeq *rest = pcrec_arena_alloc(&cx->arena, (size_t)(j - i) * sizeof *rest);
        for (int x = i; x < j; x++) rest[x - i] = anf_seq_part(r, &br[x], k, br[x].n - k);
        AnfSeq tail = anf_sublist(r, rest, j - i);
        br[out++] = tail.n ? anf_seq_join(r, &br[i], k, &tail, 0)
                           : anf_seq_part(r, &br[i], 0, k);
        if (r->st) r->st->factored++;
        changed = true;
        i = j;
    }
    *n = out;
    return changed;
}

/* Rule S over `br[0..*n)`, P's mirror; true when it factored a run. */
static bool anf_suffix(AnfRun *r, AnfSeq *br, int *n)
{
    Ctx *cx = r->cx;
    int out = 0, i = 0;
    bool changed = false;
    while (i < *n) {
        int j = i + 1, len = br[i].n;
        if (br[i].el[len - 1]->k != A_EMPTY)
            while (j < *n && anf_node_same(r, br[i].el[len - 1], br[j].el[br[j].n - 1])) j++;
        if (j - i < 2) { br[out++] = br[i++]; continue; }
        int s = 1;
        for (;;) {
            bool all = len > s;
            for (int x = i + 1; x < j && all; x++)
                all = br[x].n > s &&
                      anf_node_same(r, br[i].el[len - 1 - s], br[x].el[br[x].n - 1 - s]);
            if (!all) break;
            s++;
        }
        AnfSeq *head = pcrec_arena_alloc(&cx->arena, (size_t)(j - i) * sizeof *head);
        for (int x = i; x < j; x++) head[x - i] = anf_seq_part(r, &br[x], 0, br[x].n - s);
        AnfSeq lead = anf_sublist(r, head, j - i);
        br[out++] = lead.n ? anf_seq_join(r, &lead, lead.n, &br[i], len - s)
                           : anf_seq_part(r, &br[i], len - s, s);
        if (r->st) r->st->factored++;
        changed = true;
        i = j;
    }
    *n = out;
    return changed;
}

/* THE PROCEDURE (§3.3) over the list `br[0..n)`, in place; returns the new
 * count. Rounds of M, P, S until a round's P and S change nothing; a list in
 * which M folded at least once is counted once (`merge_lists`). */
static int anf_list(AnfRun *r, AnfSeq *br, int n)
{
    bool merged = false;
    for (;;) {
        if (r->rules.merge && n > 1 && anf_merge_list(r, br, &n) > 0) merged = true;
        bool changed = false;
        if (r->rules.prefix && n > 1 && anf_tick(r, n)) changed |= anf_prefix(r, br, &n);
        if (r->rules.suffix && n > 1 && anf_tick(r, n)) changed |= anf_suffix(r, br, &n);
        if (!changed) break;
    }
    if (merged && r->st) r->st->merge_lists++;
    return n;
}

/* Prints the counts of a call on `n` branches (tests/resource section 1g). */
static void anf_trace(const AnfRun *r, int n)
{
    if (!pcrec_walk_traced()) return;
    const AnfTrace *t = &r->tr;
    const struct { const char *walk; long long n, steps; } row[] = {
        { "classeq", t->ivs, t->ivsteps },
        { "classfind", t->finds, t->walked },
        { "classclash", t->finds, t->clashes },
        { "branchcmp", t->pairs, t->positions },
        { "altnfwork", n, r->work },
        { "classfold", t->folds, t->copied },
        { "headjoin", t->heads, t->headivs },
    };
    for (size_t i = 0; i < sizeof row / sizeof *row; i++)
        pcrec_walk_trace(row[i].walk, row[i].n < INT_MAX ? (int)row[i].n : INT_MAX, row[i].steps);
}

int pcrec_altnf(Ctx *cx, Ast **br, int n, PcrecAnfRules rules, PcrecAnfStats *st)
{
    if (n < 2) return n;
    Scope sc = pcrec_scope_open(&cx->arena);
    Arena *tmp = pcrec_scope_arena(&sc);
    /* `max_pos` reuses the req walk's run bound in CHARACTER POSITIONS, not
     * bytes: limits.def states this second reader and its unit (review r5
     * altcode SLOT-6). */
    AnfRun r = { .cx = cx, .tmp = tmp, .rules = rules, .st = st,
                 .pd = { &anf_pd_cls, 0, PCREC_MAX_REQ_RUN_SCAN } };
    AnfSeq *seq = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *seq);
    for (int i = 0; i < n; i++) seq[i] = anf_seq_of(&r, br[i]);
    int left = anf_list(&r, seq, n);
    anf_trace(&r, n);
    n = left;
    for (int i = 0; i < n; i++) br[i] = anf_seq_tree(cx, &seq[i]);
    pcrec_scope_close(&sc);
    return n;
}
