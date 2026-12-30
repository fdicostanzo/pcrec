/* [OPT-RETRY-REUSE] The machine memo: a DFA built once per compile, not once
 * per retry attempt.
 *
 * `compile_driver` has ONE FAIL recovery point, so every retry ladder it runs —
 * [K53-SELRETRY]/[K59-PREMUL]'s drop rungs, [ART-SIZE]'s unroll ladder, the
 * [SEL-1]/[OPT-4] fallbacks — is a whole new pass of the pipeline over a fresh
 * arena. Most rungs change nothing a machine is BUILT from: dropping the
 * optional anchored machine, the premultiplied table's layout and the VM's
 * unroll K are all read after construction. K67 (`\p{L}+ -e utf8`) paid its
 * forward and reverse subset construction three times for one artifact.
 *
 * So the build is a pure function made explicit. `pcrec_build_min_dfa` looks
 * the machine up by EVERYTHING construction and minimization read, and on a
 * hit restores the stored machine instead of building it. Nothing is keyed on
 * which rung is running — a rung that changes a construction input (the
 * [OPT-4] collapsed NFA, a raised cap) misses on that input, by content, and
 * builds. That is the whole mechanism: no per-rung clause anywhere.
 *
 * THE KEY (entry_matches), and a new input must join it. `pcrec_build_dfa`
 * (src/ir/dfa.c) reads the NFA's states and count (an N_CLASS's case `mark`
 * among their fields), its six parameters, and
 * four option fields: `encoding` (the context-set contributors), `engine` and
 * the two element budgets (`intern`'s refusals). It reads `subset_elems` as a
 * running budget, so the PRIOR value is keyed too: an identical machine
 * reached with more already charged might have been refused, and a hit must
 * mean "this build would have succeeded, with this machine". `minimize.c`
 * reads nothing but the machine. Nothing else is read; a reader added to
 * either file that this key does not name is a stale-memo miscompile, which
 * the identity gates (scripts/emit_sweep.py, scripts/cls_identity.py) are
 * what would see.
 *
 * `Nfa.lower.look` (the [CHECKERS] U2 build record's member) is keyed too but NOT
 * read by `pcrec_build_dfa`: it reaches a machine only through `N_CHK`
 * content, and such a build bypasses the memo, so it is a DEFENSIVE TAG (a
 * later reader of `look` cannot go stale). Cost: two attempts with different
 * records over one checker-free NFA miss where BASE hit (time only).
 * `Nfa.lower.present` IS read (the context rows, src/ir/dfa.c); it is keyed as
 * a defence, since one run never builds machines of both kinds.
 *
 * THE VALUE is the minimized machine plus the `subset_elems` it charged, and
 * only a CLEAN build is stored: an optional machine that overflowed records
 * the overflow on `Ctx` as well as returning a partial machine, and a restore
 * cannot replay that, so it is simply not memoized (a mandatory machine's
 * overflow never returns here at all — it is a `pcrec_ctx_fail`).
 *
 * A RESTORE IS A DEEP COPY into the attempt's own storage, in the ownership
 * shape a fresh build leaves: `st` on the heap (job_cleanup frees it), every
 * per-state array in the attempt's arena, and no `tab` — the interning hash is
 * dead once construction ends (only `intern` reads it). */
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"
/* [CHECKERS] U2b the encoding's start gate, which a checker build reads */
#include "enc/enc.h"
/* [CHECKERS] U2c-3 the checker body's byte width (`pcrec_width_walk`, the
 * NFA-grain public walk; dfamemo.c is not a facts owner) */
#include "facts/nfa_width.h"

/* [CHECKERS] U2 THE BUILD SITES (internal.h `PcrecBuildSite`, checkers.md
 * §3.1's table). Rows follow the table's order; the priming walk (U2c)
 * joins with the mechanism that builds it. */
/* The limit columns' rows (internal.h `PcrecBuildSite`), spelled once. */
#define LIM_TABLE PCREC_LIMIT_ID(PCREC_MAX_DFA_STATES_TABLE)
#define LIM_GOTO  PCREC_LIMIT_ID(PCREC_MAX_DFA_STATES_GOTO)
#define LIM_ANCH  PCREC_LIMIT_ID(PCREC_ANCHORED_MAX_STATES)
#define LIM_CELLS PCREC_LIMIT_ID(PCREC_MAX_TABLE_ENTRIES)
const PcrecBuildSite pcrec_bs_search =        /* compile.c, ENG_UNANCH */
    { "search", LIM_TABLE, LIM_CELLS, true, false, false, NULL, true };
const PcrecBuildSite pcrec_bs_attempt =       /* compile.c, ENG_ATTEMPT */
    { "attempt", LIM_GOTO, LIM_CELLS, true, false, false, NULL, true };
const PcrecBuildSite pcrec_bs_match_here =    /* build_anchored_dfa, Job.adfa */
    { "match-here", LIM_ANCH, LIM_CELLS, true, false, true,
      "the search-and-filter `_match` over the forward search", true };
const PcrecBuildSite pcrec_bs_retry =         /* build_notempty_dfa, Job.nedfa */
    { "retry", LIM_TABLE, LIM_CELLS, true, false, false, NULL, true };
const PcrecBuildSite pcrec_bs_reverse =       /* compile.c, Job.rdfa */
    { "reverse", LIM_TABLE, LIM_CELLS, false, true, false, NULL, true };
const PcrecBuildSite pcrec_bs_revend_forward = /* revend_build_marked, Job.xdfa */
    { "revend-forward", LIM_TABLE, LIM_CELLS, true, false, true, "today's machines (endmark.md §R.5)", true };
const PcrecBuildSite pcrec_bs_revend_reverse = /* ... Job.xrdfa */
    { "revend-reverse", LIM_TABLE, LIM_CELLS, false, true, true, "today's machines (endmark.md §R.5)", true };
const PcrecBuildSite pcrec_bs_revend_match_here = /* ... Job.xadfa */
    { "revend-match-here", LIM_ANCH, LIM_CELLS, true, false, true, "today's machines (endmark.md §R.5)", true };
const PcrecBuildSite pcrec_bs_landmark =      /* lmwalk_build, Job.lmdfa */
    { "landmark", LIM_TABLE, LIM_CELLS, false, true, true, "the POST row `machine`'s decline", true };

/* [CHECKERS] U2b THE CHECKER BUILD (checkers.md §3.1's `checker_build`
 * row, §3.3), one object per DIRECTION (r147 LATER-ROWS-FIT (i): a
 * checker's direction is its host's, so two objects, never a `reverse`
 * argument): prune OFF (set semantics: a checker answers membership), the
 * table cap, MANDATORY whatever the host (an optional checker would return a
 * truncated machine), and OUTSIDE THE MEMO by its `memo` column (LATER-ROWS-
 * FIT (ii): its own NFA holds no `N_CHK`, so `nchk` cannot be the reason). */
const PcrecBuildSite pcrec_bs_checker_forward =
    { "checker-forward", LIM_TABLE, LIM_CELLS, false, false, false, NULL, false };
const PcrecBuildSite pcrec_bs_checker_reverse =
    { "checker-reverse", LIM_TABLE, LIM_CELLS, false, true, false, NULL, false };

/* [CHECKERS] U2c-3 THE PRIMING WALK's row (checkers.md §3.1's table, §3.6;
 * LATER-ROWS-FIT (iii)), one object per DIRECTION like the checker build's:
 * its ROWS to the table cap (the emitted cell type, the reason 32,000 is the
 * table ceiling) in `cap`, and rows x classes to the table-entry cap in
 * `cells`, both read through `pcrec_limit_value`. Its KIND is the HOST's
 * (r161 IDENTITY-1): the walk runs under its host machine's decline frame
 * (`prime_build`'s `optional` argument), so the `optional`/`next` columns
 * here are UNREAD (`false`, r165 R-9), as are prune and the memo (not a
 * machine). */
const PcrecBuildSite pcrec_bs_priming_forward =
    { "priming-forward", LIM_TABLE, LIM_CELLS, false, false, false, NULL, false };
const PcrecBuildSite pcrec_bs_priming_reverse =
    { "priming-reverse", LIM_TABLE, LIM_CELLS, false, true, false, NULL, false };

/* [ENG-TDFA] THE FINISH's rows (docs/design/dfa_engine/tag_design.md section
 * 2): the machine that writes the moving groups over a span the search found.
 * It is rooted at the pattern's start like the attempt and match-here
 * machines, and takes the state limit of the one the pattern's scan has: two
 * rows, picked by the scan choice (`finish_site`, src/opt/mark_finish.c).
 * Outside the memo: its NFA has marks, its steps have operations. Returned
 * UNMINIMIZED, for the slot analysis to run first. */
const PcrecBuildSite pcrec_bs_finish_attempt =
    { "finish-attempt", LIM_GOTO, LIM_CELLS, true, false, true,
      "the VM, which writes every group", false };
const PcrecBuildSite pcrec_bs_finish_search =
    { "finish-search", LIM_ANCH, LIM_CELLS, true, false, true,
      "the VM, which writes every group", false };

/* A limit column's value as a build's `int` bound, clamped rather than
 * truncated: a caller who raised it past INT_MAX asked for "as large as
 * this parameter can express", not for wraparound. */
static int build_limit(Ctx *cx, PcrecLimitId id)
{
    uint64_t v = pcrec_limit_value(cx, id);
    return v > (uint64_t)INT_MAX ? INT_MAX : (int)v;
}

struct DfaMemoEnt {
    DfaMemoEnt *next;
    /* the key */
    NState     *nst;             /* the NFA's states, copied */
    int         nn;
    int         root, maxstates, maxcells;
    bool        prune, reverse, optional;
    bool        notempty;        /* the caller's Dfa.notempty input */
    NfaLook     look;            /* [CHECKERS] U2 the build record's `look` */
    bool        present;         /* its `present` */
    int         encoding, engine;
    uint64_t    max_subset_elems, max_auto_dfa_elems;
    long long   subset_before;
    /* the value */
    Dfa         d;               /* every pointer into the memo's arena */
    long long   subset_charge;
    int         built_n;         /* the interned (pre-minimization) count */
};

/* True iff two NFA states are the same state, field by field (a memcmp would
 * also compare the struct's padding, which nothing initializes). An N_CHK's
 * `chk` and `role` are not compared, by construction: an NFA holding one
 * belongs to a build with a non-empty checker list, and such a build bypasses
 * this memo (checkers.md §3.2 item 6), so no two compared states are one. */
static bool nstate_same(const NState *a, const NState *b)
{
    return a->k == b->k && a->t1 == b->t1 && a->t2 == b->t2 &&
           a->loop == b->loop && a->exit_is_t2 == b->exit_is_t2 &&
           a->ctxfn == b->ctxfn && a->tail == b->tail && a->dist == b->dist &&
           a->mark == b->mark &&
           memcmp(a->cls, b->cls, sizeof a->cls) == 0;
}

/* True iff entry `e` was built from exactly these inputs (see THE KEY). */
static bool entry_matches(const DfaMemoEnt *e, const Ctx *cx, const Nfa *nfa,
                          bool prune, bool reverse, int maxstates, int maxcells,
                          int root, bool optional, bool notempty)
{
    if (e->nn != nfa->n || e->root != root || e->maxstates != maxstates ||
        e->maxcells != maxcells ||
        e->prune != prune || e->reverse != reverse || e->optional != optional ||
        e->notempty != notempty || e->look != nfa->lower.look ||
        e->present != nfa->lower.present ||
        e->encoding != cx->opt->encoding || e->engine != cx->opt->engine ||
        e->max_subset_elems != cx->opt->max_subset_elems ||
        e->max_auto_dfa_elems != cx->opt->max_auto_dfa_elems ||
        e->subset_before != cx->subset_elems)
        return false;
    for (int i = 0; i < nfa->n; i++)
        if (!nstate_same(&e->nst[i], &nfa->st[i])) return false;
    return true;
}

/* A copy of `n` bytes of `src` in arena `ar`, or NULL for a NULL/empty `src`. */
static void *arena_dup(Arena *ar, const void *src, size_t n)
{
    if (!src || !n) return NULL;
    void *p = pcrec_arena_alloc(ar, n);
    memcpy(p, src, n);
    return p;
}

/* Deep-copies machine `src` into `dst`: the state array into `st` (caller-
 * allocated, `src->n` entries), every per-state array into `ar`. Views of one
 * state that shared a list still share one copy. `tab` is left empty. A
 * finish's arrays (`op`, `org`, `read`) are not copied: none gets here
 * (`pcrec_build_min_dfa` refuses to memoize one). */
static void dfa_copy(Dfa *dst, DState *st, const Dfa *src, Arena *ar)
{
    *dst = *src;
    dst->st = st;
    dst->cap = src->n;
    dst->tab = NULL;
    dst->tabcap = 0;
    for (int i = 0; i < src->n; i++) {
        const DState *o = &src->st[i];
        DState *s = &st[i];
        *s = *o;
        s->tr = arena_dup(ar, o->tr, (size_t)pcrec_dfa_ncell(src) * sizeof(int));
        s->up = arena_dup(ar, o->up, (size_t)src->natoms * sizeof(DView));
        if (!s->up) continue;
        for (int u = 0; u < src->natoms; u++) {
            int v = 0;
            while (v < u && o->up[v].list != o->up[u].list) v++;
            s->up[u].list = v < u ? s->up[v].list
                          : arena_dup(ar, o->up[u].list,
                                      (size_t)o->up[u].nlist * sizeof(int));
        }
    }
}

/* [CHECKERS] U2 `PCREC_DFA_BUILD_TRACE` (checkers.md §3.11, ruled r135
 * (2): env-gated, writes nothing unless set, no public flag): one line per
 * build naming its site, the interned count before minimization, the
 * elements it charged to the subset counter (which BOTH element budgets
 * read, the auto route's first), the minimized count, the NFA states its
 * closures visited (`Dfa.walked`; a memo hit prints the first build's), what
 * the build cost in closure steps (`Dfa.work`, on a refused line too), and
 * whether the memo answered. The count pins of §3.11 read it. */
static bool trace_on(void)
{
    const char *e = getenv("PCREC_DFA_BUILD_TRACE");
    return e && strcmp(e, "0") != 0;     /* `=0` disables, like unset */
}

/* A mandatory overflow's line: the build never returns, so the refusal
 * record calls this before `pcrec_ctx_fail`. */
void pcrec_build_trace_refused(const Ctx *cx)
{
    if (!trace_on() || !cx->build_site) return;
    fprintf(stderr, "DFABUILD\tsite=%s\trefused\tacells=%lld\twalked=%lld\twork=%lld\n",
            cx->build_site, cx->look_cells, cx->declined_walked, cx->declined_work);
}

/* [CHECKERS] U3 step 3 the trace's per-attempt lines, printed by the
 * driver (src/core/compile.c): `attempt=N` opening each attempt, and
 * `decline=product\tsite=<exit>` where `decline-product` fires (the site
 * vocabulary is `pcrec_decline_site`'s, or `size` for an emitted-size cap,
 * whose arrival has no `decline_kinds[]` record). */
void pcrec_build_trace_attempt(int attempt)
{
    if (trace_on()) fprintf(stderr, "DFABUILD\tattempt=%d\n", attempt);
}

void pcrec_build_trace_decline(const char *site)
{
    if (trace_on()) fprintf(stderr, "DFABUILD\tdecline=product\tsite=%s\n", site);
}

static void build_trace(const Ctx *cx, const PcrecBuildSite *site, const Dfa *d,
                        int built_n, int built_resolve, long long charged, bool hit)
{
    if (!trace_on()) return;
    /* [CHECKERS] U2d a reverse machine with the RESOLVE phase names its
     * RESOLVE states apart (§3.11's count instrument: ADMIT and RESOLVE
     * separately, before and after minimization); no field elsewhere */
    int min_resolve = 0;
    for (int s = 0; !d->overflowed && s < d->n; s++)
        min_resolve += pcrec_dfa_phase(d, s) == PCREC_PHASE_RESOLVE;
    char rs[96] = "";
    if (built_resolve || min_resolve)
        snprintf(rs, sizeof rs, "\tresolve=%d\tminimized_resolve=%d",
                 built_resolve, min_resolve);
    /* [CHECKERS] U3 3d-B R-2 a primed forward machine's `s0-fresh` fact */
    if (!site->reverse && !d->overflowed && pcrec_dfa_primed(d))
        snprintf(rs + strlen(rs), sizeof rs - strlen(rs), "\ts0_fresh=%s",
                 d->facts.s0_fresh ? "1" : d->facts.s0_fresh_budget ? "budget" : "0");
    /* [CHECKERS] U3 step 3 (u3): the machine's cells per state, its kind
     * and the attempt's running site-B count, ahead of the outcome word */
    fprintf(stderr, "DFABUILD\tsite=%s\tinterned=%d\tcharged=%lld\t"
            "minimized=%d%s\tncell=%d\topt=%d\tacells=%lld\t"
            "walked=%lld\tlinks=%lld\twork=%lld\t%s\n", site->name,
            built_n, charged, d->overflowed ? -1 : d->n, rs,
            pcrec_dfa_ncell(d), (int)site->optional,
            cx->look_cells, d->walked, d->links, d->work,
            hit ? "memo=hit" : d->overflowed ? "overflowed" : "built");
}

/* [CHECKERS] U2d the RESOLVE states of a just-built machine (before
 * minimization), for the trace; 0 on every machine without the phase. */
static int resolve_count(const Dfa *d)
{
    int k = 0;
    for (int s = 0; !d->overflowed && s < d->n; s++)
        k += pcrec_dfa_phase(d, s) == PCREC_PHASE_RESOLVE;
    return k;
}

/* [CHECKERS] U2b the NFA KINDS a checker body may hold: a STRUCTURAL
 * invariant of the checker build (no assertion, context node, nested
 * checker or character edge reaches a byte-level membership DFA), NOT
 * `product`'s admission. It is not a copy of that admission and does not
 * enforce it (r153 ADMISSION-COPY): it says nothing about boundedness (an
 * unbounded body builds and meets the state cap's ordinary diagnostic) or
 * captures (`x(?=(a)b)`, which §6.1 does not admit, passes: a capture
 * lowers to nothing here). The admission's one home is the `product`
 * row's `applies` (`pcrec_look_product_body_ok`, U2e), and the builder
 * ASSERTS THE RECORDED ROW (its DFA host is the checker) rather than
 * re-deciding it; this table is the structural backstop only. A first-match
 * table over NKind, no `default:`, so a new kind is a -Wswitch decision. */
static bool checker_kind_ok(NKind k)
{
    switch (k) {
    case N_CLASS: case N_SPLIT: case N_EPS: case N_ACCEPT:
        return true;
    case N_EOL: case N_CTX: case N_GSTART: case N_CSTART: case N_WCHAR:
    case N_CHK: case N_MARK:
        return false;
    }
    return false;
}

/* [CHECKERS] U2b `checker_build` (checkers.md §3.3): the minimized DFA
 * of one checker's body X, a lookaround's or a span's filter's: SUFFIX form
 * (Σ*·X, the body wrapped by the unanchored loop) for a CONSUMED side and
 * ANCHORED (X) for an UPCOMING one and for a SPAN's, X read in the host's
 * direction; prune off (membership). Built in the Job's
 * scratch (`chknfa`/`chkdfa`, freed by job_cleanup on a refusal) through the
 * direction's `checker` row (mandatory, outside the memo), then copied into
 * the compile's arena, which is what the host build reads. Only the copy stays
 * there: what the build itself allocated is released before it is made, since
 * a program may hold hundreds of checkers ([CHECKERS] U7d). A body outside
 * `product`'s admission (an erased construct, an assertion, a character
 * edge) is an INTERNAL ERROR: no row admits it for a lookaround, and no
 * tree check for a filter (src/opt/span.c), so reaching here with one is a
 * skipped admission, never a pattern's fault. */
static const PcrecChkMachine *checker_build(Ctx *cx, const Nfa *host,
                                            const PcrecChk *c, bool reverse)
{
    Nfa *bn = &cx->job->chknfa;
    Dfa *bd = &cx->job->chkdfa;
    /* the HOST's record minus `look` (§3.3; r153 CHECKER-RECORD-CONST): a
     * body's own lookarounds are refused below, and every other member (the
     * island, a later `tags`) is the host build's, never a constant that
     * would drop a new member silently */
    NfaLower lo = host->lower;
    lo.look = NFA_LOOK_ERASE;
    /* [CHECKERS] U2e ADMISSION-COPY: the admission was decided ONCE, by the
     * row recorded on the node (a node reaches an `N_CHK` only through a row
     * whose DFA host is the checker); assert it, never re-decide it. A span's
     * filter ([CHECKERS] U7c) has no such row: its tree check admitted it */
    if ((ChkSide)c->side != CHK_SPAN && !pcrec_look_is_product(cx, c->owner))
        pcrec_ctx_fail(cx, 0, "internal error: a checker built for a "
                       "lookaround whose lowering row does not host it "
                       "(pattern offset %zu)", c->owner->reg_at);
    ABlock *blk;
    size_t used;
    pcrec_arena_top(&cx->arena, &blk, &used);
    pcrec_build_nfa(cx, c->body, bn, reverse, false, &lo, false);
    bool ok = bn->erased == 0;
    for (int i = 0; ok && i < bn->n; i++) ok = checker_kind_ok(bn->st[i].k);
    if (!ok)
        pcrec_ctx_fail(cx, 0, "internal error: a checker body outside the "
                       "product's admission (pattern offset %zu)",
                       c->owner->reg_at);
    /* [CHECKERS] U2c-3 the body's reach in bytes, from its own NFA before
     * the suffix wrap (the projection's and the priming window's `w_c`) */
    long long bmin, bmax;
    pcrec_width_walk(cx, bn, &bmin, &bmax);
    if (trace_on())
        fprintf(stderr, "DFACHK\tbmin=%lld\tbmax=%lld\treverse=%d\n", bmin, bmax,
                (int)reverse);
    const int reach = bmax < 0 || bmax == PCREC_W_UNBOUNDED || bmax > INT_MAX
                      ? -1 : (int)bmax;
    /* [CHECKERS] U2e the wrap's gate is NONE (§3.1): a start-gated
     * encoding (utf8) builds its checker like a byte one */
    if ((ChkSide)c->side == CHK_CONSUMED)
        pcrec_nfa_wrap_unanchored(cx, bn, PCREC_WRAP_GATE_NONE);
    const PcrecBuildSite *site = reverse ? &pcrec_bs_checker_reverse
                                         : &pcrec_bs_checker_forward;
    pcrec_build_min_dfa(cx, site, bn, bd, bn->start);
    if (bd->natoms != 1)
        pcrec_ctx_fail(cx, 0, "internal error: a checker machine with a "
                       "class axis");
    /* Charge what stays: the table's cells. A dead cell interns no element,
     * so without this a program with many sparse filters is bounded per
     * machine and not in the sum (r309 F2). */
    const char *outer = cx->build_site;
    cx->build_site = site->name;
    pcrec_subset_charge(cx, bd, (long long)bd->n * bd->ncls);
    cx->build_site = outer;
    /* the copy, on the heap until the build's own memory is gone */
    Scope sc = pcrec_scope_open(&cx->arena);
    const size_t ntr = (size_t)(bd->n ? bd->n : 1) * (size_t)bd->ncls * sizeof(int);
    const size_t nacc = (size_t)(bd->n ? bd->n : 1);
    int *tr = pcrec_scope_calloc(&sc, ntr, 1);
    uint8_t *acc = pcrec_scope_calloc(&sc, nacc, 1);
    PcrecChkMachine own = { .n = bd->n, .start = bd->s0, .reach = reach, .ncls = bd->ncls };
    memcpy(own.clsmap, bd->clsmap, sizeof own.clsmap);
    for (int q = 0; q < bd->n; q++) {
        const DState *st = &bd->st[q];
        if (st->eolvar >= 0 || st->endvar >= 0)
            pcrec_ctx_fail(cx, 0, "internal error: a checker state with a "
                           "position view");
        acc[q] = st->up[UPC_PLAIN].accept != 0;
        for (int k = 0; k < bd->ncls; k++)
            tr[(size_t)q * (size_t)bd->ncls + (size_t)k] = st->tr[k];
    }
    /* given back now, not at job_cleanup: its states point into what goes */
    free(bd->st);
    free(bd->tab);
    memset(bd, 0, sizeof *bd);
    pcrec_arena_release_to(&cx->arena, blk, used);
    PcrecChkMachine *m = pcrec_arena_alloc(&cx->arena, sizeof *m);
    own.tr = memcpy(pcrec_arena_alloc(&cx->arena, ntr), tr, ntr);
    own.acc = memcpy(pcrec_arena_alloc(&cx->arena, nacc), acc, nacc);
    *m = own;
    pcrec_scope_close(&sc);
    return m;
}

/* [CHECKERS] U2c-3 builds `nfa`'s priming table (NULL when no checker is
 * consumed-side) through the direction's priming row, naming the row while
 * it runs (a refusal's trace line reads it) and printing its own trace line:
 * `interned` and `minimized` are its rows (it is not minimized). For host
 * machine `host`, whose kind its overflow takes (r161 IDENTITY-1): false
 * when an optional host declined at the priming row (trace `overflowed`). */
static bool prime_build(Ctx *cx, Nfa *nfa, bool reverse, Dfa *host,
                        bool optional)
{
    const PcrecBuildSite *site = reverse ? &pcrec_bs_priming_reverse
                                         : &pcrec_bs_priming_forward;
    const long long before = cx->subset_elems;
    const char *outer = cx->build_site;
    cx->build_site = site->name;
    const bool built = pcrec_prime_walk(cx, nfa, build_limit(cx, site->cap),
                                        build_limit(cx, site->cells), host,
                                        optional);
    cx->build_site = outer;
    if (!trace_on() || (built && !nfa->prime)) return built;
    /* [CHECKERS] U3 step 3d-A the emitted walk's shape (`prime=fold|sync|
     * walk`), before the outcome word: a plant's witness asserts it (REACH).
     * It names every table BUILT, walked or not: REACH is this field PLUS
     * the side's walk call in the artifact (r205 R-9). NOTE the table is
     * interned and not minimized, as the premise's ground states. */
    fprintf(stderr, "DFABUILD\tsite=%s\tinterned=%d\tcharged=%lld\t"
            "minimized=%d\tncell=%d\topt=%d\tacells=%lld\t%s%s%s\n", site->name,
            built ? nfa->prime->nrows : 0,
            cx->subset_elems - before, built ? nfa->prime->nrows : -1,
            built ? nfa->prime->ncls : -1, (int)optional, cx->look_cells,
            built ? "prime=" : "",
            built ? pcrec_prime_walk_name(nfa->prime->walk) : "",
            built ? "\tbuilt" : "overflowed");
    return built;
}

/* [CHECKERS] U3 step 3 SITE A (checkers.md U3 "THE LOWER BOUND"): before
 * any machine over the attempt's first mandatory checker-bearing NFA is
 * interned, sums over its checker entries `nfa->chks[]` (the builder's own
 * enumeration: one per hosted node, so a `(?(DEFINE)...)` body, a `{0}`
 * subtree and a row-1 context node count nothing) the body's minimum width
 * in BYTES plus one, a lower bound on the states (so the cells) of that
 * entry's mandatory checker, and declines at the first entry whose running
 * sum crosses PCREC_MAX_LOOKAROUND_DFA_CELLS. SUM AND DISCARD: each body is
 * lowered into the one scratch NFA `checker_build` uses and only its width
 * kept, so an admitted attempt lowers every body twice (a per-entry NFA slot
 * would hold every body live at once). The pass runs with `build_site`
 * naming the host build, so a refused arrival's trace line names its site;
 * a cap crossed inside a body's lowering (the NFA cap) is that cap's own
 * arrival, site C. */
static void look_lb_pass(Ctx *cx, const PcrecBuildSite *site, const Nfa *nfa,
                         bool reverse)
{
    const long long limit = pcrec_limit_count(
        cx, PCREC_LIMIT_ID(PCREC_MAX_LOOKAROUND_DFA_CELLS));
    const char *outer = cx->build_site;
    cx->build_site = site->name;
    Nfa *bn = &cx->job->chknfa;
    NfaLower lo = nfa->lower;
    lo.look = NFA_LOOK_ERASE;
    long long lb = 0;
    for (int i = 0; i < nfa->nchk; i++) {
        pcrec_build_nfa(cx, nfa->chks[i].body, bn, reverse, false, &lo, false);
        long long bmin, bmax;
        pcrec_width_walk(cx, bn, &bmin, &bmax);
        const long long term = bmin < 0 ? 1 : bmin >= LLONG_MAX - 1 ? LLONG_MAX : bmin + 1;
        lb = lb > LLONG_MAX - term ? LLONG_MAX : lb + term;
        if (lb > limit) pcrec_look_lb_decline(cx, limit, lb);
    }
    cx->build_site = outer;
}

void pcrec_build_min_dfa(Ctx *cx, const PcrecBuildSite *site, Nfa *nfa, Dfa *d,
                         int root)
{
    const bool prune = site->prune, reverse = site->reverse,
               optional = site->optional;
    const int maxstates = build_limit(cx, site->cap);
    const int maxcells = build_limit(cx, site->cells);
    /* r147 NEXT-PROSE: the one bit `optional` and `next` both state */
    if ((site->next != NULL) != optional)
        pcrec_ctx_fail(cx, 0, "internal error: build-site row '%s' has a "
                       "decline (`next`) iff it is optional, and this one "
                       "disagrees", site->name);
    /* [UCP] U3 an ISLAND machine bypasses the memo, both ways: its states
     * name code-point lists the attempt's AST owns (`NState.wiv`, keyed here
     * only by pointer) and its segment tables live in the attempt's arena
     * (`Dfa.seg_lo`/`seg_atom`), so an entry would outlive what it points
     * at. A second attempt does rebuild both island machines (an oversized
     * `(*UCP)\b\w{9000}\b`, review r4 ucpu3 EMIT-6); it pays the build
     * instead of risking a restore into freed storage. Keying and copying
     * those by content is the change that would earn the memo back. */
    /* [CHECKERS] U2 A CHECKER-BEARING machine bypasses it too, for the
     * island's reason (checkers.md §3.2 item 6; no build is checker-bearing
     * at stage A, U2 later stage): its payload table, `gchk`
     * tuples and construction-local checkers live in the attempt's arena, so
     * a restore into a later attempt would point at freed storage. It pays
     * the rebuild on a retry ladder. Measured (r309 F11): an `&` program over
     * a size cap, `\w+&~\w*qaaa\w*` in UTF-8 with `--ucp`, costs 2,457 M
     * instructions with one attempt and 6,911 M with three. Content-keyed deep
     * copy is the later form, its trigger a real program that waits for it. */
    /* [CHECKERS] U2b and a row whose `memo` column says so (the checker
     * builds, whose own NFA holds no `N_CHK`: r147 LATER-ROWS-FIT (ii)). */
    DfaMemo *m = !site->memo || nfa->lower.island || nfa->nchk ? NULL : cx->dfa_memo;
    for (const DfaMemoEnt *e = m ? m->head : NULL; e; e = e->next) {
        if (!entry_matches(e, cx, nfa, prune, reverse, maxstates, maxcells,
                           root, optional, d->notempty))
            continue;
        DState *st = malloc((size_t)(e->d.n ? e->d.n : 1) * sizeof(DState));
        if (!st) pcrec_ctx_nomem(cx);
        free(d->st);    /* K283 `d` may hold an earlier build's arrays */
        free(d->tab);
        dfa_copy(d, st, &e->d, &cx->arena);
        cx->subset_elems += e->subset_charge;
        build_trace(cx, site, d, e->built_n, 0, e->subset_charge, true);
        return;
    }

    /* [CHECKERS] U2b a checker-bearing build's checkers first, each its own
     * build (and trace line), before this build's charge is counted. The
     * site name is SAVED, not cleared: a checker build nests inside its
     * host's call. ONCE PER NFA ENTRY (r153 CHECKER-REBUILT): the search,
     * match-here and retry machines are three hosts over one Nfa, and a
     * checker is a function of its entry (body, side) and the Nfa's
     * direction, which every host build over that Nfa shares, so the entry
     * keeps its machine (chk_entry writes it NULL at each NFA build) and is
     * built and charged once, not once per host. */
    /* [CHECKERS] U3 step 3 site A, ONCE per attempt (`look_lb_done`): the
     * first MANDATORY build over a checker-bearing NFA of a product-bearing
     * attempt, ahead of its checkers; every later build skips it. */
    if (!optional && nfa->nchk && !cx->look_lb_done && pcrec_look_product_bearing(cx)) {
        cx->look_lb_done = true;
        look_lb_pass(cx, site, nfa, reverse);
    }
    for (int i = 0; i < nfa->nchk; i++)
        if (!nfa->chks[i].m)
            nfa->chks[i].m = checker_build(cx, nfa, &nfa->chks[i], reverse);
    /* [CHECKERS] U2c-3 the NFA's PRIMING TABLE, once per NFA entry like its
     * checkers (every machine over it shares it, checkers.md §3.6), at its
     * own build-site row, with its own trace line. It declines with THIS
     * build's kind (r161 IDENTITY-1): an optional host whose priming
     * overflows is declined (overflowed, not minimized, not memoized), never
     * a refused compile, whichever host over the Nfa builds first. */
    const long long before = cx->subset_elems;
    if (nfa->nchk && !nfa->prime && !prime_build(cx, nfa, reverse, d, optional)) {
        build_trace(cx, site, d, 0, 0, cx->subset_elems - before, false);
        return;
    }
    const char *outer = cx->build_site;
    cx->build_site = site->name;
    d->raisable = site->cap == LIM_GOTO;
    pcrec_build_dfa(cx, nfa, d, prune, reverse, maxstates, maxcells, root,
                    optional);
    cx->build_site = outer;
    const int built_n = d->n, built_resolve = trace_on() ? resolve_count(d) : 0;
    if (d->overflowed) {         /* not minimized, and not memoized */
        build_trace(cx, site, d, built_n, built_resolve,
                    cx->subset_elems - before, false);
        return;
    }
    /* [UCP] U3 an island machine is not minimized: minimize.c builds its
     * transition labels from the byte classes only, and an island state's
     * character cells are columns it does not read (ucp_design.md §3.1
     * GEN-3, a follow-up: the primitive takes any label count, but
     * minimizing islands MOVES bytes, docs/design/dfa_engine/min_fast.md "Unlocks").
     * Unminimized is the same language, more states. */
    /* [ENG-TDFA] nor is a finish, here: its steps' operations join the
     * labels, and the slot analysis that makes them runs on this machine. */
    if (!d->island && !nfa->lower.marks) pcrec_minimize_dfa(cx, d);
    /* [CHECKERS] U2e-2 r175 ANSWERS-2: the views a reverse run reads, on the
     * machine's final numbering and before any pass rewrites its `tr`
     * (`PcrecDfaFacts.edge_read`). A checker-bearing machine never enters
     * the memo, so the array is never copied into a later attempt. */
    if (reverse && d->facts.resolves) {
        uint8_t *read = pcrec_arena_alloc(&cx->arena, (size_t)(d->n ? d->n : 1));
        pcrec_dfa_edge_views(cx, d, nfa->prime, read);
        d->facts.edge_read = read;
    }
    /* [CHECKERS] U3 3d-B R-2 `s0-fresh` on a primed FORWARD machine, at the
     * same point and for the same reason: after the LAST minimization (the
     * hazard it states is a minimization merge into `s0`) and before any
     * pass rewrites `tr` (checkers.md 3d-B "THE FACT, ITS SITE AND ITS
     * COST"). Its trace field is `s0_fresh=0|1|budget` on the machine's
     * line (`budget`: the walk's bound declined it unwalked, r208 FACT-1). */
    if (!reverse && nfa->prime && pcrec_dfa_primed(d))
        d->facts.s0_fresh = pcrec_dfa_s0_fresh(cx, d, nfa->prime);
    if (!reverse && nfa->prime && pcrec_dfa_primed(d))
        d->facts.s0_fresh_budget = pcrec_dfa_s0_fresh_over_budget(cx, d, nfa->prime);
    build_trace(cx, site, d, built_n, built_resolve, cx->subset_elems - before,
                false);
    if (!m) return;
    if (d->org)
        pcrec_ctx_fail(cx, 0, "internal error: build-site row '%s' keeps a "
                       "machine with origins, which the memo cannot copy",
                       site->name);

    /* The entry is linked only once it is whole, so an allocation failure
     * part-way leaves the memo exactly as it was. */
    m->arena.cx = cx;
    DfaMemoEnt *e = pcrec_arena_alloc(&m->arena, sizeof *e);
    e->nst = arena_dup(&m->arena, nfa->st, (size_t)nfa->n * sizeof(NState));
    e->nn = nfa->n;
    e->root = root;
    e->maxstates = maxstates;
    e->maxcells = maxcells;
    e->prune = prune;
    e->reverse = reverse;
    e->optional = optional;
    e->notempty = d->notempty;
    e->look = nfa->lower.look;
    e->present = nfa->lower.present;
    e->encoding = cx->opt->encoding;
    e->engine = cx->opt->engine;
    e->max_subset_elems = cx->opt->max_subset_elems;
    e->max_auto_dfa_elems = cx->opt->max_auto_dfa_elems;
    e->subset_before = before;
    e->subset_charge = cx->subset_elems - before;
    e->built_n = built_n;
    DState *st = pcrec_arena_alloc(&m->arena,
                                   (size_t)(d->n ? d->n : 1) * sizeof(DState));
    dfa_copy(&e->d, st, d, &m->arena);
    e->next = m->head;
    m->head = e;
}

/* Frees every entry the memo holds; the memo is empty and reusable after. */
void pcrec_dfa_memo_free(DfaMemo *m)
{
    pcrec_arena_free(&m->arena);
    m->head = NULL;
}
