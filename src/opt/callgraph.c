/* callgraph.c — [DD-14] THE CALL GRAPH: which groups are called, what each
 * callee reaches, and the two things that cannot be answered without it;
 * and ([VLOOKBEHIND] stage 2) THE GROUP TABLE, the per-group facts whose
 * value composes through a group's body and reads other groups' values.
 *
 * Design: docs/design/subroutines_design.md §4.2 (`.body`), §4.3 (marking),
 * §4.4 (the back-edge rule), §4.4b (the `minw` fixpoint), §6.3 (the linkage);
 * docs/design/vlookbehind.md §6.2.1 (the group table and its columns).
 *
 * TWO PRODUCTS, ONE PASS. The CALL GRAPH (`cx->callgraph`) exists only for
 * a pattern with a call. The GROUP TABLE (`cx->grouptab`) exists for a
 * pattern with a call OR a deferred lookbehind — so a call-FREE pattern
 * whose lookbehind holds a backreference (`(a)(?<=\1)x`) gets the table and
 * its FOLLOWED column (`lo`/`hi`/`hs`, references and calls as edges) and no
 * call graph; the OPAQUE columns (`minw`, `cwmax`) are the call graph's,
 * published onto the `A_CALL` sites. All columns are filled by ONE loop
 * (`cg_loop`, "the columns" below); a pattern with neither a call nor a
 * deferred lookbehind returns from the first scan.
 *
 * WHY THIS FILE EXISTS AT ALL, in one sentence: `Ast.u.call.body` is the AST's
 * first `Ast*` -> `Ast*` BACK EDGE, and every walker in `src/` is a bare
 * `const Ast *` descent with no context, no memo and no visited set — so a
 * question whose answer for a call genuinely IS the callee's ("how wide is
 * this?", "can it match empty?") is not expressible at the walker at all. It
 * needs a memoised fixpoint over the SCC-condensed graph, and that is what is
 * here (the opaque columns iterate such a fixpoint; the followed column
 * saturates its cycles, "the columns" below). A WHOLE-TREE PREDICATE, by contrast, needs none of this and must not
 * follow the edge: it already visits the callee at the callee's own lexical
 * position, so following it is redundant AND non-terminating (`(a(?1))` hangs
 * the COMPILER, in predicates asked of every pattern).
 *
 * ================================================================
 * THE PASS ORDER IS THE POINT, AND IT IS THIS FILE'S OWN FINDING
 * ================================================================
 *
 * `.body` is a CACHE. `u.call.target` is the durable fact, and `.body` is
 * "which subtree is that group's, in the tree the emitter is about to walk".
 * Those are two different questions the moment a pass REBUILDS a node, and
 * pcrec has two such passes:
 *
 *   - `pcrec_altcls` (src/opt/altcls.c, run immediately after parse) allocates
 *     NEW nodes: its `A_REP`/`A_CAP` arms do `*r = *a; r->l = body;`, and its
 *     two stages rebuild spines and merge branches into a fresh `A_CLASS`. On
 *     `((?:a|b))(?1)` the tree's group 1 becomes a NEW `A_CAP` over `[ab]`.
 *   - `pcrec_discharge_atomic` (src/opt/atomic.c, from `pcrec_select_engine`)
 *     SPLICES an `A_ATOMIC` out, so a callee whose root was that node would be
 *     reached with the cut still in it.
 *
 * A `.body` captured at END OF PARSE — where wave A2's `PendingRef` comment
 * and design §4.2 both put it — therefore names, for `((?:a|b))(?1)`, a
 * subtree that is NO LONGER IN THE TREE. Under `CALL_LINKAGE` the callee
 * REGION would be emitted from the stale subtree while the LEXICAL occurrence
 * came from the new one: **TWO DIFFERENT PROGRAMS FOR ONE GROUP**, with §4.4c's
 * slot indices and §5.3's `W` computed over whichever of the two was handed
 * over — which is §5.3b's axis-C miscompile arriving by a third route.
 *
 * WAVE A2 FOUND IT (commit 513de65) and left wave B+C three answers: resolve
 * `.body` after the rewrites, have every rewriting pass update it, or exempt
 * callee subtrees from rewriting. **THIS FILE IMPLEMENTS THE FIRST**, and the
 * other two are worse for reasons worth writing down rather than re-deriving:
 * (b) puts the obligation on every FUTURE rewriting pass, with no diagnostic
 * when one forgets — the drift D24's registry exists to prevent, one level
 * down; (c) makes a called group's emitted code differ from an uncalled one's
 * for no semantic reason and would forfeit `altcls`'s wins on exactly the
 * bodies a recursive pattern runs most.
 *
 * SO THE BIND IS DRIVEN FROM `target` OVER THE FINAL TREE, and it is the only
 * writer of `.body` anywhere. `S144` is its detector, with `((?:a|b))(?1)` as
 * the altcls witness and `((?>a)b)(?1)` as the discharge witness.
 *
 * ================================================================
 * WHAT THIS FILE DOES *NOT* COMPUTE, AND WHY EACH LIVES ELSEWHERE
 * ================================================================
 *
 * `W` is in `src/gen/emit_vm.c`, which is a deviation from design §4.4b's
 * "one mechanism, and this is the only list of its consumers" and is the
 * wave's largest amendment to the design. The `nonnullable` fixpoint was
 * there too, for the reason that its recurrence (`vm_nullable`) was `static`
 * to the emitter; [PATFACTS] 3.5 exported the recurrence as `pcrec_nullable`
 * and K69 (known_issues.md) brought the field HERE, read off `minw`'s own
 * fixpoint (`cg_publish`) rather than iterated a second time — a second
 * iteration would be a second answer to "can this match empty", which is the
 * failure mode `vm_marked`, `vm_cuts` and `vm_cursor_fits` are each ONE
 * predicate to avoid. So what stays in the emitter is:
 *
 *   - `W`, a set of SLOT INDICES, and slot indices are assigned by
 *     `vm_count_slots`' own walk over the emitter's own rung decisions. They
 *     do not exist outside `emit_vm.c` and cannot be predicted from here
 *     without a second slot census — which `src/gen/NOTES.md` names as the
 *     standing hazard for exactly this family.
 *
 * What this file DOES own is the GRAPH `W`'s fixpoint iterates over, and
 * it exports it (`pcrec_callgraph_ntargets`, `_target`, `_body`, `_callees`
 * and friends, core/internal.h) rather than letting the emitter re-derive
 * "which groups are called and what does each one reach" — that half
 * genuinely is one mechanism with three consumers. It also owns the group
 * table (`pcrec_group_table`, `_root`, `_count`), read by the lookbehind
 * judging walk and the lookbehind width entries (src/opt/mrl.c). */

#include <stdlib.h>
#include <string.h>

#include "core/internal.h"

/* Every distinct group number some `A_CALL` in this tree names, ascending, and
 * for each of them the region root, the targets its body calls and their
 * condensation. `0` is a legal member and means THE ROOT (design §2.4:
 * `(?R)` re-runs the whole pattern, ANCHORS INCLUDED). */
struct CallGraph {
    int          ntarget;
    int         *target;      /* ascending, may begin with 0 */
    const Ast  **body;        /* body[i] is target[i]'s region root */
    /* THE DIRECT EDGES, as rows: `edst[eoff[i] .. eoff[i+1])` are the targets
     * region i's body names, ascending, and `emul[]` beside each is how many
     * `A_CALL` nodes name it there (§6.3's size budget is about COPIES, and a
     * region that calls one callee four times costs four expansions). Rows and
     * not a targets-squared matrix: nothing bounds the target count, and a
     * chain of n calls has n edges (K151, K164). */
    int         *eoff, *edst, *emul;
    /* THE CONDENSATION: every target index component by component, CALLEES
     * FIRST, a target's largest callee last (`cg_order`), and `cyc[i]`: is
     * target i in a cycle. Whatever needs a callee settled before its caller
     * walks `order[]` once. */
    int         *order;
    int         *comp;        /* i's component */
    const int   *coff;        /* component c: order[coff[c] .. coff[c + 1]) */
    bool        *cyc;
    /* [DD-14 wave G] `splice[i]`: may every call site naming target i be
     * emitted INLINE (design §6.3)? The decision is PER TARGET rather than
     * per site, which is a choice and not a forced one — see `cg_eligibility`.
     * `exp[i]` is the expansion that decision was made on, in AST nodes. */
    bool        *splice;
    long long   *exp;
    /* [VLOOKBEHIND] stage 2 (vlookbehind.md §6.2.1, r127 COST-4(d)): group
     * number -> target index (-1 for a group no call names), built ONCE in
     * O(G), so `cg_index` and the exported `pcrec_callgraph_index` (five
     * call sites in src/gen/emit_vm.c) are O(1) rather than a scan. */
    int          ncap;
    int         *gidx;
    /* The `A_CALL` SITES grouped by target index: `sites[soff[i] ..
     * soff[i+1])` are the nodes naming target i. The opaque columns publish
     * a row by writing its own sites when its value changes (r124
     * COMPLEXITY-2), never by a whole-tree visit per round. */
    Ast        **sites;
    int         *soff;
};

/* ---- the whole-tree collection walks ------------------------------------
 *
 * All of them run through `pcrec_ast_visit` (core/internal.h) — the generic
 * pre-order walk this file's `cg_walk` and postresolve.c's `pr_walk` used to
 * duplicate byte for byte, merged at [L1-X2] (2026-09-17 code review): both
 * follow identical edges, where `revdet.c`/`possessify.c`/`select_engine.c`/
 * `altcls.c` each keep their OWN descent because theirs genuinely differ
 * (rebuild, thread FOLLOW, reverse). It is ITERATIVE on `A_CAT`/`A_ALT`
 * spines (D10/DD-10/K20) and does NOT follow `u.call.body` — design §4.4's
 * rule, and here it is not merely redundant but load-bearing, because these
 * walks run BEFORE the bind and `.body` is NULL. */

/* Pass 1: how many `A_CALL` nodes, how many name each group, and how many
 * lookbehinds wait for the deferred pass ([VLOOKBEHIND] stage 2: the early
 * return is "no call AND no deferred lookbehind"). */
typedef struct { int ncap; int *ncallg; int ncall; int npend; } CgScan;

/* pcrec_ast_visit callback, pass 1: counts A_CALL nodes per named target and
 * the lookbehinds `pcrec_lookaround_width_pending` reports. */
static void cg_scan(void *ud, const Ast *a)
{
    CgScan *s = ud;
    if (pcrec_lookaround_width_pending(a)) s->npend++;
    if (a->k != A_CALL) return;
    s->ncall++;
    int t = a->u.call.target;
    if (t >= 0 && t <= s->ncap) s->ncallg[t]++;
}

/* Pass 2: the region root for each group number. `group_root[0]` is the AST
 * ROOT and every other is the `A_CAP` whose `u.cap.no` matches.
 *
 * THE `A_CAP` ITSELF IS THE REGION, not its child, and the difference is
 * MEASURED (§5.3, `out/captures.txt` C3): `^((a)(?1)?(b))$` on "aabb" answers
 * g1 = (0,4), which requires the recursive call to have OVERWRITTEN group 1's
 * start with 1 and the return to have put 0 back. A region rooted at the
 * capture node's CHILD would write no group-1 slot at all and the restore set
 * would have nothing to restore — the design's own first draft, which its
 * prototype refuted at `g1 = (1,4)`: a wrong span on a correct match, which no
 * `m`/`n` expectation catches and only a `g` line does. */
typedef struct { int ncap; const Ast **root; } CgRoots;

/* pcrec_ast_visit callback, pass 2: records the FIRST A_CAP (or the AST root
 * for group 0) whose group number is `g` as that group's region root -- the
 * A_CAP node itself is the region, not its child, per the comment above's
 * measured C3 cell. */
static void cg_roots(void *ud, const Ast *a)
{
    CgRoots *r = ud;
    if (a->k != A_CAP) return;
    int g = a->u.cap.no;
    /* FIRST occurrence wins. A group number occurs once in a well-formed
     * tree; the guard is here because `--no-captures` deletes wrappers and a
     * future branch-reset construct would legitimately reuse a number, and a
     * silent second binding is the shape §4.4c's "two programs for one group"
     * warns about. */
    if (g > 0 && g <= r->ncap && !r->root[g]) r->root[g] = a;
}

/* Pass 3, per region: which targets does THIS subtree call. */
typedef struct {
    const struct CallGraph *cg;
    int  *cnt;      /* [ntarget]: calls naming each target */
    int  *seen;     /* the targets with a nonzero `cnt`, or NULL: not wanted */
    int   nseen;
} CgEdges;

/* Index of target `t` in `cg->target[]`, or -1: one read of the group ->
 * index array. */
static int cg_index(const struct CallGraph *cg, int t)
{
    return (t >= 0 && t <= cg->ncap) ? cg->gidx[t] : -1;
}

/* pcrec_ast_visit callback, pass 3: for the region being walked, marks and
 * counts every A_CALL whose target is one of `cg`'s targets. */
static void cg_edges(void *ud, const Ast *a)
{
    CgEdges *e = ud;
    if (a->k != A_CALL) return;
    int i = cg_index(e->cg, a->u.call.target);
    if (i < 0) return;
    if (e->seen && !e->cnt[i]) e->seen[e->nseen++] = i;
    e->cnt[i]++;
}

/* [DD-14 wave G] AST NODES IN A REGION, for §6.3's size budget. Counts what
 * `pcrec_ast_visit` visits, which is exactly the subtree the emitter will
 * walk for this region and STOPS AT `A_CALL` — a nested call's own expansion
 * is added
 * by `cg_eligibility`'s recurrence, not by this walk, because following
 * `.body` here is design §4.4's non-terminating descent. */
static void cg_count(void *ud, const Ast *a)
{
    (void)a;
    ++*(long long *)ud;
}

/* ---- the bind ----------------------------------------------------------- */

typedef struct { Ctx *cx; const Ast **root; int ncap; } CgBind;

/* pcrec_ast_visit callback: resolves each A_CALL's `.body` to its target's
 * region root (asserting rather than silently emitting nothing, since a NULL
 * body here is always a miscompile upstream) and sets `.link` to CALL_LINKAGE
 * for every site -- wave G's splice pass replaces the eligible ones later; the
 * arena's own zero value is CALL_SPLICE, the unsound default for a recursive
 * call, so every site must be set explicitly here. */
static void cg_bind(void *ud, const Ast *a)
{
    CgBind *b = ud;
    if (a->k != A_CALL) return;
    Ast *n = (Ast *)a;          /* the tree is this compile's own arena */
    int t = n->u.call.target;
    const Ast *body = (t == 0) ? b->root[0]
                    : (t > 0 && t <= b->ncap) ? b->root[t] : NULL;
    if (!body)
        /* UNREACHABLE, and loud rather than silent because the two ways to get
         * here are both miscompiles: a target the resolver accepted whose
         * `A_CAP` a later pass DELETED (design §4.3's marking is what stops
         * `--no-captures` doing exactly that), or a target the resolver never
         * filled in. A NULL `.body` would emit a callee region for nothing. */
        pcrec_ctx_fail(b->cx, 0, "internal error: subroutine call to group %d has no "
                           "body in the final tree", t);
    n->u.call.body = body;
    /* §6.3: WAVE B+C SHIPS THE CALL LINKAGE FOR EVERY SITE. It is one path, it
     * is correct for every shape including recursion, and it is what the four
     * gating questions are about; wave G replaces the ELIGIBLE sites with a
     * splice (implement-then-replace, which is not a parallel mechanism — the
     * splice consumes the same callee contract §5.4 and the same `W` §5.3 and
     * differs only in how control reaches the body). Set for EVERY node here
     * because the arena zeroes to `CALL_SPLICE`, which is the wrong default in
     * the UNSOUND direction: a spliced recursive call is an infinite emitter. */
    n->u.call.link = CALL_LINKAGE;
}

/* ---- the columns: ONE loop function ([VLOOKBEHIND] stage 2) -------------
 *
 * Every column of the group table is "what is group g's X, where X composes
 * through g's body and an edge to h reads h's X" (vlookbehind.md §6.2.1, the
 * family it joins). One loop fills one column over its rows: the OPAQUE
 * columns `minw` (bytes, design §4.4b) and `cwmax` ([DD-14.LB], characters)
 * over the call targets, with calls as edges and the value PUBLISHED onto
 * each `A_CALL` site for the global readers; and the FOLLOWED column
 * `lo`/`hi`/`hs` over the rows a deferred lookbehind's width path reaches,
 * with references and calls as edges and the value published nowhere (its
 * one reader takes the table as a parameter). The `cwmin` fixpoint that sat
 * beside them is RETIRED: its only reader moved to the table's `lo`.
 *
 * THE EVALUATION ORDER IS THE SCC CONDENSATION, in reverse topological order
 * (Tarjan, iterative): a TRIVIAL component (one row, no edge to itself) is
 * evaluated ONCE, reading only rows already settled, so a DAG of rows
 * settles in one pass. A NONTRIVIAL component:
 *   - of an OPAQUE column iterates inside itself only, Gauss-Seidel (a row
 *     reads what this round already wrote), a round after the first over the
 *     rows a change reached only, until no row waits (`cg_iterate`);
 *   - of the FOLLOWED column is SATURATED, not iterated (r127 COST-1/2):
 *     every row keeps the top (`hs = hi = UNBOUNDED`, `lo` at its start),
 *     because such a pattern is REFUSED and the only value any verdict reads
 *     there, `hs`, is UNBOUNDED, its exact fixpoint (§6.2.1, "Why
 *     saturating a followed component is exact"). THAT ARGUMENT HAS TWO
 *     DEPENDENCIES, and this file is one of their readers: (D1) every edge
 *     of the followed column is an edge of the judging walk
 *     (src/parse/mod_lookaround.c, `lj_walk`) — `cg_wedges` below must
 *     follow no edge the walk does not; (D2) every row lies in the edge
 *     closure of some deferred lookbehind's body, and the walk judges every
 *     deferred lookbehind. A change that breaks either breaks the shortcut.
 *
 * TERMINATION AND THE ROUND BOUND, PER COLUMN, and which way a truncation
 * errs. Every recurrence is a sum, a max, a min, a product by a non-negative
 * count or a constant — a superior-function system in Knuth's sense — and
 * every column DESCENDS from its top (`minw`, `lo` from `PCREC_MINW_MAX`;
 * `cwmax`, `hi`, `hs` from `PCREC_W_UNBOUNDED`), so each round settles at
 * least one more row of the component and |S| rounds suffice; a change at
 * round |S| + 1 is an internal error. A round after the first evaluates only
 * the rows that read a value the round before it changed (`cg_iterate`): any
 * other row would answer what it answered. A loop stopped early leaves values
 * ABOVE the fixpoint. For a MAXIMUM (`cwmax`, `hi`, `hs`) that is an
 * over-estimate and SAFE; for a MINIMUM (`minw`, `lo`) it is UNSAFE — an
 * over-estimated `minw` on an `A_CALL` can make a min-length reader reject a
 * matching subject — so the internal error is a correctness guard for
 * `minw`, not a nicety. (A row whose value falls many times is still
 * evaluated each time, its whole body: K164's rest, whose fix shape is
 * Knuth's generalisation of Dijkstra over the bodies' nodes, O(E log V).) The
 * order of the evaluations decides how many there are, never the values: every
 * value stays between the greatest fixpoint and its top, and the loop ends
 * only where no row would change.
 *
 * `minw`'s two specification cells (design §4.4b, `tests/recursion/mrl.rxt`):
 * `^(?(DEFINE)(?<g>(?&h)b)(?<h>x|(?&g)))(?&g)$` MATCHES "xb".."xbbbb" (g has
 * no non-recursive branch, so a "least fixpoint over the non-recursive
 * branches" gloss answers infinity and the MRL prune turns every row into
 * NOMATCH), while `^(?(DEFINE)(?<g>a(?&g)b))(?&g)$` matches nothing, where
 * infinity IS the fixpoint. Infinity must be REACHABLE and must not be
 * reached by an approximation; `minw == infinity` is a legal compile.
 *
 * `cwmax`: A TARGET IN A CYCLE IS A FIXED POINT AT UNBOUNDED, WITH NO CYCLE
 * TEST. `pcrec_sat_add` saturates, so a body that calls back into its own
 * SCC reads its top, computes `k + UNBOUNDED == UNBOUNDED` and never leaves
 * it; a target that merely REACHES a cycle saturates the same way. The
 * same holds for the followed column, which is why saturating it is its
 * fixpoint. */

typedef struct CgLoop CgLoop;
struct CgLoop {
    Ctx        *cx;
    int         nrow;
    const int  *eoff, *edst;    /* CSR edges, row -> row */
    const int  *comp, *coff;    /* the condensation (`cg_condense`) */
    int         ncomp;
    bool        saturate;       /* the followed column: no in-component rounds */
    /* `cg_iterate`'s, built at the first component it settles: row -> its
     * component, and CSR callers, row -> the rows that read it. */
    const int  *cid, *roff, *rsrc;
    bool       *queued;         /* row -> it waits in one of `cg_iterate`'s heaps */
    int        *place;          /* row -> its place in its component */
    /* Evaluates row r from the rows its recurrence reads; returns true when
     * its value DESCENDED (a change). */
    bool      (*eval)(CgLoop *l, int r);
    /* Puts row r at its column's top (and publishes it): the start of a
     * nontrivial opaque component, or the followed column's saturation. */
    void      (*top)(CgLoop *l, int r);
    const char *what;           /* the column's name, for the internal error */
    void       *ud;
};

/* Is the one-row component `r` its own successor (a self-edge)? */
static bool cg_self_edge(const CgLoop *l, int r)
{
    for (int e = l->eoff[r]; e < l->eoff[r + 1]; e++)
        if (l->edst[e] == r) return true;
    return false;
}

/* Fills `l`'s condensation from its edges. */
static void cg_condense(CgLoop *l)
{
    const size_t nz = (size_t)l->nrow + 1;
    int *comp = pcrec_arena_alloc(&l->cx->arena, nz * sizeof *comp);
    int *coff = pcrec_arena_alloc(&l->cx->arena, (nz + 1) * sizeof *coff);
    l->ncomp = pcrec_scc(l->cx, l->nrow, l->eoff, l->edst, comp, coff);
    l->comp = comp;
    l->coff = coff;
}

/* Fills `l`'s component numbers and caller lists from its edges. */
static void cg_callers(CgLoop *l)
{
    const size_t nz = (size_t)l->nrow + 1;
    int *cid = pcrec_arena_alloc(&l->cx->arena, nz * sizeof *cid);
    int *roff = pcrec_arena_alloc(&l->cx->arena, (nz + 1) * sizeof *roff);
    int *rsrc = pcrec_arena_alloc(&l->cx->arena, ((size_t)l->eoff[l->nrow] + 1) * sizeof *rsrc);
    for (int c = 0; c < l->ncomp; c++)
        for (int k = l->coff[c]; k < l->coff[c + 1]; k++) cid[l->comp[k]] = c;
    /* `roff[d + 1]` is where row d's list is filled to; it ends as the
     * list's end */
    for (int e = 0; e < l->eoff[l->nrow]; e++) roff[l->edst[e] + 2]++;
    for (int r = 0; r < l->nrow; r++) roff[r + 1] += roff[r];
    for (int r = 0; r < l->nrow; r++)
        for (int e = l->eoff[r]; e < l->eoff[r + 1]; e++) rsrc[roff[l->edst[e] + 1]++] = r;
    l->cid = cid;
    l->roff = roff;
    l->rsrc = rsrc;
}

/* A heap of row places, the lowest first: `h[0..*n)`. */
static void cg_put(int *h, int *n, int v)
{
    int i = (*n)++;
    for (; i && h[(i - 1) / 2] > v; i = (i - 1) / 2) h[i] = h[(i - 1) / 2];
    h[i] = v;
}

static int cg_take(int *h, int *n)
{
    const int first = h[0], v = h[--*n];
    int i = 0;
    for (int c; (c = 2 * i + 1) < *n; i = c) {
        if (c + 1 < *n && h[c + 1] < h[c]) c++;
        if (h[c] >= v) break;
        h[i] = h[c];
    }
    h[i] = v;
    return first;
}

/* Settles one nontrivial opaque component, its rows at their tops. A round
 * evaluates its rows in the component's order: the first round every row, a
 * later one the rows that read a value changed since they were last evaluated.
 * A row that a change reaches and that is still ahead joins the same round; one
 * already passed waits for the next. (The order matters: rows taken in the
 * order they were reached meet a ladder's short dear path before its long cheap
 * one, and evaluate each row once a rung.) Returns the number of evaluations. */
static long long cg_iterate(CgLoop *l, const int *row, int size)
{
    if (!l->cid) cg_callers(l);
    long long evals = 0;
    int *now = pcrec_arena_alloc(&l->cx->arena, (size_t)size * sizeof *now), nnow = 0;
    int *next = pcrec_arena_alloc(&l->cx->arena, (size_t)size * sizeof *next), nnext = 0;
    if (!l->queued) {
        l->queued = pcrec_arena_alloc(&l->cx->arena, (size_t)l->nrow);
        l->place = pcrec_arena_alloc(&l->cx->arena, (size_t)l->nrow * sizeof *l->place);
    }
    for (int k = 0; k < size; k++) {
        l->place[row[k]] = k;
        l->queued[row[k]] = true;
        cg_put(now, &nnow, k);
    }
    for (int round = 0; nnow; round++) {
        while (nnow) {
            const int at = cg_take(now, &nnow), r = row[at];
            l->queued[r] = false;
            evals++;
            if (!l->eval(l, r)) continue;
            if (round == size)
                pcrec_ctx_fail(l->cx, 0, "internal error: the subroutine %s fixpoint "
                               "did not settle in %d rounds", l->what, size);
            for (int k = l->roff[r]; k < l->roff[r + 1]; k++) {
                const int p = l->rsrc[k];
                if (l->cid[p] != l->cid[r] || l->queued[p]) continue;
                l->queued[p] = true;
                if (l->place[p] > at) cg_put(now, &nnow, l->place[p]);
                else cg_put(next, &nnext, l->place[p]);
            }
        }
        int *const t = now;
        now = next;
        next = t;
        nnow = nnext;
        nnext = 0;
    }
    return evals;
}

/* THE ONE LOOP: fills `l`'s column component by component in reverse
 * topological order — a trivial component evaluated once, a nontrivial one
 * saturated (the followed column) or iterated until no row changes (the
 * opaque columns, `cg_iterate`). The header above carries the order,
 * the round bound and the saturation argument. */
static void cg_loop(CgLoop *l)
{
    const int *comp = l->comp, *coff = l->coff;
    int looped = 0;
    long long evals = 0;
    for (int c = 0; c < l->ncomp; c++) {
        const int b = coff[c], e = coff[c + 1], size = e - b;
        if (size == 1 && !cg_self_edge(l, comp[b])) {
            l->top(l, comp[b]);
            l->eval(l, comp[b]);
            continue;
        }
        for (int k = b; k < e; k++) l->top(l, comp[k]);
        if (l->saturate) continue;
        looped += size;
        evals += cg_iterate(l, comp + b, size);
    }
    if (looped) pcrec_walk_trace("cgwidth", looped, evals);
}

/* The opaque columns' state: the graph, the column's values by target index,
 * and which column. */
typedef struct {
    const struct CallGraph *cg;
    long long *val;
    bool       is_minw;
} CgOpaque;

/* Publishes target `i`'s value onto its own `A_CALL` sites. `minw` with the
 * call's NULLABILITY read off it: [K69] `nonnullable` IS `minw != 0`, AND
 * THAT IS THE LEAST FIXPOINT — a callee's language is the least fixpoint of
 * its equations, and `minw`'s iteration from infinity down computes exactly
 * its least width, so "the empty string is in it" is `minw == 0` (the
 * emitter's old fixpoint iterated "nullable" UP, the GREATEST one, and gave
 * `(a|(?1))*` a guard it never needed). `cwmax` with `cwmax_known`, which is
 * published with it and only here: it is what makes `pcrec_cwmax`'s arm
 * answer the sound `PCREC_W_UNBOUNDED` before this pass has run. */
static void cg_publish(const CgOpaque *o, int i)
{
    const struct CallGraph *cg = o->cg;
    for (int k = cg->soff[i]; k < cg->soff[i + 1]; k++) {
        Ast *n = cg->sites[k];
        if (o->is_minw) {
            n->u.call.minw = o->val[i];
            n->u.call.nonnullable = o->val[i] != 0;
        } else {
            n->u.call.cwmax = o->val[i];
            n->u.call.cwmax_known = true;
        }
    }
}

/* CgLoop eval for an opaque column: target `i`'s body through the global
 * recurrence (`pcrec_minw` or `pcrec_cwmax`, which read the callees'
 * published values), published on a descent. */
static bool cg_opaque_eval(CgLoop *l, int i)
{
    CgOpaque *o = l->ud;
    const Ast *body = o->cg->body[i];
    const long long nv = o->is_minw ? pcrec_minw(body) : pcrec_cwmax(body);
    if (nv >= o->val[i]) return false;
    o->val[i] = nv;
    cg_publish(o, i);
    return true;
}

/* CgLoop top for an opaque column: the column's start value, published. */
static void cg_opaque_top(CgLoop *l, int i)
{
    CgOpaque *o = l->ud;
    o->val[i] = o->is_minw ? PCREC_MINW_MAX : PCREC_W_UNBOUNDED;
    cg_publish(o, i);
}

/* ---- the followed column: the width path's edges and rows ----------------
 *
 * THE EDGE WALK (K127's `cg_length_calls`, widened; §6.2.1 "Edges"): from a
 * subtree, every group a reference or a call on the WIDTH PATH names. The
 * edge step reads the kind row's READS column (`pcrec_ast_row(a).reads`,
 * register row 5): `KREADS_REFS` (`u.bref.refs`) and `KREADS_TARGET`
 * (`u.call.target`) are edges; `KREADS_ALL` (a callout reads every group,
 * but its WIDTH is its TEXT column, not theirs) and `KREADS_NONE` are not.
 * NOT followed: a lookaround body (a lookahead contributes 0; a nested
 * lookbehind is its own row source and is met by the judging walk, which
 * follows its edges on top — dependency D1 runs that way only), and a
 * repeat of maximum 0, a DEFINITION-ONLY node included: its width is 0 in
 * every column, whatever its body reads (the owner's ruling 2026-12-02,
 * "zero-count-accept: width"), so an edge under it reaches no value. Not
 * following it is also what keeps a cycle closed only under `{0}`
 * (`(a(?1){0})`) out of the condensation, so the saturation shortcut stays
 * exact: every cycle left passes through a count of at least 1. Recursion
 * is per spine ELEMENT, bounded by paren nesting (K20). */
/* A name's member list, shared by its references: one NODE of the followed
 * column's graph, so that n rows that refer to a name of m groups take n + m
 * edges and not n * m (K223). */
typedef struct { const int *refs; int nrefs, row; } CgList;
typedef struct {
    Ctx  *cx;
    int  *v;            /* the nodes met, in order: a group number, or
                         * -1 - i for list i */
    int   n, cap;
    PcrecKeyMap lists;  /* a shared member list -> 1 + its index in `list` */
    CgList *list;
    int   nlist, listcap;
} CgW;

/* Appends group `g` to `w`, growing in the arena. */
static void cg_w_push(CgW *w, int g)
{
    if (w->n == w->cap) {
        int nc = w->cap ? 2 * w->cap : 8;
        int *nv = pcrec_arena_alloc(&w->cx->arena, (size_t)nc * sizeof *nv);
        if (w->n) memcpy(nv, w->v, (size_t)w->n * sizeof *nv);
        w->v = nv;
        w->cap = nc;
    }
    w->v[w->n++] = g;
}

/* The index of the member list `refs[0..n)` in `w`, adding it when new. */
static int cg_w_list(CgW *w, const int *refs, int n)
{
    void **c = pcrec_keymap_at(&w->cx->arena, &w->lists, (uintptr_t)refs);
    if (*c) return (int)(uintptr_t)*c - 1;
    if (w->nlist == w->listcap) {
        int nc = w->listcap ? 2 * w->listcap : 8;
        CgList *nv = pcrec_arena_alloc(&w->cx->arena, (size_t)nc * sizeof *nv);
        if (w->nlist) memcpy(nv, w->list, (size_t)w->nlist * sizeof *nv);
        w->list = nv;
        w->listcap = nc;
    }
    w->list[w->nlist] = (CgList){ refs, n, -1 };
    *c = (void *)((uintptr_t)w->nlist + 1);
    return w->nlist++;
}

/* Collects into `w` every edge on the width path of `a` (the block above). */
static void cg_wedges(const Ast *a, CgW *w)
{
    for (;;) {
        switch (a->k) {
        case A_BREF: case A_CALL: case A_CALLOUT: case A_VAR:
        case A_CLASS: case A_EMPTY: case A_EOL:
        case A_CTX: case A_GSTART: case A_KRESET:
            switch (pcrec_ast_row(a).reads) {
            case KREADS_REFS:
                if (a->u.bref.nrefs > 1)     /* a name's references share its list */
                    cg_w_push(w, -1 - cg_w_list(w, a->u.bref.refs, a->u.bref.nrefs));
                else if (a->u.bref.nrefs == 1)
                    cg_w_push(w, a->u.bref.refs[0]);
                break;
            case KREADS_TARGET:
                cg_w_push(w, a->u.call.target);
                break;
            case KREADS_ALL:
            case KREADS_NONE:
                break;
            }
            return;
        case A_LOOK:
            return;
        case A_REP:
            if (a->u.rep.rmax == 0) return;
            a = a->l;
            continue;
        case A_CAP: case A_ATOMIC: case A_WCLASS:
            a = a->l;
            continue;
        case A_CAT: case A_ALT: {
            const AKind k = a->k;
            const Ast *t = a;
            for (; t->k == k; t = t->l) cg_wedges(t->r, w);
            a = t;
            continue;
        }
        case A_BOOL:
            PCREC_FILTER_EACH(f, a) cg_wedges(f->body, w);
            a = a->l;
            continue;
        }
        /* No `default:` — coding_guide §1.3. */
        return;
    }
}

/* The source scan: every deferred lookbehind's body contributes its edges
 * (the closure's start). */
typedef struct { CgW *w; } CgSrc;

/* pcrec_ast_visit callback: a pending lookbehind's body's width-path edges. */
static void cg_src(void *ud, const Ast *a)
{
    CgSrc *s = ud;
    if (pcrec_lookaround_width_pending(a)) cg_wedges(a->l, s->w);
}

/* The followed column's state. */
typedef struct {
    PcrecGroupTab *tab;
    const int     *grp;     /* row -> group number; negative for a list's row */
    const Ast     *root;    /* the tree, group 0's region */
} CgFollow;

/* The body whose width is group `g`'s: the region root's CHILD for a group
 * (so the evaluation does not read the row it is filling through the
 * `A_CAP` shortcut, src/opt/mrl.c `wm_cap_row`), the tree for group 0. */
static const Ast *cg_row_body(const CgFollow *f, int g)
{
    return g == 0 ? f->root : f->tab->root[g]->l;
}

/* CgLoop eval for the followed column: the lookbehind entries over the row's
 * body, reading settled rows through the table. A trivial component only. */
static bool cg_follow_eval(CgLoop *l, int r)
{
    CgFollow *f = l->ud;
    PcrecGroupTab *t = f->tab;
    const int g = f->grp[r];
    if (g < 0) return false;    /* a list has no value of its own */
    const Ast *b = cg_row_body(f, g);
    t->lo[g] = pcrec_lbw_lo(b, t);
    t->hi[g] = pcrec_lbw_hi(b, t);
    t->hs[g] = pcrec_lbw_hs(b, t);
    t->settled[g] = 1;
    return false;
}

/* CgLoop top for the followed column: the SATURATION (or a trivial row's
 * start, overwritten by its one evaluation). */
static void cg_follow_top(CgLoop *l, int r)
{
    CgFollow *f = l->ud;
    PcrecGroupTab *t = f->tab;
    const int g = f->grp[r];
    if (g < 0) return;
    t->lo[g] = PCREC_MINW_MAX;
    t->hi[g] = PCREC_W_UNBOUNDED;
    t->hs[g] = PCREC_W_UNBOUNDED;
    t->settled[g] = 1;
}

/* The row of node `h` (a group number, or a list's negative marker), queued
 * in `node` when first met; -1 for a group out of range. */
static int cg_follow_row(CgW *w, CgW *node, int *rid, int ncap, int h)
{
    if (h > ncap) return -1;
    int *row = h < 0 ? &w->list[-1 - h].row : &rid[h];
    if (*row < 0) { *row = node->n; cg_w_push(node, h); }
    return *row;
}

/* THE FOLLOWED COLUMN (§6.2.1): the rows are the closure of the width-path
 * edges from every deferred lookbehind's body, built by a FIFO worklist (a
 * row is queued when first met and its region's edges read once, O(rows +
 * edges + sum of regions), r124 COMPLEXITY-6), then one `cg_loop` with the
 * saturation shortcut. Built ONCE per compile, shared by every lookbehind. */
static void cg_follow(Ctx *cx, PcrecGroupTab *tab, Ast *root)
{
    const int ncap = tab->ncap;
    const size_t gz = (size_t)ncap + 1;
    int *rid = pcrec_arena_alloc(&cx->arena, gz * sizeof *rid);
    for (int g = 0; g <= ncap; g++) rid[g] = -1;

    CgW ed = { .cx = cx };
    { CgSrc s = { &ed }; pcrec_ast_visit(root, cg_src, &s); }

    /* Row -> node, and each row's first edge; both grow with the rows. */
    CgW node = { .cx = cx }, eoff = { .cx = cx };
    /* Queue the sources' targets. */
    for (int k = 0; k < ed.n; k++) cg_follow_row(&ed, &node, rid, ncap, ed.v[k]);
    ed.n = 0;
    /* The worklist: row r's edges are read when r is popped; `eoff` is
     * filled in pop order, which is row order (FIFO). */
    for (int r = 0; r < node.n; r++) {
        const int g = node.v[r];
        if (g > 0 && !tab->root[g])
            pcrec_ctx_fail(cx, 0, "internal error: a lookbehind's length reaches "
                            "group %d, which has no region in the final tree", g);
        cg_w_push(&eoff, ed.n);
        const int from = ed.n;
        if (g >= 0)
            cg_wedges(g == 0 ? root : tab->root[g], &ed);
        else
            for (int i = 0; i < ed.list[-1 - g].nrefs; i++)
                cg_w_push(&ed, ed.list[-1 - g].refs[i]);
        for (int k = from; k < ed.n; k++) {
            const int h = cg_follow_row(&ed, &node, rid, ncap, ed.v[k]);
            ed.v[k] = h < 0 ? r : h;                           /* unreachable */
        }
    }
    const int nrow = node.n;
    const int *grp = node.v;
    cg_w_push(&eoff, ed.n);
    if (nrow) pcrec_walk_trace("lbedges", nrow, ed.n);
    for (int r = 0; r < nrow; r++)
        if (grp[r] >= 0) tab->row[grp[r]] = 1;

    CgFollow f = { tab, grp, root };
    CgLoop l = { .cx = cx, .nrow = nrow, .eoff = eoff.v, .edst = ed.v,
                 .saturate = true, .eval = cg_follow_eval, .top = cg_follow_top,
                 .what = "lookbehind-width", .ud = &f };
    cg_condense(&l);
    cg_loop(&l);
    if (tab->bref_memo->probes)
        pcrec_walk_trace("lbreads", nrow, tab->bref_memo->probes);
}

/* ---- [DD-14 wave G] SPLICE ELIGIBILITY (design §6.3) ---------------------
 *
 * §6.3's ruling, as landed: **a call site takes the CALL linkage into one
 * shared emitted region EXCEPT where the callee is not in a cycle AND the
 * spliced expansion fits a size budget, in which case it SPLICES** — the
 * callee's body emitted INLINE at the site, with its OWN exit. The lexical
 * occurrence of a called group is emitted EXACTLY AS IT IS TODAY either way;
 * wave G may share the BODY and never the EXIT (§3.5, S-SR18), so nothing
 * here reuses a lexical label.
 *
 * IT IS `implement-then-replace`, NOT A PARALLEL MECHANISM. The spliced site
 * consumes the SAME callee contract (§5.4) and the SAME `W` (§5.3) as the
 * linked one and differs only in how control reaches the body — which is what
 * makes §9.2's `A == B` control (`-fno-splice-calls`) a real differential
 * rather than two programs that happen to agree.
 *
 * ================================================================
 * CONDITION 1: NOT IN A CYCLE, AND IT IS ONE ARRAY LOOKUP
 * ================================================================
 *
 * `cyc[i]`, read off the condensation (`cg_condense`). A recursive
 * callee has no finite inlining, so a spliced one is an infinite emitter —
 * which is why `Ast.u.call.link`'s arena zero (`CALL_SPLICE`) is the WRONG
 * default and `cg_bind` sets `CALL_LINKAGE` on every node before this runs.
 * This function only ever UPGRADES, so a target this test declines cannot
 * reach the emitter as a splice by any path.
 *
 * Condition 2 of §6.3 — "the callee's target is statically resolved" — is
 * free (§4.2 resolves every call at end of parse or refuses the pattern) and
 * is not written as code here; it is listed in the design to make the shape
 * explicit for `[DD-11]`.
 *
 * ================================================================
 * CONDITION 3: THE SIZE BUDGET, AND HOW IT COMPOSES FOR NESTED SPLICES
 * ================================================================
 *
 * The question the design leaves open is what a callee that itself calls a
 * spliceable callee costs, and the answer has to be the size it will REACH
 * rather than the size it is written as — otherwise a chain of ten callees
 * each "small" expands to a product nobody bounded. So:
 *
 *     exp(i) = nodes(body[i])
 *            + SUM over i's call edges x, to target j:
 *                                      emul[x] * (splice(j) ? exp(j) - 1 : 0)
 *     splice(i) = !cyc[i] && exp(i) <= PCREC_MAX_SPLICE_NODES
 *
 * `- 1` because the `A_CALL` node the expansion replaces is itself counted in
 * `nodes(body[i])`; `emul[x]` is how many sites the edge stands for. The
 * recurrence is WELL FOUNDED on the acyclic part: one pass in the
 * condensation's callees-first order settles every `j` before the `i` that
 * calls it. A cyclic target is skipped by that pass and keeps its start
 * value, `exp = PCREC_MINW_MAX` and `splice = false`.
 *
 * THE SATURATING ADD IS NOT DECORATION. `nodes` is bounded by the pattern
 * length but `emul[x]` multiplies, and a ten-deep chain of four-call
 * bodies reaches 4^10 before any budget test would have fired. The
 * accumulator saturates at the same ceiling a cyclic target starts at, so
 * "too big to count" and "cannot be counted" answer the budget test the same
 * way — which is the direction that DECLINES, and a declined site is correct.
 *
 * ================================================================
 * THE TOTAL, AND WHY IT IS DELIBERATELY THE CRUDER NUMBER
 * ================================================================
 *
 * The per-site budget bounds ONE expansion; nothing in it bounds a pattern
 * with three hundred sites each expanding to five hundred nodes. So a second
 * budget bounds the SUM of the added nodes, and eligible targets are dropped
 * — LARGEST CONTRIBUTION FIRST, ties by DESCENDING TARGET NUMBER so the rule
 * is deterministic and re-derivable from the artifact — until the total fits.
 *
 * IT COUNTS LEXICAL SITES, WHICH IS AN OVER-ESTIMATE WHEN A REGION IS NOT
 * EMITTED AND AN UNDER-ESTIMATE WHEN ONE IS, and it is stated rather than
 * fixed. The exact count is "how many copies of this site does the emitter
 * write", which depends on how many regions are emitted, which depends on
 * which sites splice — the very question being answered. A fixpoint over that
 * would be a second sizing mechanism (§4.4's "one mechanism" rule) for a
 * PERFORMANCE knob whose every outcome is correct, and PCREC_MAX_VM_NODES is
 * the hard backstop underneath it either way. What the approximation buys is
 * that the rule can be stated in one sentence and checked from the artifact's
 * own `<PREFIX>_VM_CALLS` stamp.
 *
 * DROPPING A TARGET ONLY EVER SHRINKS THE REAL TOTAL, so the eligibility of a
 * caller decided against the pre-drop `exp` is CONSERVATIVE — it may decline a
 * caller that would in fact have fit. That is the safe direction and it is not
 * re-run to a fixpoint, for the same reason.
 *
 * ================================================================
 * WHY THE DECISION IS PER TARGET AND NOT PER SITE
 * ================================================================
 *
 * A per-SITE rule could splice the first three calls to a big callee and link
 * the fourth, which is strictly more expressive. It is not taken, because the
 * artifact would then contain BOTH an inlined copy and a shared region for one
 * group, and "which linkage did this site take" would stop being answerable
 * from the pattern — every future reader of `<PREFIX>_VM_CALLS`, every
 * sabotage row over the splice, and §9.2's `A == B` control all read better
 * against a rule with one answer per callee. Per-site remains available and
 * costs nothing structural: `link` is already a per-NODE field. */

/* pcrec_ast_visit callback: upgrades a call's `.link` from CALL_LINKAGE to
 * CALL_SPLICE when its target was decided spliceable -- never the reverse, and
 * a target the graph does not carry keeps its linked default (an unknown
 * callee has no body to inline). */
static void cg_publish_link(void *ud, const Ast *a)
{
    const struct CallGraph *cg = ud;
    if (a->k != A_CALL) return;
    int i = cg_index(cg, a->u.call.target);
    /* ONLY EVER AN UPGRADE. `cg_bind` has already written `CALL_LINKAGE` on
     * every node, and a target the graph somehow does not carry keeps it —
     * the sound direction, since a splice of an unknown callee has no body to
     * inline. */
    if (i >= 0 && cg->splice[i]) ((Ast *)a)->u.call.link = CALL_SPLICE;

}

/* The ceiling `exp` saturates at, and the value a cyclic target starts at.
 * Well below LLONG_MAX so a sum of several of them cannot overflow, and far
 * above PCREC_MAX_SPLICE_NODES so it is never mistaken for a passing size.
 *
 * [PATFACTS] step 3.6 (R3, lane pf36): this USED TO be a second definition
 * of `PCREC_MINW_MAX` under a different name (`CG_EXP_INF ==
 * (long long)1 << 40 == PCREC_MINW_MAX`), and this file's own
 * `pcrec_cg_sat_add`/`pcrec_cg_sat_mul` were a second implementation of
 * src/opt/mrl.c's saturating add/multiply against it -- R3's own finding.
 * Both are retired here: this file now calls `pcrec_sat_add`/
 * `pcrec_sat_mul` (mrl.c) directly with `PCREC_MINW_MAX` as the ceiling,
 * which is the SAME NUMBER this macro named. See mrl.c's header comment
 * above those two functions for the redundant-guard proof this merge
 * relies on. */

/* One spliceable target's share of the total budget, and the order the budget
 * drops them in: largest first, ties by descending target index. */
typedef struct { unsigned long long c; int i; } CgContrib;

static int cg_contrib_cmp(const void *pa, const void *pb)
{
    const CgContrib *a = pa, *b = pb;
    if (a->c != b->c) return a->c < b->c ? 1 : -1;
    return a->i < b->i ? 1 : a->i > b->i ? -1 : 0;
}

/* Decides each target's linkage — CALL_SPLICE (an exact finite inlining) or
 * link — and fills `cg->exp` with the composed expansion size a splice
 * would cost. `-fno-splice-calls` denies every splice unconditionally and
 * FIRST, before any budget arithmetic runs, so the denied build is exactly
 * the pre-splice artifact (§9.2's control) rather than a differently-priced
 * fourth variant. Cyclic targets (`cyc[i]`) never
 * splice; the rest are evaluated once each, callees first. */
static void cg_eligibility(Ctx *cx, struct CallGraph *cg, Ast *root)
{
    const int n = cg->ntarget;
    const size_t nn = (size_t)n;

    cg->splice = pcrec_arena_alloc(&cx->arena, nn * sizeof *cg->splice);
    cg->exp    = pcrec_arena_alloc(&cx->arena, nn * sizeof *cg->exp);

    /* THE DENIAL IS TOTAL AND IS TAKEN FIRST (lib/pcrec.h's
     * PCREC_NO_SPLICE_CALLS): §9.2's control needs the LINKAGE-linked artifact
     * to be exactly the one wave B+C shipped, so the flag must not leave a
     * trace anywhere else — not in the budget arithmetic, not in a stamp
     * computed from it. Returning here is what makes the denied build the
     * control rather than a fourth variant of it. */
    for (int i = 0; i < n; i++) { cg->splice[i] = false; cg->exp[i] = PCREC_MINW_MAX; }
    if (pcrec_opt_has(cx->opt, PCREC_NO_SPLICE_CALLS)) return;

    /* THE DAG EVALUATION, one pass in the condensation's callees-first order:
     * every callee of an acyclic target is settled before it. A cyclic target
     * stays at INF and unspliced. */
    for (int k = 0; k < n; k++) {
        const int i = cg->order[k];
        if (cg->cyc[i]) continue;
        long long e = 0;
        pcrec_ast_visit(cg->body[i], cg_count, &e);
        for (int x = cg->eoff[i]; x < cg->eoff[i + 1]; x++) {
            const int j = cg->edst[x];
            if (cg->splice[j])
                e = pcrec_sat_add(e, pcrec_sat_mul(cg->emul[x], cg->exp[j] - 1,
                                                   PCREC_MINW_MAX), PCREC_MINW_MAX);
        }
        cg->exp[i]    = e;
        cg->splice[i] = e <= PCREC_MAX_SPLICE_NODES;
    }

    /* THE TOTAL. Lexical sites over the WHOLE tree — one walk, counted the way
     * the artifact's own stamp counts them. Every contribution is at most the
     * pattern's calls times PCREC_MAX_SPLICE_NODES, so the sum cannot wrap. */
    CgEdges lex = { cg, pcrec_arena_alloc(&cx->arena, nn * sizeof *lex.cnt), NULL, 0 };
    pcrec_ast_visit(root, cg_edges, &lex);
    CgContrib *con = pcrec_arena_alloc(&cx->arena, nn * sizeof *con);
    unsigned long long total = 0;
    size_t nc = 0;
    for (int i = 0; i < n; i++) {
        if (!cg->splice[i]) continue;
        con[nc].i = i;
        con[nc].c = (unsigned long long)lex.cnt[i] * (unsigned long long)(cg->exp[i] - 1);
        total += con[nc++].c;
    }
    if (total > PCREC_MAX_SPLICE_TOTAL) {
        /* Drop the largest contributor first; ties by descending target
         * number, so the rule is a function of the pattern and nothing else. */
        qsort(con, nc, sizeof *con, cg_contrib_cmp);
        for (size_t x = 0; total > PCREC_MAX_SPLICE_TOTAL; x++) {
            cg->splice[con[x].i] = false;
            total -= con[x].c;
        }
    }

    pcrec_ast_visit(root, cg_publish_link, cg);
}

/* [DD-13b.W1.3] see the call site in `pcrec_callgraph_build` for why this is
 * a separate walk and not a branch inside `cg_publish_link`. */
typedef struct { Ctx *cx; const struct CallGraph *cg; } CgDeliver;

/* pcrec_ast_visit callback: forces CALL_SPLICE onto every delivering A_CALL (a
 * call whose target the composer's export list actually delivers from),
 * refusing rather than silently downgrading when the callee cannot be spliced
 * -- naming which of the two causes applies (a recursive definition has no
 * finite inlining; a non-recursive one just missed this build's budget or was
 * denied by -fno-splice-calls). See the call site in pcrec_callgraph_build for
 * why this runs as its own separate walk. */
static void cg_force_deliver_splice(void *ud, const Ast *a)
{
    const CgDeliver *d = ud;
    if (a->k != A_CALL || !a->u.call.delivers) return;
    const int i = cg_index(d->cg, a->u.call.target);
    if (i < 0)
        pcrec_ctx_fail(d->cx, 0,
                 "internal error: a delivering call to group %d is not in the "
                 "call graph", a->u.call.target);
    /* A CALLEE THAT CANNOT BE SPLICED CANNOT BE DELIVERED FROM, and that is a
     * REFUSAL rather than a silent downgrade to a delivery that does not
     * happen. Two causes, and the message names which, because the two have
     * different answers: a CYCLE is a property of the definition (a spliced
     * recursive call is an infinite emitter), while the budget and the denial
     * flag are properties of this build. */
    if (a->u.call.link != CALL_SPLICE && !d->cg->splice[i]) {
        if (d->cg->cyc[i])
            pcrec_ctx_fail(d->cx, 0,
                     "a delivering call names a RECURSIVE definition (group "
                     "%d); delivery needs the callee inlined AT THE SITE so "
                     "the site can keep what it matched, and a recursive "
                     "callee has no finite inlining. Call it plainly, or "
                     "deliver from a non-recursive definition that wraps it",
                     a->u.call.target);
        pcrec_ctx_fail(d->cx, 0,
                 "a delivering call names a definition (group %d) this build "
                 "did not inline at the site, so there is nothing for the site "
                 "to keep: it exceeded the subroutine inlining budget, or "
                 "-fno-splice-calls denied it",
                 a->u.call.target);
    }
    ((Ast *)a)->u.call.link = CALL_SPLICE;
}

/* ---- WAVE A2's SECOND OBLIGATION, DISCHARGED BY MEASUREMENT --------------
 *
 * `mod_lookaround.c`'s `la_has_kreset` cannot see through a call: it runs
 * inside the PARSE HOOK, where it must, because that is the only place with a
 * pattern OFFSET to refuse at — and at that instant `u.call.body` is NULL and
 * a FORWARD call's target has not been parsed at all. Wave A2 recorded the
 * gap at the site and left this wave THREE answers: re-run the check after
 * resolution over the graph, refuse a call inside a lookaround body outright,
 * or MEASURE what 10.46 does with the combination.
 *
 * **THE THIRD ONE IS THE ANSWER, AND THE FIRST TWO ARE OVER-REJECTIONS.**
 * MEASURED on libpcre2 10.46 through the committed ctypes binding:
 *
 *     (?=(a\Kb))x                    REFUSED, error 199 — `\K` LEXICALLY
 *                                    inside the assertion, which is §2.7's
 *                                    rule and is unchanged
 *     (?=(?1))(a\Kb)      on "ab"    (1,2) g1=(0,2)   ACCEPTED
 *     (?=(?1))(a\Kb)      on "xab"   (2,3) g1=(1,3)
 *     (?=(?1))(a\Kb)c     on "abc"   (1,3) g1=(0,2)
 *     x(?=(?1))(a\Kb)     on "xab"   (2,3) g1=(1,3)
 *     (?!(?1))(a\Kb)c     on "abc"   NOMATCH
 *     ^(?:((?:a)\Kb)){0}(?=(?1))ab$  on "ab" (1,2)  — the ISOLATING cell,
 *                                    where the `\K` is reachable ONLY through
 *                                    the call inside the lookahead
 *
 * PCRE2's rule is LEXICAL. A `\K` reached THROUGH A CALL is not refused, and
 * an implementation that refused it would decline patterns 10.46 compiles.
 *
 * AND pcrec ALREADY REPRODUCES ALL SEVEN, which is what turns "do not refuse"
 * from a decision into a measurement: this lane built the check, measured the
 * oracle, then deleted the check and re-measured pcrec — 7 of 7 agreeing,
 * the isolating cell included. The reason is STRUCTURAL rather than lucky and
 * it is design §3.4(b)'s own: `W` excludes slots 0 and 1 BY CONSTRUCTION, so
 * a `\K` inside a callee survives the RETURN, and `vm_look`'s positive arm
 * restores the CURSOR from `SLOT_LOOK_POS` rather than slot 0, so it survives
 * the ASSERTION too. `\K` is a PATH FACT at both boundaries, which is exactly
 * what 10.46 measures it to be.
 *
 * SO THERE IS NO CHECK HERE, and this comment is what stands in its place —
 * because "no rule" is a CLAIM, and design §3.4(e2) makes the same point
 * about `\G`/`\A`/`\z` composing with a call: the absence of a rule is
 * something a panel should be able to check. The cells are in
 * `tests/recursion/kreset.rxt`. */

/* ------------------------------------------------------------------------- */

/* qsort order of two target indices. */
static int cg_int_cmp(const void *a, const void *b)
{
    const int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

/* Fills `cg`'s direct-edge rows (`eoff`/`edst`/`emul`): one walk per region,
 * each touching only the targets it names. */
static void cg_build_edges(Ctx *cx, struct CallGraph *cg)
{
    const size_t nn = (size_t)cg->ntarget;
    cg->eoff = pcrec_arena_alloc(&cx->arena, (nn + 1) * sizeof *cg->eoff);
    CgEdges e = { cg, pcrec_arena_alloc(&cx->arena, nn * sizeof *e.cnt),
                      pcrec_arena_alloc(&cx->arena, nn * sizeof *e.seen), 0 };
    CgW dst = { .cx = cx }, mul = { .cx = cx };
    for (int i = 0; i < cg->ntarget; i++) {
        cg->eoff[i] = dst.n;
        e.nseen = 0;
        pcrec_ast_visit(cg->body[i], cg_edges, &e);
        if (e.nseen) qsort(e.seen, (size_t)e.nseen, sizeof *e.seen, cg_int_cmp);
        for (int k = 0; k < e.nseen; k++) {
            cg_w_push(&dst, e.seen[k]);
            cg_w_push(&mul, e.cnt[e.seen[k]]);
            e.cnt[e.seen[k]] = 0;
        }
    }
    cg->eoff[cg->ntarget] = dst.n;
    cg->edst = dst.v;
    cg->emul = mul.v;
}

/* pcrec_ast_visit callback: files each `A_CALL` under its target's site
 * list (`fill` is each target's next free slot). */
typedef struct { struct CallGraph *cg; int *fill; } CgSites;

static void cg_sites(void *ud, const Ast *a)
{
    CgSites *s = ud;
    if (a->k != A_CALL) return;
    const int i = cg_index(s->cg, a->u.call.target);
    if (i >= 0) s->cg->sites[s->fill[i]++] = (Ast *)a;
}

/* One callee and the longest call chain below it, for sorting a row. */
typedef struct { int depth, i; } CgCallee;

/* qsort order: the shorter chain first, ties by target index. */
static int cg_callee_cmp(const void *pa, const void *pb)
{
    const CgCallee *a = pa, *b = pb;
    if (a->depth != b->depth) return a->depth < b->depth ? -1 : 1;
    return (a->i > b->i) - (a->i < b->i);
}

/* Fills `order`, `comp`, `coff` and `cyc`: callees first, and among a
 * target's callees the one with the longest call chain below it LAST.
 *
 * Any callees-first order gives right answers; this one is for the emitter's
 * closure walk (`vm_reach`), which goes on from the target it was asked just
 * before (K219): with a small helper between two links of a chain it walked
 * the whole chain again at every link. The chain's length stands for the size
 * of what a callee reaches, which has no known linear count; a cycle counts
 * all its targets.
 *
 * It is a second condensation, over the same calls with each row sorted
 * (target i is node i + 1) and a node 0 that calls every target: first those
 * that call nothing, so that one caller's own helper never comes between two
 * callers of a chain, then the rest from the callers' end, so that a target is
 * met through its callers. Linear but for the sort of the rows. */
static void cg_order(Ctx *cx, struct CallGraph *cg, const CgLoop *first)
{
    const int n = cg->ntarget, ne = cg->eoff[n];
    const size_t nn = (size_t)n;
    int *depth = pcrec_arena_alloc(&cx->arena, nn * sizeof *depth);
    memset(depth, 0, nn * sizeof *depth);
    for (int c = 0; c < first->ncomp; c++) {
        const int b = first->coff[c], e = first->coff[c + 1];
        int d = 0;      /* a callee in this same cycle still reads 0 */
        for (int k = b; k < e; k++)
            for (int x = cg->eoff[first->comp[k]]; x < cg->eoff[first->comp[k] + 1]; x++)
                if (depth[cg->edst[x]] > d) d = depth[cg->edst[x]];
        for (int k = b; k < e; k++) depth[first->comp[k]] = d + (e - b);
    }

    int *eoff = pcrec_arena_alloc(&cx->arena, (nn + 2) * sizeof *eoff);
    int *edst = pcrec_arena_alloc(&cx->arena, (nn + (size_t)ne) * sizeof *edst);
    CgCallee *row = pcrec_arena_alloc(&cx->arena, nn * sizeof *row);
    int m = 0;
    eoff[0] = 0;
    for (int k = 0; k < n; k++) {
        const int i = first->comp[k];
        if (cg->eoff[i] == cg->eoff[i + 1]) edst[m++] = i + 1;
    }
    for (int k = n - 1; k >= 0; k--) {
        const int i = first->comp[k];
        if (cg->eoff[i] != cg->eoff[i + 1]) edst[m++] = i + 1;
    }
    for (int i = 0; i < n; i++) {
        int nc = 0;
        eoff[i + 1] = m;
        for (int x = cg->eoff[i]; x < cg->eoff[i + 1]; x++)
            row[nc++] = (CgCallee){ depth[cg->edst[x]], cg->edst[x] };
        if (nc > 1) qsort(row, (size_t)nc, sizeof *row, cg_callee_cmp);
        for (int x = 0; x < nc; x++) edst[m++] = row[x].i + 1;
    }
    eoff[n + 1] = m;

    int *order = pcrec_arena_alloc(&cx->arena, (nn + 1) * sizeof *order);
    int *coff  = pcrec_arena_alloc(&cx->arena, (nn + 2) * sizeof *coff);
    const int ncomp = pcrec_scc(cx, n + 1, eoff, edst, order, coff) - 1;
    cg->comp = pcrec_arena_alloc(&cx->arena, nn * sizeof *cg->comp);
    cg->cyc  = pcrec_arena_alloc(&cx->arena, nn * sizeof *cg->cyc);
    for (int c = 0; c < ncomp; c++)     /* node 0 is the last, alone */
        for (int k = coff[c]; k < coff[c + 1]; k++) {
            const int i = --order[k];
            cg->comp[i] = c;
            cg->cyc[i] = coff[c + 1] - coff[c] > 1 || cg_self_edge(first, i);
        }
    cg->order = order;
    cg->coff  = coff;
}

/* Builds the group table (`cx->grouptab`, NULL when the pattern has neither a
 * call nor a deferred lookbehind) and `cx->callgraph` (NULL for a call-free
 * pattern, which is what keeps such a compile byte-identical to one built
 * with no call graph at all): finds every called group, binds
 * `Ast.u.call.body` to each call's target over the FINAL tree (this pass's
 * own reason for its placement — see the file header), decides
 * `cg_eligibility`'s splice/link, then fills the opaque columns (`minw`, and
 * `nonnullable` read off it; `cwmax`) and, when a lookbehind waits for the
 * deferred pass, the followed column. Must run after every pass that
 * REBUILDS a node and before engine selection, which reads the linkage, and
 * before the E1 seal, which reads `nonnullable` through `pcrec_nullable`. */
void pcrec_callgraph_build(Ctx *cx, Ast *root)
{
    const int ncap = (int)cx->ncap;
    const size_t gz = (size_t)ncap + 1;

    cx->callgraph = NULL;
    cx->grouptab = NULL;

    /* WHICH TARGETS, AND IS ANYTHING WAITING. One scan of the whole tree,
     * which is also how "is there a call at all" and "is there a deferred
     * lookbehind" are answered: a pattern with neither returns here having
     * allocated one array, and nothing after it runs. */
    int *ncallg = pcrec_arena_alloc(&cx->arena, gz * sizeof *ncallg);
    memset(ncallg, 0, gz * sizeof *ncallg);
    CgScan sc = { ncap, ncallg, 0, 0 };
    pcrec_ast_visit(root, cg_scan, &sc);
    if (sc.ncall == 0 && sc.npend == 0) return;

    /* THE REGION ROOTS, over the FINAL tree — see this file's header. */
    const Ast **groot = pcrec_arena_alloc(&cx->arena, gz * sizeof *groot);
    memset(groot, 0, gz * sizeof *groot);
    groot[0] = root;
    { CgRoots r = { ncap, groot }; pcrec_ast_visit(root, cg_roots, &r); }

    PcrecGroupTab *tab = pcrec_arena_alloc(&cx->arena, sizeof *tab);
    memset(tab, 0, sizeof *tab);
    tab->ncap    = ncap;
    tab->root    = groot;
    tab->arena   = &cx->arena;
    tab->bref_memo = pcrec_arena_alloc(&cx->arena, sizeof *tab->bref_memo);
    memset(tab->bref_memo, 0, sizeof *tab->bref_memo);
    tab->row     = pcrec_arena_alloc(&cx->arena, gz);
    tab->settled = pcrec_arena_alloc(&cx->arena, gz);
    memset(tab->row, 0, gz);
    memset(tab->settled, 0, gz);
    tab->lo    = pcrec_arena_alloc(&cx->arena, gz * sizeof *tab->lo);
    tab->hi    = pcrec_arena_alloc(&cx->arena, gz * sizeof *tab->hi);
    tab->hs    = pcrec_arena_alloc(&cx->arena, gz * sizeof *tab->hs);
    cx->grouptab = tab;

    if (sc.ncall > 0) {
        struct CallGraph *cg = pcrec_arena_alloc(&cx->arena, sizeof *cg);
        memset(cg, 0, sizeof *cg);
        cg->ncap = ncap;
        cg->gidx = pcrec_arena_alloc(&cx->arena, gz * sizeof *cg->gidx);
        for (int g = 0; g <= ncap; g++) {
            cg->gidx[g] = ncallg[g] ? cg->ntarget : -1;
            if (ncallg[g]) cg->ntarget++;
        }
        const int n = cg->ntarget;
        /* `ntarget >= 1` here by construction (`sc.ncall > 0` implies at least
         * one target), and gcc cannot see it: without this the `n * n`
         * allocation is `-Wstringop-overflow=` at -O2, since a negative `int`
         * widens to a size_t near the top of the range. Written as an
         * assertion rather than as a cast so the impossible case fails loudly
         * instead of allocating nothing. */
        if (n <= 0)
            pcrec_ctx_fail(cx, 0, "internal error: call graph built with no target");
        const size_t nn = (size_t)n;
        cg->target = pcrec_arena_alloc(&cx->arena, nn * sizeof *cg->target);
        cg->body   = pcrec_arena_alloc(&cx->arena, nn * sizeof *cg->body);
        for (int g = 0; g <= ncap; g++)
            if (cg->gidx[g] >= 0) cg->target[cg->gidx[g]] = g;

        { CgBind b = { cx, groot, ncap }; pcrec_ast_visit(root, cg_bind, &b); }
        for (int i = 0; i < n; i++) cg->body[i] = groot[cg->target[i]];

        /* THE SITE LISTS, grouped by target in O(C): the counts are the first
         * scan's. */
        cg->soff  = pcrec_arena_alloc(&cx->arena, (nn + 1) * sizeof *cg->soff);
        cg->sites = pcrec_arena_alloc(&cx->arena, (size_t)sc.ncall * sizeof *cg->sites);
        cg->soff[0] = 0;
        for (int i = 0; i < n; i++) cg->soff[i + 1] = cg->soff[i] + ncallg[cg->target[i]];
        {
            int *fill = pcrec_arena_alloc(&cx->arena, nn * sizeof *fill);
            for (int i = 0; i < n; i++) fill[i] = cg->soff[i];
            CgSites st = { cg, fill };
            pcrec_ast_visit(root, cg_sites, &st);
        }

        /* THE DIRECT EDGES, then their condensation. Linear in the calls (a
         * call inside k nested targets is an edge of each), with no
         * targets-squared table and no closure: what a reader needs of "i
         * reaches j" is either `cyc[i]` or a walk of these rows. */
        cg_build_edges(cx, cg);
        CgLoop l = { .cx = cx, .nrow = n, .eoff = cg->eoff, .edst = cg->edst };
        cg_condense(&l);
        cg_order(cx, cg, &l);
        cx->callgraph = cg;

        /* ---- [DD-14 wave G] THE LINKAGE (design §6.3) --------------------
         *
         * BEFORE the width columns, and the order is not arbitrary: nothing
         * below reads `link`, but `src/opt/select_engine.c` does — it is what
         * separates "this pattern is structurally VM-only" from "this pattern
         * has an exact finite lowering and may carry a prefilter" (§8.1, §8.3)
         * — and this pass runs before engine selection precisely so that
         * question has an answer when it is asked. */
        cg_eligibility(cx, cg, root);

        /* ---- [DD-13b.W1.3] THE DELIVERING SITE'S FORCED SPLICE ----------
         *
         * AFTER eligibility and OUTSIDE it, so it runs on EVERY path —
         * including the `PCREC_NO_SPLICE_CALLS` early return, which never
         * reaches `cg_publish_link` at all. KEYED ON THE FINAL `link` VALUE,
         * which is the thing that decides whether the site can keep anything.
         * WHY DELIVERY NEEDS THE SPLICE, and it is TIMING rather than taste:
         * under `CALL_LINKAGE` the callee's SHARED region restores every slot
         * in its `W` at its own exit, BEFORE control reaches the caller's
         * return label, so a copy at the site would run after the callee's
         * spans are already gone; under `CALL_SPLICE` the restore is emitted
         * AT THE SITE. `vm_call`'s "no emitted region" refusal is the loud
         * detector for the mixed state (one callee spliced at a delivering
         * site and linked elsewhere). */
        { CgDeliver d = { cx, cg }; pcrec_ast_visit(root, cg_force_deliver_splice, &d); }

        /* ---- THE OPAQUE COLUMNS: `minw` (design §4.4b), then `cwmax`
         * ([DD-14.LB]) — the one loop, see "the columns" above. */
        long long *mv = pcrec_arena_alloc(&cx->arena, nn * sizeof *mv);
        long long *xv = pcrec_arena_alloc(&cx->arena, nn * sizeof *xv);
        {
            CgOpaque o = { cg, mv, true };
            l.eval = cg_opaque_eval;
            l.top  = cg_opaque_top;
            l.what = "minimum-width";
            l.ud   = &o;
            cg_loop(&l);
        }
        {
            CgOpaque o = { cg, xv, false };
            l.eval = cg_opaque_eval;
            l.top  = cg_opaque_top;
            l.what = "maximum-width";
            l.ud   = &o;
            cg_loop(&l);
        }
    }

    /* ---- THE FOLLOWED COLUMN, only when a lookbehind waits for it. */
    if (sc.npend > 0) cg_follow(cx, tab, root);
}

/* The group table, or NULL: `Ctx.grouptab`'s accessor (its readers are
 * named at the field). */
const PcrecGroupTab *pcrec_group_table(const Ctx *cx)
{
    return cx->grouptab;
}

/* Group `g`'s region root in the final tree (the `A_CAP`; the tree for 0),
 * or NULL for a group with none. */
const Ast *pcrec_group_root(const PcrecGroupTab *tab, int g)
{
    return (tab && g >= 0 && g <= tab->ncap) ? tab->root[g] : NULL;
}

/* The table's highest group number, or 0 for a NULL table. */
int pcrec_group_count(const PcrecGroupTab *tab)
{
    return tab ? tab->ncap : 0;
}

/* Target count, or 0 for a NULL graph (a call-free pattern). */
int pcrec_callgraph_ntargets(const struct CallGraph *cg)
{
    return cg ? cg->ntarget : 0;
}

/* Target i's group number. */
int pcrec_callgraph_target(const struct CallGraph *cg, int i)
{
    return cg->target[i];
}

/* Target i's resolved region root. */
const Ast *pcrec_callgraph_body(const struct CallGraph *cg, int i)
{
    return cg->body[i];
}

/* cg_index, exposed: target `target`'s index in `cg`, or -1 — O(1), read
 * off the group -> index array (r127 COST-4(d)). */
int pcrec_callgraph_index(const struct CallGraph *cg, int target)
{
    return cg_index(cg, target);
}

/* True iff target i is in a cycle. */
bool pcrec_callgraph_cyclic(const struct CallGraph *cg, int i)
{
    return cg->cyc[i];
}

/* True iff targets i and j are in one cycle, so each reaches the other. */
bool pcrec_callgraph_same_cycle(const struct CallGraph *cg, int i, int j)
{
    return cg->comp[i] == cg->comp[j];
}

/* Target i's cycle, as a stretch of the order (i alone if it is in none); the
 * count into `*n`. */
const int *pcrec_callgraph_cycle(const struct CallGraph *cg, int i, int *n)
{
    const int c = cg->comp[i];
    *n = cg->coff[c + 1] - cg->coff[c];
    return cg->order + cg->coff[c];
}

/* The k-th target of the callees-first order. */
int pcrec_callgraph_order(const struct CallGraph *cg, int k)
{
    return cg->order[k];
}

/* Target i's distinct direct callees, ascending; the count into `*n`. */
const int *pcrec_callgraph_callees(const struct CallGraph *cg, int i, int *n)
{
    *n = cg->eoff[i + 1] - cg->eoff[i];
    return cg->edst + cg->eoff[i];
}

/* True iff target i was decided spliceable (tolerates a NULL graph or splice
 * array). */
bool pcrec_callgraph_spliced(const struct CallGraph *cg, int i)
{
    return cg && cg->splice && cg->splice[i];
}
