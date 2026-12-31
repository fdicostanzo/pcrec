/* src/gen/lmwalk.c — [LANDWALK] stage 1: the landmark walk's ADMISSION,
 * `lmwalk_conj[]` (docs/dev/lanes/p1dsg3_report.md rev 2 §Admission table,
 * with docs/dev/lanes/p1build_report.md's rev 3 fixes).
 *
 * The LOCATE row `landmark-walk` (src/gen/emit_dfa.c, between `cover` and
 * `composite`) finds each occurrence of a landmark L, a byte class at a
 * top-level concatenation position of a one-branch pattern R = P·L·Q, walks
 * the reverse machine of the cut P·L (ML, `Job.lmdfa`) back from it to the
 * smallest accepting position s*, and runs the anchored machine once there.
 * Sound where P can never consume a byte of L (row `exclusion`): every match
 * then reads, as its L, the first occurrence of L at or after its start, so a
 * start below s* of a match through that occurrence does not exist and a
 * match at a start above it would also match from s* (P·L·Q from s* with the
 * same occurrence). This file decides WHETHER and AT WHICH L; it emits
 * nothing.
 *
 * THE TABLE takes `CompConj`'s field set (id, name, phase, holds, reads),
 * over its own walk state (`LmSt`), `cover_conj[]`'s shape. Every PRE row is
 * walked per CANDIDATE: the choice rule (rev 2 §Selection rule) picks, among
 * the candidates every PRE row admits, the largest landmark margin, then the
 * leftmost; where none passes, the reason is the candidate whose first
 * failing row comes latest (ties leftmost). The POST row `machine` reads ML's
 * build, which the driver makes only where the PRE rows hold
 * (`pcrec_lmwalk_admits`), and is read live by the row's predicate. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "core/internal.h"
#include "core/findings.h"
#include "enc/enc.h"
#include "opt/scan_choice.h"

/* the cost per hit the card prices before a set carries it: `k_hit`, rev 2
 * §Measurement card's intercept, in walked bytes. UNMEASURED default (D149,
 * memory pcrec-suspect-tuning-constants): [LANDWALK-CARD] measures it. */
#define LMWALK_K_HIT_UNMEASURED 10

/* What the rows read as they pass: the compile, the top-level elements, the
 * candidate under test and its prefix facts. */
typedef struct {
    Ctx         *cx;
    PcrecLmwalk *lw;
    Ast        **el;
    int          nel;
    int          at;            /* the candidate's position, -1 for none    */
    uint8_t      set[32];       /* its byte set L                           */
    /* the facts of the prefix P = el[0..at), folded over el[0..folded) by
     * `lm_prefix_facts` alone: they grow with `at` and are never reset */
    int          folded;
    unsigned     erased;        /* the erasures P's NFA records             */
    uint8_t      alpha[32];     /* the bytes P's NFA can consume            */
    long long    maxw;          /* the most bytes P can consume, -1: no bound */
    /* R's `\G`/`\K` read (g1), a fact of the root: asked once */
    bool         mover_asked;
    const char  *mover;
    long long    margin;
    const char  *detail;
} LmSt;

static bool lm_has(const uint8_t s[32], int b) { return s[b >> 3] >> (b & 7) & 1; }

/* Stores R's top-level elements into `el[..end)`, right to left, and returns
 * the index of the first (`el` NULL: only counts, so from `end` 0 the count is
 * the negated result). Unlike `pcrec_spine_flatten` it opens an element that is
 * itself a concatenation (`a(?:bc)d`). The spine is walked iteratively, being
 * as long as the pattern; the recursion is into such an element only, so its
 * depth is the group nesting ([DD-10], K148). */
static int lm_flatten(const Ast *a, Ast **el, int end)
{
    PCREC_SPINE_EACH(e, a, A_CAT) {
        if (e->k == A_CAT) { end = lm_flatten(e, el, end); continue; }
        end--;
        if (el) el[end] = (Ast *)e;
    }
    return end;
}

/* The most bytes `a` can consume, or -1 for unbounded (a construct the
 * walk's rows decline elsewhere answers -1, the declining direction). Both
 * spines are walked iteratively, as long as the pattern may be (K148). */
static long long lm_maxw(const Ast *a)
{
    long long l, w = 0;
    switch (a->k) {
    case A_CLASS:  return 1;
    case A_WCLASS: return a->l ? lm_maxw(a->l) : -1;
    case A_CAT:
        PCREC_SPINE_EACH(e, a, A_CAT) {
            if ((l = lm_maxw(e)) < 0) return -1;
            w += l;
        }
        return w;
    case A_ALT:
        PCREC_SPINE_EACH(e, a, A_ALT) {
            if ((l = lm_maxw(e)) < 0) return -1;
            if (l > w) w = l;
        }
        return w;
    case A_REP:
        if (a->u.rep.rmax < 0) return -1;
        /* A `{0}` body adds no NFA state, so no cap bounds the product of the
         * counts nested in it: asking its width can overflow. */
        if (a->u.rep.rmax == 0) return 0;
        l = lm_maxw(a->l);
        return l < 0 ? -1 : l * a->u.rep.rmax;
    case A_CAP:
    case A_BOOL: case A_ATOMIC: return a->l ? lm_maxw(a->l) : 0;
    case A_EMPTY: case A_EOL: case A_CTX: case A_GSTART: case A_KRESET: case A_LOOK:
    case A_CALLOUT:
        return 0;
    case A_BREF: case A_CALL: case A_VAR:
        return -1;
    }
    return -1;
}

/* Brings the prefix facts (`erased`, `alpha`, `maxw`) up to P = el[0..at) by
 * folding in the elements not folded yet, each lowered ALONE into
 * `Job.lmnfa`. Exact: a concatenation's NFA is its elements' fragments joined
 * (src/ir/nfa.c `nfa_cat`), so P's erasures and consumed bytes are the unions
 * of its elements' and its width their sum. The candidates are walked in
 * rising `at`, so every element is lowered once however many candidates there
 * are; rebuilding P per candidate was quadratic in the pattern (K150). No
 * element can cross the NFA-state cap: R, which holds it, was built under it. */
static void lm_prefix_facts(LmSt *st)
{
    Nfa *nfa = &st->cx->job->lmnfa;
    for (; st->folded < st->at; st->folded++) {
        Ast *e = st->el[st->folded];
        /* checkers.md §3.1: the landmark is optional and DECLINED through
         * `erased`, so its machines lower ERASE. (No machine is built from
         * this NFA, so its record says nothing of `present`.) */
        pcrec_build_nfa(st->cx, e, nfa, false, false, &pcrec_nfa_lower_erase,
                        true);
        st->erased |= nfa->erased;
        for (int i = 0; i < nfa->n; i++)
            if (nfa->st[i].k == N_CLASS)
                for (int k = 0; k < 32; k++) st->alpha[k] |= nfa->st[i].cls[k];
        long long w = lm_maxw(e);
        st->maxw = w < 0 || st->maxw < 0 ? -1 : st->maxw + w;
    }
}

/* ---- the conjuncts ---------------------------------------------------- */

/* 1 `finisher-dfa` (r5 SLOT-4): the FINISHER's route is CR_DFA, so a VM
 * hybrid's erased prefilter body (whose language is a superset) never
 * reaches the walk; `cover_conj[]` C1's function. */
static bool lc_finisher(LmSt *st) { return pcrec_cand_finisher_dfa(st->cx); }

/* 2 `anchored-A`: the anchored machine is built, the seed AT's taker
 * (`verify-at`); `--harness=no-anchored-dfa` and the `drop-anchored` rung decline
 * here. */
static bool lc_anchored(LmSt *st)
{
    return st->cx->job->anchored_ok && st->cx->job->adfa.n > 0;
}

/* 3 `branches`: one top-level branch ([MATCH-SPLIT] / [LANDWALK-ALLACC]
 * own the others). Ahead of `split` (rev 3's order, a deviation from rev 2's
 * row 6 recorded in the report): an alternation has no top-level
 * concatenation, so `split` would name it with the less precise reason. */
static bool lc_branches(LmSt *st) { return st->cx->job->lm_root->k != A_ALT; }

/* 4 `split`: the candidate exists: a byte class at a top-level concatenation
 * position, with a non-empty prefix. */
static bool lc_split(LmSt *st) { return st->at >= 1; }

/* `pcrec_ast_visit`'s question for `lm_has_kind`: the kind sought, and
 * whether a node of it was seen. */
typedef struct {
    AKind k;
    bool  seen;
} LmKindAsk;

/* pcrec_ast_visit callback: marks the ask seen at a node of its kind. */
static void lm_kind_seen(void *ud, const Ast *a)
{
    LmKindAsk *q = ud;
    if (a->k == q->k) q->seen = true;
}

/* Does the tree `a` hold a node of kind `k` anywhere? The generic whole-tree
 * visit (`pcrec_ast_visit`), so every child of every kind is reached through
 * its one exhaustive switch (a lookaround body, a group, a `{0}` DEFINE
 * body), the spines iteratively, and never `u.call.body`: a callee is
 * visited at its own lexical position. */
static bool lm_has_kind(const Ast *a, AKind k)
{
    LmKindAsk q = { k, false };
    pcrec_ast_visit(a, lm_kind_seen, &q);
    return q.seen;
}

/* The node of R that moves a position the walk reads, by `detail` name, or
 * NULL. A fact of the root, so the tree is visited once per decision and not
 * once per candidate. */
static const char *lm_start_mover(LmSt *st)
{
    if (!st->mover_asked) {
        const Ast *root = st->cx->job->lm_root;
        st->mover = lm_has_kind(root, A_GSTART) ? "gstart"
                  : lm_has_kind(root, A_KRESET) ? "kreset" : NULL;
        st->mover_asked = true;
    }
    return st->mover;
}

/* 5 `g1`: P is regular-faithful, its NFA records no erasure (an atomic
 * group made transparent, a lookaround made epsilon, a counted repeat
 * collapsed): the reverse machine of P·L then states P exactly. And R reads
 * no position the walk moves: no `\G` (the verify runs from s*, and the
 * relocate moves `search_from`) and no `\K` (the answer's start is s*). */
static bool lc_g1(LmSt *st)
{
    lm_prefix_facts(st);
    if ((st->detail = lm_start_mover(st))) return false;
    return st->erased == 0;
}

/* 6 `utf8-l0`: under an encoding with non-start bytes, every byte of L is
 * ASCII (a hit is then a character start, and no hit falls inside one). */
static bool lc_utf8(LmSt *st)
{
    const PcrecEnc *enc = pcrec_enc_by_id(st->cx->opt->encoding);
    if (!enc->start_cls) return true;
    for (int b = 0x80; b < 256; b++)
        if (lm_has(st->set, b)) return false;
    return true;
}

/* 7 `exclusion` (D151's strong arm): no byte of L is one P can consume, so
 * a match's L is the first occurrence at or after its start (rust #1354's
 * which-occurrence case is excluded; the arms `factor-free` and
 * `plain-shared` are held, unbuilt). */
static bool lc_exclusion(LmSt *st)
{
    lm_prefix_facts(st);
    for (int k = 0; k < 32; k++)
        if (st->alpha[k] & st->set[k]) return false;
    return true;
}

/* 8 `next-landmark` (non-goal N2): NEXT's row in the world without the walk
 * (the counterfactual read, `pcrec_cand_lmwalk_next_cf`) does not already
 * start from a landmark: none of the run-pinned, offset-set and handoff rows. */
static const char *const lm_next_declines[] = {
    "run-pinned", "run-pinned-bounded", "offset-set", "offset-set-bounded", "handoff",
};

static bool lc_next(LmSt *st)
{
    PcrecLmwalk *lw = st->lw;
    if (!lw->cf_done) pcrec_cand_lmwalk_next_cf(st->cx, lw);
    for (size_t i = 0; i < sizeof lm_next_declines / sizeof lm_next_declines[0]; i++)
        if (!strcmp(lw->cf_tok, lm_next_declines[i])) {
            st->detail = lm_next_declines[i];
            return false;
        }
    return true;
}

/* 9 `rarity` (r5 SLOT-5): the landmark margin against the counterfactual
 * row's start set, K = ŵ + k_hit, ŵ = min(maxw(P), 1/(1 - mass(alphabet P)))
 * the expected walk. */
static bool lc_rarity(LmSt *st)
{
    Ctx *cx = st->cx;
    PcrecLmwalk *lw = st->lw;
    const uint32_t *rate = pcrec_find_byte_rate(cx);
    uint8_t set[256], alpha[256];
    for (int b = 0; b < 256; b++) {
        set[b] = lm_has(st->set, b);
        alpha[b] = lm_has(st->alpha, b);
    }
    unsigned long long h = pcrec_find_set_mass(rate, set);
    unsigned long long m = lw->cf_has_set ? pcrec_find_set_mass(rate, lw->cf_set) : 1000000u;
    unsigned long long pa = pcrec_find_set_mass(rate, alpha);
    long long w = pa >= 1000000u ? -1 : (long long)((1000000u + (1000000u - pa) - 1) / (1000000u - pa));
    long long mw = st->maxw;
    if (w < 0 || (mw >= 0 && mw < w)) w = mw;
    if (w < 0) w = 1000000;   /* unbounded and certain: never admits */
    st->margin = pcrec_landmark_margin(h, m, w + LMWALK_K_HIT_UNMEASURED);
#ifdef PCREC_CAND_TRACE
    if (getenv("PCREC_LMWALK_TRACE"))
        fprintf(stderr, "LMWALK-RARITY\tat=%d\th=%llu\tm=%llu\tpa=%llu\tmaxw=%lld\tw=%lld\tmargin=%lld\n",
                st->at, h, m, pa, mw, w, st->margin);
#endif
    return st->margin > 0;
}

/* 10 `run-test`: no needed run of two bytes or more loses its test. The walk
 * states one byte (`req_walk_set`), so it would look for one `z` where the
 * attempt scan looked for `zz` (review r368 F4: 783 times). Asked of a pattern
 * whose scan-choice row says so (`run`); it goes, with that cell, when the walk
 * tests the whole run (K249's open item). */
static bool lc_run(LmSt *st)
{
    return !pcrec_scan_choice_of(st->cx)->run ||
           pcrec_fact_req_whole_run_stated(st->cx)->whole_len < 2;
}

/* 11 `narrow-place` TEMPORARY (D257): a pattern the window search leaves to
 * the forward scan is not taken here instead. The fact, its reason and what
 * deletes it are `cc_narrow`'s (src/gen/known.c). */
static bool lc_narrow(LmSt *st) { return !pcrec_wide_groups(st->cx); }

/* 12 `machine` (POST): ML built inside the DFA caps; an overflow is a
 * decline, never a refusal. */
static bool lc_machine(LmSt *st) { return st->cx->job->lm_built; }

/* A declared read of a slot's selection: a `CandSlot` on a `CandRoute`. */
typedef struct { int slot; int route; } LmRead;

typedef struct {
    const char *id;
    const char *name;
    CompPhase   phase;
    bool      (*holds)(LmSt *st);
    const LmRead *reads;
    int         nreads;
} LmConj;

/* the one selection read: NEXT on CAND_ROUTE_DFA, made in the world without
 * the walk (`cand_nodes[LOCATE]`'s `under`/`by`) */
static const LmRead lm_next_read[] = { { CAND_SLOT_NEXT, CAND_ROUTE_DFA } };

/* THE TABLE (rev 2 §Admission table, rev 3 order), read in order per
 * candidate; the first failing row is the `why`. */
static const LmConj lmwalk_conj[] = {
    { "finisher-dfa",  "the finisher's route is the DFA",                    CC_PRE,  lc_finisher,  NULL, 0 },
    { "anchored-A",    "the anchored machine is built (the seed's verify)", CC_PRE,  lc_anchored,  NULL, 0 },
    { "branches",      "one top-level branch",                              CC_PRE,  lc_branches,  NULL, 0 },
    { "split",         "a byte class at a top-level concat position with a non-empty prefix", CC_PRE, lc_split, NULL, 0 },
    { "g1",            "the prefix's NFA records no erasure",               CC_PRE,  lc_g1,        NULL, 0 },
    { "utf8-l0",       "byte encoding, or the landmark is ASCII",           CC_PRE,  lc_utf8,      NULL, 0 },
    { "exclusion",     "the prefix can consume no byte of the landmark",    CC_PRE,  lc_exclusion, NULL, 0 },
    { "next-landmark", "NEXT without the walk does not start from a landmark", CC_PRE, lc_next,    lm_next_read, 1 },
    { "rarity",        "the landmark margin against NEXT's start set is positive", CC_PRE, lc_rarity, lm_next_read, 1 },
    { "run-test",      "no needed run whose test the walk would weaken to a byte, on a pattern with a start anchor", CC_PRE, lc_run, NULL, 0 },
    { "narrow-place",  "no groups to fill, or the window search did not decline at its row narrow-place (temporary)", CC_PRE, lc_narrow, NULL, 0 },
    { "machine",       "the reverse machine of the cut fits the DFA caps",  CC_POST, lc_machine,   NULL, 0 },
};
enum { LM_NCONJ = (int)(sizeof lmwalk_conj / sizeof lmwalk_conj[0]) };

bool pcrec_lmwalk_conj_row(int i, const char **id, const char **phase, const char **desc)
{
    if (i < 0 || i >= LM_NCONJ) return false;
    *id = lmwalk_conj[i].id;
    *phase = lmwalk_conj[i].phase == CC_PRE ? "pre" : "post";
    *desc = lmwalk_conj[i].name;
    return true;
}

/* The PRE phase over candidate `at` (-1: none): the index of the first
 * failing row, or LM_NCONJ where every PRE row holds. */
static int lm_walk_pre(LmSt *st, int at)
{
    st->at = at;
    st->detail = NULL;
    st->margin = 0;
    if (at >= 1) pcrec_cls_bits(st->cx, st->el[at], st->set);
    for (int i = 0; i < LM_NCONJ; i++) {
        if (lmwalk_conj[i].phase != CC_PRE) continue;
        if (!lmwalk_conj[i].holds(st)) return i;
    }
    return LM_NCONJ;
}

/* The memo's key holds: the machines the decision read, and row 1's finisher
 * answer (the SEARCH's, never `fit.chosen`: [ENG-TDFA] U4d-ii). */
static bool lm_key_holds(Ctx *cx, const PcrecLmwalk *lw)
{
    const Job *job = cx->job;
    return lw->key_ok == job->anchored_ok && lw->key_st == job->adfa.st &&
           lw->key_n == job->adfa.n && lw->key_fin == pcrec_cand_finisher_dfa(cx) &&
           lw->key_fst == job->dfa.st && lw->key_fn == job->dfa.n &&
           lw->key_ast == job->lm_root;
}

/* Asked before the driver's gate (a LOCATE selection made while the machines
 * are still being built): no decision yet, so the row declines at its POST
 * row, the build it has not seen. Never memoized. */
static const PcrecLmwalk lm_ungated = { .why = "machine" };

const PcrecLmwalk *pcrec_lmwalk(Ctx *cx)
{
    Job *job = cx->job;
    if (!job->lm_root) return &lm_ungated;
    if (job->lmwalk && lm_key_holds(cx, job->lmwalk)) return job->lmwalk;
    PcrecLmwalk *lw = pcrec_arena_alloc(&cx->arena, sizeof *lw);
    memset(lw, 0, sizeof *lw);
    lw->key_ok = job->anchored_ok;
    lw->key_st = job->adfa.st;
    lw->key_n = job->adfa.n;
    lw->key_fin = pcrec_cand_finisher_dfa(cx);
    lw->key_fst = job->dfa.st;
    lw->key_fn = job->dfa.n;
    lw->key_ast = job->lm_root;
    lw->at = -1;
    job->lmwalk = lw;

    LmSt st;
    memset(&st, 0, sizeof st);
    st.cx = cx;
    st.lw = lw;
    st.nel = -lm_flatten(job->lm_root, NULL, 0);
    st.el = pcrec_arena_alloc(&cx->arena, (size_t)st.nel * sizeof *st.el);
    lm_flatten(job->lm_root, st.el, st.nel);

    /* THE CHOICE RULE: every candidate through the PRE rows; the passing one
     * with the largest margin, then the leftmost; else the latest failure
     * (ties leftmost). */
    int worst = -1, worst_at = -1, ncand = 0;
    const char *worst_detail = NULL;
    for (int at = 1; at < st.nel; at++) {
        if (st.el[at]->k != A_CLASS) continue;
        ncand++;
        int f = lm_walk_pre(&st, at);
        if (f == LM_NCONJ) {
            if (lw->at < 0 || st.margin > lw->margin) {
                lw->at = at;
                lw->margin = st.margin;
                memcpy(lw->set, st.set, 32);
            }
            continue;
        }
        if (f > worst) { worst = f; worst_at = at; worst_detail = st.detail; }
    }
    if (!ncand) {
        worst = lm_walk_pre(&st, -1);
        worst_detail = st.detail;
    }
    (void)worst_at;
    /* the cut P·L of the ONE chosen candidate: a fresh spine over R's own
     * elements, a tree the NFA builder walks like any other */
    if (lw->at >= 0) lw->pl = pcrec_spine_build(cx, A_CAT, st.el, lw->at + 1);
    else
        lw->why = worst_detail ? pcrec_sb_fragf(&cx->arena, "%s/%s", lmwalk_conj[worst].id,
                                                worst_detail)
                               : lmwalk_conj[worst].id;
#ifdef PCREC_CAND_TRACE
    /* one record per decision, under its own switch (the CANDTRACE stream is
     * unchanged): the first failing row or the chosen position and margin */
    if (getenv("PCREC_LMWALK_TRACE"))
        fprintf(stderr, "LMWALK\t%s\tat=%d\tmargin=%lld\tnext=%s\n",
                lw->why ? lw->why : "admitted", lw->at, lw->margin,
                lw->cf_done ? lw->cf_tok : "-");
#endif
    return lw;
}

/* THE BUILD GATE (r7 FIX-4): the row's deny is tested FIRST, so under
 * `-fno-landmark-walk` and on every `drop-landmark-walk` retry no row runs
 * (no counterfactual fill, no trace record, no facts mark, no build). The
 * deny's BUILD reader, beside its one SELECTION reader (`cand_select`). */
bool pcrec_lmwalk_admits(Ctx *cx, struct Ast *root)
{
    if (pcrec_opt_has(cx->opt, PCREC_NO_LANDMARK_WALK)) return false;
    /* [CHECKERS] U2e-2 R5 the `landmark` decline row, its ONE home (checkers.md
     * (a), r168 B3): ML is not built, `lm_built` stays false, and the LOCATE
     * row declines through it (answer-free: another row locates) */
    if (pcrec_dfa_site_declines(&cx->job->adfa, PCREC_DSITE_LANDMARK)) return false;
    cx->job->lm_root = root;
    return pcrec_lmwalk(cx)->why == NULL;
}
