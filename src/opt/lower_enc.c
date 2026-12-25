/* lower_enc.c — [M5.0] THE ENCODING LOWERING: the pass that turns a tree of
 * CODE-POINT classes into a tree the byte tier can express, and the one place
 * in this compiler that knows how an encoding spells a character.
 *
 * Design: docs/design/utf8_design.md §2.1 (where it runs and why), §2.1.2 (the
 * position and the splice-in-place invariant, as corrected by stage-1 ruling
 * R2), §2.1.4 (the render helper this pass makes safe), §2.3 (the
 * byte-sequence construction, built here at stage 2).
 *
 * ============================================================================
 * THE INSTANCES ([M5.0] stage 2)
 * ============================================================================
 *
 * An encoding is a SEALED INSTANCE here exactly as it is a sealed backend at
 * the emitter's seam (src/enc/, DD-12 (7)): one `LowerOps` row per
 * encoding, selected ONCE per compile by id, and no `if (enc == UTF8)`
 * anywhere else in the tree. A row carries the three things an encoding knows
 * about its own spelling of a character:
 *
 *   - `lower_class`: rewrite one leaf `A_CLASS` of code-point intervals into
 *     the byte-level form, or answer NULL for "already byte-level". The BYTE
 *     instance is the identity plus §2.1's confinement rule; the UTF8 instance
 *     is §2.3's range-to-byte-sequence decomposition.
 *   - `identity_max`: the greatest code point whose encoded form is its own
 *     single byte, i.e. the bound below which `lower_class` is the identity.
 *     0xFF for `byte`, 0x7F for `utf8`. Read by the `u.rep.revbody` rule
 *     below, which needs "would the lowering change anything in this subtree"
 *     WITHOUT running it.
 *   - `pat_char`: decode ONE PATTERN CHARACTER at a byte offset — the parser's
 *     literal reader (exported as `pcrec_pat_char`), because a literal byte
 *     >= 0x80 in the pattern text IS a place where the encoding changes the
 *     language (§2.7's rule), and ill-formed pattern text is a compile-time
 *     refusal (§2.6 (a): pcrec owes the refusal; the wording is D26 tier 3).
 *
 * ============================================================================
 * THE POSITION, AND THE INVARIANT THAT REPLACES THE ORDERING ARGUMENT
 * ============================================================================
 *
 * `pcrec_lower_enc` runs at `src/core/compile.c:1000`, between
 * `pcrec_postresolve` and the guarded `pcrec_build_nfa`. Two ordering
 * constraints hold it there:
 *
 *   1. IT MUST RUN BEFORE `pcrec_build_nfa` AND BEFORE `pcrec_emit_vm`.
 *      Those are the two consumers that can only express bytes, and the
 *      second is handed the AST ROOT rather than the IR — which is why
 *      "between the parser and the IR" is not a position at all for the VM
 *      half of this compiler. Getting this wrong is r54 E1: a silent
 *      miscompile, not a refusal.
 *   2. IT MUST RUN AFTER `pcrec_postresolve` (:999), which asks module
 *      `lookaround`'s fixed-width rule in CHARACTERS. After the lowering a
 *      two-byte character is an `A_CAT` of two byte classes, so a
 *      character-width walk over a lowered tree would answer 2 where the
 *      truth is 1.
 *
 * THE THIRD CONSTRAINT IS A PROPERTY, NOT A POSITION (stage-1 lane utf8s1's
 * measurement + manager ruling R2; docs/dev/lanes/utf8s1_report.md §4):
 *
 *   THE INVARIANT — `pcrec_lower_enc` SPLICES IN PLACE. It replaces a leaf
 *   `A_CLASS` by MUTATING THE PARENT'S CHILD POINTER, never by rebuilding
 *   the parent, and it NEVER REALLOCATES A NODE THAT IS OR CONTAINS A GROUP
 *   ROOT.
 *
 * `pcrec_callgraph_build` (:961) caches `u.call.body` — "which subtree is
 * that group's, IN THE TREE THE EMITTER WILL WALK" — so a pass that REBUILDS
 * nodes below the graph strands those pointers (MEASURED: a scratch
 * rebuilding lowering at this position moves 45 of tests/recursion's 179
 * artifacts, the call sites' `W` save/restore emitted EMPTY). A group root is
 * an `A_CAP` node (plus the whole `root` for group 0); a leaf `A_CLASS` is
 * neither; and every node on the path down to a replaced leaf keeps its
 * address — so the graph's bindings stay valid and the pass sits below it.
 *
 * THE INVARIANT IS MECHANICAL AT STAGE 2 (R2's owed check): the ONE write the
 * walk can make is `*slot = repl`, and the write site asserts the node being
 * replaced is a leaf `A_CLASS` — the only kind `lower_class` is ever handed,
 * and a kind that is never a group root and contains nothing. A group root's
 * address therefore cannot move across this pass BY CONSTRUCTION, and the
 * assertion is what turns "by construction" into a diagnosed internal error
 * the day the construction changes. `lower_walk` is handed `Ast **slot` — the
 * ADDRESS of the pointer that holds the current node — so it cannot reach a
 * parent even by accident, and the replacement is a new `A_WCLASS` (or empty
 * class) node of its own. THE BYTE TREE UNDER IT IS SHARED by every class of
 * the pattern with the same set (`WideMade`, K260): it holds no group; a
 * table keyed by a node's address keeps a fact of the subtree alone, or, where
 * it keeps a fact of the PLACE, is keyed only by kinds a byte tree never holds;
 * and nothing below this pass writes to a node of it.
 * `pcrec_lower_shared_check` holds the last of these (writes only) at the end
 * of every successful attempt.
 *
 * THE ROOT IS THE ONE SLOT THAT IS NOT A PARENT'S FIELD, and it is handled by
 * the same mechanism: `pcrec_lower_enc` passes `&root` and returns it, sound
 * for group 0's own `.body` because a pattern whose ROOT is a bare `A_CLASS`
 * has no group construct in it at all — asserted at the bottom of this file
 * rather than argued.
 *
 * ============================================================================
 * `u.rep.revbody` — THE REVERSED COPY, RESOLVED (stage 2; utf8s1 report §4)
 * ============================================================================
 *
 * `src/opt/revdet.c` builds a REVERSED COPY of a quantifier body at
 * compile.c:988 — BEFORE this pass — and stage 1 measured 413 corpus classes
 * reachable only through it. Three facts decide what happens to it here:
 *
 *   (1) REVERSAL AND LOWERING DO NOT COMMUTE. The backward walk reads subject
 *       BYTES right-to-left, so the reversed form of a two-byte character
 *       `CE B1` is the byte sequence `B1 CE` — but `revbody` is reversed at
 *       the CODE-POINT level (a class node reverses to itself), so lowering
 *       the reversed copy would emit `CE B1` where the walk needs `B1 CE`.
 *       "Lower revbody too" is therefore NOT one of the available fixes; it
 *       is a silent wrong-order miscompile.
 *   (2) A subtree the lowering LEAVES ALONE has this problem nowhere: if
 *       every class in the body is confined to `identity_max`, forward and
 *       reversed copies alike are already byte-level and the rung's whole
 *       analysis (run in code-point space that coincides with byte space
 *       below `identity_max`... for `byte`, everywhere) is exact.
 *   (3) Declining a rung is ALWAYS sound and costs a VERDICT, never an
 *       answer (§2.5.1's own rule for the possessify/revdet rows).
 *
 * So the rule, applied at the `A_REP` arm: a quantifier whose body the
 * lowering WOULD CHANGE loses the reverse-deterministic rung — `revbody` is
 * cleared, and the emitter's three agreeing readers (vm_cost_rep,
 * vm_count_slots, vm_rep) all see the ordinary frames/counter rung. Under
 * `--encoding=byte` `identity_max == max_cp`, no class is ever above it, and
 * the clear is UNREACHABLE — which is what keeps the identity gate at 100%
 * without an argument. Under `utf8` the 413-class population is ASCII (the
 * corpus's), below `identity_max`, so every one of those reverse machines is
 * consistent with its forward twin BY IDENTITY; the clear reaches only
 * genuinely non-ASCII bodies, where it trades throughput for correctness.
 *
 * ============================================================================
 *
 * ITERATIVE ON `A_CAT`/`A_ALT` SPINES (D10/DD-10/K20): a flat concatenation is
 * as long as the PATTERN and this project has segfaulted its own compiler on a
 * 20,000-character literal once already. IT DOES NOT FOLLOW `u.call.body` —
 * `src/opt/postresolve.c`'s walk header has the full argument, and both halves
 * apply here: following the back edge does not terminate on a recursive call,
 * and it is redundant because a class inside a called group is visited at its
 * own LEXICAL position by this same walk. */

#include <string.h>

#include "core/internal.h"
#include "enc/enc.h"

typedef struct LowerCtx LowerCtx;

typedef struct {
    int       id;            /* PCREC_ENC_* */
    unsigned  identity_max;  /* lower_class is the identity at or below this */
    Ast     *(*lower_class)(LowerCtx *lc, Ast *a);
    unsigned (*pat_char)(Ctx *cx, size_t at, int *len);
    void     (*split)(Ctx *cx, const PcrecCpRange *iv, int n, void *bl);   /* NULL: no wide class */
} LowerOps;

struct LowerCtx {
    Ctx            *cx;
    const LowerOps *ops;
    unsigned        max_cp;  /* the BACKEND's, never a constant here */
    PcrecKeyMap     made;    /* `set_hash` of a set -> its `WideMade` list */
};

/* ---- the BYTE instance --------------------------------------------------- */

/* The identity plus §2.1's confinement rule. The error arm is UNREACHABLE by
 * construction — the parser range-checks `\x{...}` on its literal input
 * (§2.7.3) and a complement cannot exceed `max_cp` — which makes it the
 * assertion that those two facts stay true, at the one place that would
 * notice them stopping. */
static Ast *lower_class_byte(LowerCtx *lc, Ast *a)
{
    for (int i = 0; i < a->u.cls.n; i++)
        if (a->u.cls.iv[i].hi > lc->max_cp)
            pcrec_ctx_fail(lc->cx, 0,
                     "internal error: a class holding code point U+%04X "
                     "survived to the encoding lowering, whose universe ends "
                     "at U+%04X", a->u.cls.iv[i].hi, lc->max_cp);
    return NULL;
}

/* The byte instance's literal reader: one byte at `at`, length 1 always. */
static unsigned pat_char_byte(Ctx *cx, size_t at, int *len)
{
    *len = 1;
    return (unsigned char)cx->pat[at];
}

/* ---- the UTF8 instance --------------------------------------------------- */

/* A growable list of alternation BRANCHES, arena-backed for cpset.c's own
 * reason: this runs inside a compile that can `pcrec_ctx_fail` mid-build. */
typedef struct {
    Ctx  *cx;
    Ast **br;
    int   n, cap;
} U8Branches;

/* Appends `a` to the arena-backed branch list `bl`, growing (doubling from 16)
 * as needed -- arena-backed rather than malloc'd because this runs inside a
 * compile that can pcrec_ctx_fail mid-build. */
static void u8_push_branch(U8Branches *bl, Ast *a)
{
    if (bl->n == bl->cap) {
        int ncap = bl->cap ? bl->cap * 2 : 16;
        Ast **grown = pcrec_arena_alloc(&bl->cx->arena, (size_t)ncap * sizeof *grown);
        for (int i = 0; i < bl->n; i++) grown[i] = bl->br[i];
        bl->br = grown;
        bl->cap = ncap;
    }
    bl->br[bl->n++] = a;
}

/* One byte-range leaf: an `A_CLASS` whose single interval is a contiguous
 * BYTE range — exactly what src/ir/nfa.c compiles into one N_CLASS state and
 * §2.1.4's render helper accepts without complaint. */
static Ast *u8_byte_class(Ctx *cx, unsigned lo, unsigned hi)
{
    Ast *a = pcrec_ast_node(cx, A_CLASS);
    PcrecCpSet s;
    pcrec_cpset_init(&s, &cx->arena);
    pcrec_cpset_add(&s, lo, hi);
    pcrec_cpset_publish(&s, a);
    return a;
}

/* One SEQUENCE branch from per-position byte ranges: a left-nested `A_CAT`
 * spine of byte-range classes — p_cat's own shape, so nothing downstream
 * meets a new tree geometry. n == 1 is the bare class. */
static Ast *u8_seq(Ctx *cx, const unsigned char *rlo, const unsigned char *rhi,
                   int n)
{
    Ast *res = u8_byte_class(cx, rlo[0], rhi[0]);
    for (int i = 1; i < n; i++) {
        Ast *cat = pcrec_ast_node(cx, A_CAT);
        cat->l = res;
        cat->r = u8_byte_class(cx, rlo[i], rhi[i]);
        res = cat;
    }
    return res;
}

/* Emit branches covering the code-point interval [lo, hi], where both ends
 * encode to the same length `n`. The classic decomposition ([Cox07], [Ragel];
 * §2.3): peel until the low end's suffix is all-minimum and the high end's is
 * all-maximum, at which point the interval is a "box" — an exact byte prefix,
 * one lead range, full continuation ranges — and one branch expresses it.
 * Each recursion pins at least one more suffix byte, so depth is O(n). */
static void u8_box(U8Branches *bl, unsigned lo, unsigned hi, int n)
{
    unsigned char lb[4], hb[4];
    pcrec_utf8_encode(lo, lb);
    pcrec_utf8_encode(hi, hb);

    /* longest common prefix */
    int p = 0;
    while (p < n && lb[p] == hb[p]) p++;

    if (p == n) {               /* lo == hi: one exact sequence */
        u8_push_branch(bl, u8_seq(bl->cx, lb, hb, n));
        return;
    }

    /* If the LOW end's suffix past position p is not all-minimum, split off
     * the largest cp sharing lo's byte at position p: its suffix is all 0xBF
     * (all 0x3F in value bits). */
    bool lo_min = true, hi_max = true;
    for (int i = p + 1; i < n; i++) {
        if (lb[i] != 0x80) lo_min = false;
        if (hb[i] != 0xBF) hi_max = false;
    }
    if (!lo_min) {
        unsigned m = lo | ((1u << (6 * (n - 1 - p))) - 1u);
        u8_box(bl, lo, m, n);
        u8_box(bl, m + 1, hi, n);
        return;
    }
    if (!hi_max) {
        unsigned m = hi & ~((1u << (6 * (n - 1 - p))) - 1u);
        u8_box(bl, lo, m - 1, n);
        u8_box(bl, m, hi, n);
        return;
    }

    /* The box: exact bytes 0..p-1, lead range at p, full ranges after. */
    {
        unsigned char rlo[4], rhi[4];
        for (int i = 0; i < p; i++) { rlo[i] = lb[i]; rhi[i] = lb[i]; }
        rlo[p] = lb[p]; rhi[p] = hb[p];
        for (int i = p + 1; i < n; i++) { rlo[i] = 0x80; rhi[i] = 0xBF; }
        u8_push_branch(bl, u8_seq(bl->cx, rlo, rhi, n));
    }
}

/* Split [lo, hi] at the UTF-8 length boundaries and the surrogate range, then
 * hand each same-length piece to u8_box. The surrogate exclusion is §2.3's:
 * U+D800–U+DFFF have no UTF-8 encoding, so they are simply ABSENT from the
 * automaton — which is where §2.6's "ill-formed matches nothing" comes from,
 * and what sabotage row S-U7 deletes. */
static void u8_ranges(U8Branches *bl, unsigned lo, unsigned hi)
{
    static const struct { unsigned lo, hi; int n; } band[] = {
        { 0x0,     0x7F,     1 },
        { 0x80,    0x7FF,    2 },
        { 0x800,   0xD7FF,   3 },
        /* U+D800–U+DFFF: no encoding — deliberately no band. */
        { 0xE000,  0xFFFF,   3 },
        { 0x10000, 0x10FFFF, 4 },
    };
    for (size_t i = 0; i < sizeof band / sizeof *band; i++) {
        unsigned l = lo > band[i].lo ? lo : band[i].lo;
        unsigned h = hi < band[i].hi ? hi : band[i].hi;
        if (l <= h) u8_box(bl, l, h, band[i].n);
    }
}

/* [CLS-TREE] S3 THE PRODUCER: an `A_WCLASS` over `cls`'s own code-point set
 * (the published list is shared, never copied — cpset.c's rule) with `child`,
 * the byte-level rewrite, as its `l`. The one place the kind is made, and it
 * is made only for a class this ENCODING spells in more than one code unit,
 * which is what a non-NULL `lower_class` answer already means; the byte
 * instance never reaches it. `reg` stays the arena's NULL, exactly as the
 * rewrite's own nodes were. */
static Ast *wclass_of(LowerCtx *lc, const Ast *cls, Ast *child)
{
    Ast *w = pcrec_ast_node(lc->cx, A_WCLASS);
    w->u.wcls.iv = cls->u.cls.iv;
    w->u.wcls.n  = cls->u.cls.n;
    w->l = child;
    return w;
}

/* ---- the canonical SPLIT, the boxes a class's set lowers to -------------- */

/* The UTF-8 instance's split: `u8_ranges` per interval, the boxes
 * `lower_class_utf8` starts from, before any merge, and the boxes
 * `pcrec_lower_boxes` hands the VM island. The one splitter: both readers
 * call it (review r5 altcode SLOT-4). The byte instance has none, because no
 * `A_WCLASS` exists under `byte`: `lower_class_byte` never builds one, so
 * nothing asks for a byte set's boxes, and `pcrec_lower_boxes` refuses by
 * name if something does. */
static void split_utf8(Ctx *cx, const PcrecCpRange *iv, int n, void *bl)
{
    (void)cx;
    for (int i = 0; i < n; i++) u8_ranges(bl, iv[i].lo, iv[i].hi);
}

/* A set already lowered in this pass, and the byte tree it got. */
typedef struct PcrecWideMade {
    const Ast *cls;          /* the class it was made for: its set is the key */
    Ast       *bytes;
    bool       shared;       /* a second class got it, when its `sum` was taken */
    uint64_t   sum;
    struct PcrecWideMade *next;    /* another set of the same hash */
    struct PcrecWideMade *older;   /* every set of the pass (`Ctx.wide_made`) */
} WideMade;

/* One step of a 64-bit mixing hash. */
static uint64_t mix(uint64_t h, uint64_t v)
{
    h = (h ^ v) * UINT64_C(0x9E3779B97F4A7C15);
    return h ^ h >> 32;
}

/* A sum over every byte of byte tree `a`: its nodes and its leaves' ranges. */
static uint64_t tree_sum(const Ast *a, uint64_t h)
{
    for (; a; a = a->l) {
        uint64_t w[sizeof *a / sizeof(uint64_t)];
        memcpy(w, a, sizeof w);
        for (size_t i = 0; i < sizeof w / sizeof *w; i++) h = mix(h, w[i]);
        if (a->k == A_CLASS)
            for (int i = 0; i < a->u.cls.n; i++)
                h = mix(h, (uint64_t)a->u.cls.iv[i].lo << 32 | a->u.cls.iv[i].hi);
        if (a->r) h = tree_sum(a->r, h);
    }
    return h;
}

/* Refuses the compile where a byte tree that several classes share is no
 * longer what was built: a pass wrote to one copy and changed them all. */
void pcrec_lower_shared_check(Ctx *cx)
{
    for (const WideMade *m = cx->wide_made; m; m = m->older)
        if (m->shared && tree_sum(m->bytes, 0) != m->sum)
            pcrec_ctx_fail(cx, 0, "internal error: a pass wrote to the byte "
                           "tree that equal wide classes share");
}

/* A hash of class `a`'s code-point set. */
static uint64_t set_hash(const Ast *a)
{
    uint64_t h = 0;
    for (int i = 0; i < a->u.cls.n; i++)
        h = mix(h, (uint64_t)a->u.cls.iv[i].lo << 32 | a->u.cls.iv[i].hi);
    return h;
}

/* The byte tree already made for a class with `a`'s set, now shared, or NULL. */
static Ast *made_find(LowerCtx *lc, uint64_t key, const Ast *a)
{
    const size_t len = (size_t)a->u.cls.n * sizeof *a->u.cls.iv;
    WideMade *m = pcrec_keymap_get(&lc->made, key);
    while (m && (m->cls->u.cls.n != a->u.cls.n ||
                 memcmp(m->cls->u.cls.iv, a->u.cls.iv, len) != 0))
        m = m->next;
    if (!m) return NULL;
    if (!m->shared) {
        m->shared = true;
        m->sum = tree_sum(m->bytes, 0);
    }
    return m->bytes;
}

/* Records `bytes` as the byte tree of `cls`'s set. */
static void made_add(LowerCtx *lc, uint64_t key, const Ast *cls, Ast *bytes)
{
    WideMade *m = pcrec_arena_alloc(&lc->cx->arena, sizeof *m);
    void **head = pcrec_keymap_at(&lc->cx->arena, &lc->made, key);
    *m = (WideMade){ cls, bytes, false, 0, *head, lc->cx->wide_made };
    *head = lc->cx->wide_made = m;
}

/* The UTF8 rewrite of one class node: NULL for a class the byte tier already
 * expresses (every interval at or below 0x7F — the identity fast path that
 * keeps an ASCII pattern's tree untouched, and with it §8.5's expectation
 * that the two encodings' artifacts agree on ASCII by construction), else an
 * `A_WCLASS` over the set whose byte child is an `A_ALT` of byte-range
 * sequences covering it ([CLS-TREE] S3), made once per set (K260: `\p{L}`'s
 * costs 750 KB, and a pattern may hold it thousands of times). A set with no
 * encodable member
 * stays a byte-confined empty `A_CLASS`. */
static Ast *lower_class_utf8(LowerCtx *lc, Ast *a)
{
    bool ascii = true;
    for (int i = 0; i < a->u.cls.n; i++)
        if (a->u.cls.iv[i].hi > 0x7F) { ascii = false; break; }
    if (ascii) return NULL;

    for (int i = 0; i < a->u.cls.n; i++)
        if (a->u.cls.iv[i].hi > lc->max_cp)
            pcrec_ctx_fail(lc->cx, 0,
                     "internal error: a class holding code point U+%04X "
                     "survived to the encoding lowering, whose universe ends "
                     "at U+%04X", a->u.cls.iv[i].hi, lc->max_cp);

    const uint64_t key = set_hash(a);
    Ast *known = made_find(lc, key, a);
    if (known) return wclass_of(lc, a, known);

    {
        U8Branches bl = { lc->cx, NULL, 0, 0 };
        split_utf8(lc->cx, a->u.cls.iv, a->u.cls.n, &bl);

        if (bl.n == 0) {
            /* Everything fell in the surrogate gap: the set has no encodable
             * member, so the class matches nothing. An empty interval list
             * renders to the all-zero bitmap, which is exactly that. */
            Ast *e = pcrec_ast_node(lc->cx, A_CLASS);
            PcrecCpSet s;
            pcrec_cpset_init(&s, &lc->cx->arena);
            pcrec_cpset_publish(&s, e);
            return e;
        }

        /* [RUN-POS-SET] stage 1: the boxes go to the alternation owner,
         * sibling merge only (docs/design/alt_normal_form.md §5 stage 1).
         * The adjacency test holds for every pair by construction (boxes are
         * pairwise disjoint and prefix-free, and effect-free), so the merge
         * moves no answer; it shortens the list (`(?i)β`'s `ce 92|ce b2|cf 90`
         * becomes `ce [92 b2]|cf 90`). `-fno-altcls-merge` denies the owner's
         * merge at both its callers, this one and altcls (§11). Not counted
         * in `altcls_merges`: the program bytes and tables already record it
         * (§5 stage 1, RDY-2). */
        if (!pcrec_opt_has(lc->cx->opt, PCREC_NO_ALTCLS_MERGE))
            bl.n = pcrec_altnf(lc->cx, bl.br, bl.n,
                               (PcrecAnfRules){ .merge = true }, NULL);

        /* Left-nested A_ALT chain, ascending code-point order of the boxes'
         * first members. The branches are pairwise disjoint on their FIRST
         * byte or share it with disjoint continuations, so preference order
         * cannot matter semantically; ascending is picked for determinism.
         * No `A_CAT(A_EMPTY, alt)` seal: since K123 the lookbehind's branch
         * split peels exactly `u.look.nbranch - 1` spine nodes, so a bare
         * alternation in a first-branch slot is read whole (the `A_WCLASS`
         * wrapper is what stays load-bearing there). */
        Ast *res = pcrec_spine_build(lc->cx, A_ALT, bl.br, bl.n);
        made_add(lc, key, a, res);
        return wclass_of(lc, a, res);
    }
}

/* The UTF-8 instance's literal reader: decodes one code point at `at` (length
 * 1..4) through the one decoder (`pcrec_utf8_decode`, enc.h), refusing an
 * ill-formed sequence by name -- a lead byte that cannot start a character, a
 * truncated multi-byte sequence, an overlong encoding (10.46 refuses those in
 * patterns too), a surrogate code point, or a value above U+10FFFF. */
static unsigned pat_char_utf8(Ctx *cx, size_t at, int *len)
{
    const unsigned char *p = (const unsigned char *)cx->pat;
    unsigned cp = 0;
    switch (pcrec_utf8_decode(p, cx->patlen, at, &cp, len)) {
    case PCREC_UTF8_OK:
        break;
    case PCREC_UTF8_BAD_LEAD:
        pcrec_ctx_fail(cx, at, "ill-formed UTF-8 in pattern: byte 0x%02X cannot "
                         "start a character", p[at]);
        break;
    case PCREC_UTF8_TRUNCATED:
        pcrec_ctx_fail(cx, at, "ill-formed UTF-8 in pattern: truncated %d-byte "
                         "character", *len);
        break;
    case PCREC_UTF8_OVERLONG:
        pcrec_ctx_fail(cx, at, "ill-formed UTF-8 in pattern: overlong encoding");
        break;
    case PCREC_UTF8_SURROGATE:
        pcrec_ctx_fail(cx, at, "ill-formed UTF-8 in pattern: surrogate code point "
                         "U+%04X", cp);
        break;
    case PCREC_UTF8_TOO_BIG:
        pcrec_ctx_fail(cx, at, "ill-formed UTF-8 in pattern: code point above "
                         "U+10FFFF");
        break;
    }
    return cp;
}

/* ---- the instance table and its one dispatch ----------------------------- */

static const LowerOps lower_ops[] = {
    { PCREC_ENC_BYTE, 0xFFu, lower_class_byte, pat_char_byte, NULL },
    { PCREC_ENC_UTF8, 0x7Fu, lower_class_utf8, pat_char_utf8, split_utf8 },
};

/* The LowerOps instance for cx->opt->encoding, or an internal-error refusal if
 * the compile gate admitted an encoding this pass does not know. */
static const LowerOps *ops_for(Ctx *cx)
{
    for (size_t i = 0; i < sizeof lower_ops / sizeof *lower_ops; i++)
        if (lower_ops[i].id == cx->opt->encoding) return &lower_ops[i];
    pcrec_ctx_fail(cx, 0, "internal error: no lowering instance for encoding id %d "
                    "(the compile gate admitted an encoding this pass does "
                    "not know)", cx->opt->encoding);
    return NULL; /* unreachable */
}

/* THE PARSER'S LITERAL READER (§2.7): decode one pattern character at `at`,
 * report its byte length. Under `byte` this is the byte itself; under `utf8`
 * it is a full UTF-8 decode with compile-time refusals for ill-formed text.
 * Exported for src/parse/parse.c's literal sites — the decode lives HERE
 * because this file is the one place that knows how an encoding spells a
 * character, and a second spelling of that fact in the parser would be the
 * two-decoders drift §5.2.1 already refuses once for `back_step`. */
unsigned pcrec_pat_char(Ctx *cx, size_t at, int *len)
{
    return ops_for(cx)->pat_char(cx, at, len);
}

/* [RUN-POS-SET] THE CANONICAL SPLIT of a code-point set: the box branches
 * (byte-range sequences, ascending) this encoding's lowering starts from,
 * BEFORE the owner's merge, so a function of the set alone. Exported for the
 * VM island's `A_WCLASS` arm (src/gen/emit_vm.c), which states today's
 * admission ("every box a single string") as a predicate on the set, so a
 * merged class keeps the island its unmerged spelling had
 * (docs/design/alt_normal_form.md §5 stage 1). The splitter is this file's
 * own, never a copy. `*nb` gets the box count. */
Ast **pcrec_lower_boxes(Ctx *cx, const PcrecCpRange *iv, int n, int *nb)
{
    U8Branches bl = { cx, NULL, 0, 0 };
    const LowerOps *ops = ops_for(cx);
    if (!ops->split)
        pcrec_ctx_fail(cx, 0, "internal error: the canonical split was asked "
                       "for under an encoding that builds no wide class");
    ops->split(cx, iv, n, &bl);
    *nb = bl.n;
    return bl.br;
}

/* Does the lowering leave every class in this subtree alone? Walked over a
 * DETACHED subtree (`u.rep.revbody`), so unlike `lower_walk` it follows plain
 * child edges and carries no slot. Iterative on spines for the same K20
 * reason; A_CALL is a back edge and stops (a detached reversed body cannot
 * contain one today — revdet declines calls — but the arm costs nothing and
 * the walk must not be the first to find out otherwise). */
static bool subtree_is_identity(const LowerCtx *lc, const Ast *a)
{
    const LowerOps *ops = lc->ops;
    for (;;) {
        switch (a->k) {
        /* [CLS-TREE] S3 (D-1): a detached reversed copy is built ABOVE this
         * pass and never lowered, so it cannot hold one; LOUD, because this
         * walk reads a class's set. */
        case A_WCLASS:
            pcrec_wcls_misplaced(lc->cx, "subtree_is_identity");
        case A_CLASS:
            for (int i = 0; i < a->u.cls.n; i++)
                if (a->u.cls.iv[i].hi > ops->identity_max) return false;
            return true;
        case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_KRESET:
        case A_BREF: case A_CALL:
        case A_VAR:
        case A_CALLOUT:
            return true;
        case A_CAP: case A_ATOMIC: case A_LOOK:
            a = a->l;
            continue;
        case A_REP:
            if (a->u.rep.revbody &&
                !subtree_is_identity(lc, a->u.rep.revbody))
                return false;
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            while (a->k == k) {
                if (!subtree_is_identity(lc, a->r)) return false;
                a = a->l;
            }
            continue;
        }
        case A_BOOL:
            PCREC_FILTER_EACH(f, a)
                if (!subtree_is_identity(lc, f->body)) return false;
            a = a->l;
            continue;
        }
        /* No `default:` — mrl.c:18-24's rule; see lower_walk's twin comment. */
        return true;
    }
}

/* `slot` is the ADDRESS of the pointer holding the current node — its
 * parent's `->l` or `->r`, or `&root` at the top. Writing through it is the
 * whole of the in-place splice, and it is the only write this walk makes
 * besides the `A_REP` arm's revbody clear (a field on a node the walk was
 * handed, never a reallocation). */
static void lower_walk(LowerCtx *lc, Ast **slot)
{
    for (;;) {
        Ast *a = *slot;
        switch (a->k) {
        /* [CLS-TREE] S3: this pass's own product, spliced where a leaf
         * `A_CLASS` stood and never walked again (the splice returns). Met
         * here, the lowering is running over a tree it already lowered. */
        case A_WCLASS:
            pcrec_wcls_misplaced(lc->cx, "lower_walk");
        case A_CLASS: {
            Ast *repl = lc->ops->lower_class(lc, a);
            /* THE SPLICE: one pointer, in a parent this walk never rebuilt.
             * That the replaced node is a LEAF `A_CLASS` — never a group
             * root, containing none — is guaranteed by this arm being the
             * only splice site; the check that makes the guarantee
             * MECHANICAL rather than shape-read is the group-root address
             * signature in `pcrec_lower_enc` below (R2's owed check), which
             * would catch a future arm splicing anything else. */
            if (repl) *slot = repl;
            return;
        }
        case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_KRESET:
        case A_BREF:
        case A_VAR:
        case A_CALLOUT:
        /* THE BACK EDGE STOPS HERE — see this file's header. */
        case A_CALL:
            return;
        case A_REP:
            /* THE `u.rep.revbody` RULE — see the header's own section. The
             * reversed copy was built at code-point level BEFORE this pass;
             * reversal and lowering do not commute, so a body this instance
             * would CHANGE loses the rung rather than gaining a wrong-order
             * reverse machine. Cleared BEFORE descending, so the decision is
             * taken on the same un-lowered view revdet analysed. */
            if (a->u.rep.revbody &&
                !subtree_is_identity(lc, a->u.rep.revbody))
                a->u.rep.revbody = NULL;
            slot = &a->l;
            continue;
        case A_CAP: case A_ATOMIC: case A_LOOK:
            slot = &a->l;
            continue;
        case A_CAT: case A_ALT: {
            /* The spine is walked ITERATIVELY with the slot carried down it,
             * so a 20,000-element concatenation costs no stack (K20). `s`
             * always holds the address of the pointer to the current spine
             * node, and recursion is into the ITEMS only. */
            const AKind k = a->k;
            Ast **s = slot;
            while ((*s)->k == k) {
                Ast *t = *s;
                lower_walk(lc, &t->r);
                s = &t->l;
            }
            slot = s;
            continue;
        }
        case A_BOOL:
            PCREC_FILTER_EACH(f, a) lower_walk(lc, &f->body);
            slot = &a->l;
            continue;
        }
        /* No `default:` — mrl.c:18-24's rule, and `postresolve.c`'s. A node
         * kind added after this file is written must be a COMPILE ERROR here,
         * because "can this construct CONTAIN a character set" is a question
         * only the author of the new kind can answer and inheriting "no" is
         * the silent wrong answer: it would leave a code-point class in a
         * subtree the emitter then reads as bytes, which is r54 E1 with the
         * lowering present and blind. */
        return;
    }
}

/* THE GROUP-ROOT ADDRESS SIGNATURE (R2's owed stage-2 check): the count of
 * `A_CAP` nodes in the MAIN tree and a mixed hash of their addresses. Taken
 * before and after the pass and compared, it is the splice-in-place invariant
 * as a diagnosed fact rather than a shape a reviewer reads: a lowering that
 * reallocated, dropped or duplicated any group root — the exact staleness
 * that emptied `W` on 45 of tests/recursion's artifacts in the stage-1
 * measurement — changes the signature. It deliberately does NOT follow
 * `u.call.body` (an alias into this same tree — every callee is reached at
 * its lexical position) or `u.rep.revbody` (a DETACHED copy; its `A_CAP`
 * clones are not graph-bound roots, and this pass legitimately clears the
 * field between the two snapshots). */
static void cap_sig(const Ast *a, int *n, uintptr_t *sig)
{
    for (;;) {
        switch (a->k) {
        case A_CLASS: case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_KRESET:
        case A_BREF: case A_CALL:
        case A_VAR:
        case A_CALLOUT:
            return;
        case A_CAP:
            (*n)++;
            /* Fibonacci-style mix so a swap of two addresses cannot cancel
             * the way a plain XOR of an even multiset would. */
            *sig = (*sig ^ (uintptr_t)a) * (uintptr_t)0x9E3779B97F4A7C15ull;
            a = a->l;
            continue;
        case A_REP: case A_ATOMIC: case A_LOOK:
        /* [CLS-TREE] S3: the AFTER snapshot meets the lowering's product;
         * its byte child holds no group root. */
        case A_WCLASS:
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            while (a->k == k) {
                cap_sig(a->r, n, sig);
                a = a->l;
            }
            continue;
        }
        case A_BOOL:
            PCREC_FILTER_EACH(f, a) cap_sig(f->body, n, sig);
            a = a->l;
            continue;
        }
        return;
    }
}

/* Lowers every A_CLASS in `root` to this encoding's own representation (byte
 * confinement or UTF-8 byte-sequence alternation, via ops_for's instance),
 * then asserts the splice-in-place invariant held (R2: the same group roots,
 * by address AND a structural signature, before and after) -- the one
 * exception being a bare-A_CLASS-root pattern, whose replacement is asserted
 * safe only because it can carry no A_CALL that cached the old root as group
 * 0's body. */
Ast *pcrec_lower_enc(Ctx *cx, Ast *root)
{
    LowerCtx lc = { .cx = cx, .ops = ops_for(cx) };
    int cap_n0 = 0, cap_n1 = 0;
    uintptr_t sig0 = 0, sig1 = 0;
    const PcrecEnc *e = pcrec_enc_by_id(cx->opt->encoding);
    if (!e)
        pcrec_ctx_fail(cx, 0, "internal error: no encoding row for id %d",
                 cx->opt->encoding);
    lc.max_cp = e->max_cp;

    {
        Ast *was = root;
        cap_sig(root, &cap_n0, &sig0);
        lower_walk(&lc, &root);
        cap_sig(root, &cap_n1, &sig1);
        if (cap_n0 != cap_n1 || sig0 != sig1)
            pcrec_ctx_fail(cx, 0, "internal error: a group root's node address "
                            "moved across the encoding lowering — the "
                            "splice-in-place invariant (R2) is broken "
                            "(%d/%d group roots)", cap_n0, cap_n1);

        /* THE ROOT ASSERTION — the one place the in-place-splice invariant
         * could stop holding, checked rather than argued.
         *
         * Replacing the ROOT is legal only because a pattern whose root is a
         * bare `A_CLASS` contains no group construct, hence no `A_CALL`,
         * hence nothing that captured group 0's `.body` at
         * `pcrec_callgraph_build`. That is a claim about a coincidence of two
         * facts, and coincidences are what stop being true — so it is
         * asserted here, at the moment the root moves. (Reachable at stage 2:
         * `-e utf8 'α'` really does replace the root — with `cx->callgraph`
         * NULL, which is why the conjunction and not the replacement is the
         * error.) */
        if (root != was && cx->callgraph)
            pcrec_ctx_fail(cx, 0, "internal error: the encoding lowering replaced "
                            "the AST root of a call-bearing pattern — group "
                            "0's cached body now names an abandoned node");
    }
    return root;
}
