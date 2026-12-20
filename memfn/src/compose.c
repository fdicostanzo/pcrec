/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text; no third-party source
 *   (memfn/PROVENANCE.md).
 *
 * memfn/src/compose.c — K2, the composer: the per-artifact state (mf_art),
 * the define/use split (integration.md §14.0), the first-match selection
 * over the arm table, and the artifact-level queries (helpers, includes,
 * stamps, vocabulary). The text of a site is the selected arm's; this file
 * decides only WHICH arm and keeps the handles honest.
 *
 * The table holds the scalar arms R4c, M1b and R4g migrated (ofsskip.c,
 * precheck.c, runcmp.c, pffind.c) above the generic scalar row (generic.c), which
 * applies to every site. Each arm carries its contract (`uses`/`serves`,
 * [MEMFN-ROWCON]); the gate (gate.c) reads it before the arm's predicate
 * and, since N3, ENFORCES: a row whose verdict fails is DECLINED and the
 * walk moves on, a site no row serves is REFUSED naming the fields, and the
 * chosen arm is re-checked at every use, a use it does not serve REFUSED
 * naming the fields (no re-selection: the definition is written).
 */
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"

/* ---- the selection table --------------------------------------------------
 *
 * First passing row wins (the house's first-match idiom). A row the kit
 * adds as a byte-moving change carries its own `--memfn=no-NAME` deny
 * (D144 item 4; the arm's `opt`); the generic row has none, so no deny can
 * leave a site without code (§14.6). The rows above it are the SCALAR ARMS
 * born at R4c's, M1b's and R4g's migrations (integration.md §15, §16, §R4.8):
 * pcrec's offset-skip block, its pre-check, its run compare and its prefilter
 * find, transcribed. They are not byte-moving changes, so they carry no deny
 * of their own: the artifacts they render are the ones pcrec wrote before
 * them, and the identity gates say so (§9.3). The pre-check is one renderer
 * as three rows (N3's split, by handoff and by what ret_pred names:
 * precheck.c), each with its own contract; the third, R-15's
 * `precheck_assign_byte`, is the first row with a deny of its own (the kit's
 * first scalar options.def row). The prefilter find is
 * two renderers as five rows (split by end_back and the term's offset:
 * pffind.c; M4 added pf_memchr_back, R-7). The MISMATCH (M7, R-8) is ONE
 * renderer (mismatch.c) as two rows: `mismatch_inplace` here for the
 * in-place fold, the generic row for the exact and expression folds. */
static const arm *const arms[] = {
    &ofsskip_arm,
    &precheck_arm,
    &precheck_assign_arm,
    &precheck_assign_byte_arm,
    &runcmp_arm,
    &pf_memchr_arm,
    &pf_memchr_bounded_arm,
    &pf_walk_arm,
    &pf_walk_bounded_arm,
    &pf_memchr_back_arm,
    &mismatch_inplace_arm,
    &generic_arm,
};

/* ---- the shared walk ------------------------------------------------------
 *
 * The kit's one first-match walk (kit.h `kit_walk`; integration.md
 * §R4.9.2.3), over every table the kit selects from. Per row of the asked
 * slot, in table order: a denied row is skipped (DENIED: its `MF_D_*` bit in
 * the art's denies, or, R4e' batch 1, `no-<its options.def name>` in the
 * site's `--memfn=` string); the gate reads the row's contract before its
 * predicate ([MEMFN-ROWCON] N3, row_contracts.md §2) and a failing row is
 * DECLINED, its predicate not asked (a trace build asks it anyway, so the
 * record can say whether the gate MOVED the selection); a row whose predicate
 * holds is CHOSEN. `kit_ask` asks ONE named row the same questions (a
 * PREFIX row's named rungs, §R4.9.2.3 "the ladder"). */

/* kit.h. The walk's one deny test (walk_row reads it, and so does an asker
 * that names why its table's row was not chosen: presence.c kit_pc_ask). */
int kit_row_denied(const kit_table *t, size_t i, const gate_in *in, uint64_t denies)
{
    uint64_t d = t->deny ? t->deny(i) : 0;
    return (d & denies) || (t->opt && in->s && kit_opt_denied(in->s->opts, t->opt(i)));
}

/* One row's verdict: 1 CHOSEN, 0 not (traced either way). `mc`/`mv` record
 * the first row the gate moved the selection off (trace only). */
static int walk_row(const kit_table *t, size_t i, const gate_in *in, unsigned gphases,
                    uint64_t denies, const void *x, const gate_tctx *tc,
                    gate_verdict *why, const gate_contract **mc, gate_verdict *mv)
{
    const gate_contract *c = t->ct(i);
    if (kit_row_denied(t, i, in, denies)) {
        gate_trace_row(tc, c, "DENIED", (t->deny ? t->deny(i) : 0) & denies, NULL);
        return 0;
    }
    gate_verdict v = gate_check(c, gphases, in);
    if (v.r1 | v.r2) {
        int held = GATE_TRACING && t->holds(i, x);
        if (held && !*mc) { *mc = c; *mv = v; }
        gate_trace_row(tc, c, held ? "DECLINED:PRED_HOLDS" : "DECLINED", 0, &v);
        *why = v;
        return 0;
    }
    if (t->holds(i, x)) {
        gate_trace_row(tc, c, "CHOSEN", 0, &v);
        gate_trace_end(tc, c, &v, *mc, mv);
        return 1;
    }
    gate_trace_row(tc, c, "PRED_FALSE", 0, &v);
    return 0;
}

size_t kit_walk(const kit_table *t, int slot, const gate_in *in, unsigned gphases,
                uint64_t denies, const void *x, const gate_tctx *tc,
                gate_verdict *why)
{
    size_t any = 0;
    for (size_t i = 0; i < t->n && !any; i++)
        any = !t->slot || t->slot(i) == slot;
    if (!any) return t->n;              /* nothing to ask: no selection */
    const gate_contract *mc = NULL;     /* trace only: the row the gate moved off */
    gate_verdict mv = { 0, 0 };
    gate_trace_sel(tc);
    for (size_t i = 0; i < t->n; i++) {
        if (t->slot && t->slot(i) != slot) continue;
        if (walk_row(t, i, in, gphases, denies, x, tc, why, &mc, &mv)) return i;
    }
    gate_trace_end(tc, NULL, why, mc, &mv);
    return t->n;
}

int kit_ask(const kit_table *t, size_t i, const gate_in *in, unsigned gphases,
            uint64_t denies, const void *x, const gate_tctx *tc, gate_verdict *why)
{
    const gate_contract *mc = NULL;
    gate_verdict mv = { 0, 0 }, own = { 0, 0 };
    if (!why) why = &own;
    gate_trace_sel(tc);
    if (walk_row(t, i, in, gphases, denies, x, tc, why, &mc, &mv)) return 1;
    gate_trace_end(tc, NULL, why, mc, &mv);
    return 0;
}

/* Row `a`'s predicate columns over the site and its define hooks. */
static int arm_holds(const arm *a, const mf_site *s, const mf_hooks *def)
{
    return (!a->miss_leaves || s->on_miss_leaves) && a->applies(s, def);
}

#define NARMS (sizeof arms / sizeof arms[0])

static const gate_contract *arm_ct(size_t i)
{
    return arms[i]->ct;
}

/* `x` is the walk's gate_in: the site and its define hooks. */
static int arm_row_holds(size_t i, const void *x)
{
    const gate_in *in = x;
    return arm_holds(arms[i], in->s, in->h);
}

/* Row i's options.def name (NULL: no deny). */
static const char *arm_opt(size_t i)
{
    return arms[i]->opt;
}

static const kit_table arm_table = { "arms", NARMS, arm_ct, NULL, NULL, arm_row_holds, arm_opt };

/* The first row the gate passes AND whose predicate holds (kit_walk). NULL
 * when no row serves; `*why` is then the last declined row's verdict (the
 * generic row's, the table's total fallback; on a ROUTED pick, its arm's
 * own), whose fields the refusal names; `*row` the routed finder row, or
 * NULL where the site walks, and `*ren` the search renderer row whose arm
 * renders its pick (NULL where none does). `gphases` is what the gate reads in this walk: MF_PH_DEFINE for
 * mf_define; MF_PH_DEFINE | MF_PH_USE for a one-call entry (mf_emit), which
 * holds the use hooks at selection time, so a row whose use-time fields the
 * hooks fail to serve is DECLINED here instead of chosen and then refused by
 * mf_use's re-check. The trace still labels the walk `define`. A row with an
 * `opt` is DENIED by `no-<opt>` in the site's `--memfn=` string (kit_walk). */
static const char *site_check(const mf_site *s);

static const arm *select_arm(const mf_art *art, const mf_site *s,
                             const mf_hooks *def, unsigned gphases,
                             gate_verdict *why, int quiet, const char **row,
                             const ren_key **ren)
{
    gate_in in = { .s = s, .h = def };
    gate_tctx tc = { art, "arms", art->nsites + 1, MF_PH_DEFINE, &in, 0, quiet, 0, NULL };
    /* R17-b' B2 (r17b_prime.md §1.6): a site T-FIND decides (fd_find, the
       one walk; span_pick 1e) renders the deciding row's pick through the
       arm its renderer row names, asked on its own (deny, gate, predicate);
       a pick its arm does not serve, or no renderer row names, is REFUSED
       (no fall-back to the walk below, which could render another form under
       the deciding row's name). Everything else walks. */
    const char *rid = NULL;
    *row = NULL;
    *ren = NULL;
    /* R-26.3: a REPORT site's candidate is the answer, and since D172 S3 the
       window family is its one renderer (window.c's E-find row: its statement
       is a window site's). An old-field statement of one (terms in `pred`) is
       refused here, before any walk: no row was written for one */
    if (s->site_kind == MF_SK_REPORT) return NULL;
    fd_form pick;
    /* `rid` is set where a row decides or a refusal is named (kit.h): either
       way no walk follows; only a decided pick is looked up and rendered */
    int fa = fd_find(art, s, def, NULL, E_STMT, quiet, &pick, &rid);
    /* the arm the search renderer table's E-stmt row names (window.c): none
       for a pick the frame does not render */
    const ren_key *rk = fa == FD_DECIDED ? wf_stmt_row(s, pick) : NULL;
    const arm *ra = rk ? wf_ren_arm(rk) : NULL;
    *row = rid;
    *ren = rk;
    if (rid) {
        for (size_t i = 0; ra && i < NARMS; i++)
            if (arms[i] == ra)
                return kit_ask(&arm_table, i, &in, gphases, art->denies, &in, &tc, why)
                       ? ra : NULL;
        return NULL;
    }
    size_t i = kit_walk(&arm_table, 0, &in, gphases, art->denies, &in, &tc, why);
    return i < NARMS ? arms[i] : NULL;
}

/* 1 iff site `s` is in the vocabulary and the walk above (the finder's routed
 * pick included) chooses a row for it under the gate's `gphases`: asked
 * quietly, writing nothing (the window family's Table E, window.c: a plan
 * renders through today's row only where today's row serves its frame). */
int kit_legacy_serves(const mf_art *art, const mf_site *s, const mf_hooks *def,
                      unsigned gphases)
{
    gate_verdict why = { 0, 0 };
    const char *rid;
    const ren_key *ren;
    return !site_check(s) && select_arm(art, s, def, gphases, &why, 1, &rid, &ren) != NULL;
}

static const char *pres_layout_check(const mf_art *art, const mf_site *s, const mf_class *c);

/* The arm the define renders translated site `s` with (kit.h), refused as
 * ask_sel refuses a site no window plan states: the composer's walk is
 * select_arm's second caller beside kit_legacy_serves (plan_frame.md §4.1,
 * E-stmt's map from arm to pick). Quiet, writing nothing. */
const arm *kit_legacy_arm(const mf_art *art, const mf_site *s, const mf_hooks *def,
                          unsigned gphases, const char **rid)
{
    gate_verdict why = { 0, 0 };
    const ren_key *ren;
    mf_class cls;
    const char *pw;
    *rid = NULL;
    if (site_check(s) || s->denies != art->denies) return NULL;
    const arm *row = select_arm(art, s, def, gphases, &why, 1, rid, &ren);
    memset(&cls, 0, sizeof cls);
    /* the verdict only (r45_reply.md §5): no rows are kept, and an old-field
       FIND keeps the clip, so kit_class gains no refusal here */
    const kit_proof_st verdict = { NULL, 0, NULL };
    if (!row || kit_class(row, s, &cls, &verdict) ||
        fd_pres(art, art->nsites + 1, s, FD_PRES_QUIET, &cls, &pw) ||
        (s->npspan && pres_layout_check(art, s, &cls)))
        return NULL;
    return row;
}

/* ---- the form CLASS (r17b_prime.md §4.5; MF_SITE_ABI 12, 13, 18) ---------
 *
 * What row `a`'s text for site `s` proves, as facts (D157): every row today
 * writes a search text (exists 1: NONE is not built, F0 lands at B5); its
 * libc column; and, on a FIND, per offset d in [MF_PROOF_LO, MF_MAX_FWD),
 * the bytes every candidate's byte at d lies in (proven[], MF_CLASS_V 5,
 * R-26.4): the intersection over the terms THE ROW TESTS of span 0 (or a
 * context stop), at each position each reads (a SET
 * term's set, a RUN term's position under its mask), all ones where no
 * tested term reads d or the op yields no candidate; proven0 and proven_prev
 * are its d = 0 and d = -1 rows, copied. Which
 * terms it tests is the row's declared `tests` (R-25): a term the row may
 * skip proves nothing, whatever pcrec states it needs. One function serves
 * the define (site_rec.cls, mf_defined) and the query (mf_ask), so the two
 * agree by construction on one selection; the checks that do not share it
 * are G2's query family, the fixtures' independent oracle and
 * tests/memfn/proven_check.c. */

/* 1 iff row `a`'s text tests term `t` of predicate `p` at every candidate,
 * read off the row's declared `tests`: the one place that value is read. */
static int row_tests(const arm *a, const mf_pred *p, const mf_term *t)
{
    return a->tests == ARM_TESTS_EVERY ||
           (a->tests == ARM_TESTS_REQUIRED && t->need == MF_REQUIRED &&
            p->need == MF_REQUIRED);
}

/* Intersects the bytes term `t` admits at each of its positions in [dlo,
 * dhi] into the per-offset proof `pv` (the class's rows, row 0 = offset
 * `base`), clipped to its range: a SET term's set at its offset, a RUN term's
 * position j under its mask at offset + j (R-26.4). An old-field FIND term's
 * text tests exactly its stated positions, so the clip at MF_MAX_FWD is
 * conservative (nothing proven there) and is kept (r45_reply.md §1). */
static void term_prove(const mf_term *t, long dlo, long dhi, uint8_t (*pv)[32], long base)
{
    long len = t->kind == MF_T_RUN ? (long)t->run_len : t->kind == MF_T_SET ? 1 : 0;
    if (t->kind == MF_T_RUN && !t->run) return;
    for (long j = 0; j < len; j++) {
        long d = (long)t->offset + j;
        if (d < MF_PROOF_LO || d >= MF_MAX_FWD || d < dlo || d > dhi) continue;
        uint8_t b[32];
        if (t->kind == MF_T_SET) memcpy(b, t->set, 32);
        else kit_run_set(t, (unsigned)j, b);
        for (unsigned i = 0; i < 32; i++) pv[d - base][i] &= b[i];
    }
}

long kit_last_stated(const mf_site *s)
{
    long last = -1;
    for (unsigned i = 0; i < s->nalt && s->alts; i++)
        for (unsigned j = 0; j < s->alts[i].nspan; j++) {
            const mf_wspan *sp = &s->alts[i].spans[j];
            if (sp->len && (long)sp->start + sp->len - 1 > last)
                last = (long)sp->start + sp->len - 1;
        }
    if (s->nalt) return last;
    for (unsigned t = 0; t < s->pred.nterm && t < MF_MAX_TERM; t++) {
        const mf_term *tm = &s->pred.term[t];
        long len = tm->kind == MF_T_RUN ? (long)tm->run_len : tm->kind == MF_T_SET ? 1 : 0;
        if (len && (long)tm->offset + len - 1 > last) last = (long)tm->offset + len - 1;
    }
    return last;
}

/* The proof range's least END (one past its last row) for a site whose last
 * stated offset is `last_s`: one past the statement's following offset,
 * clipped to MF_MAX_FWD, and never below 1 (rows -1 and 0, the copies, always
 * lie inside). THE MINIMUM's one spelling: mf_rows_need sizes the caller's
 * storage by it and kit_proof_open's R-short checks against it (review r27
 * HOUSE-2). */
static long proof_min_end(long last_s)
{
    long end = last_s + 2 < MF_MAX_FWD ? last_s + 2 : MF_MAX_FWD;
    return end < 1 ? 1 : end;
}

const char *kit_proof_open(mf_class *out, long last_s, long tested_lo, long last_t,
                           int check_out, const kit_proof_st *st, uint8_t (**w)[32])
{
    *w = NULL;
    out->proof = NULL;
    out->proof_n = 0;
    /* (R-out) a TESTED offset outside the range is refused, never clipped */
    if (check_out && (tested_lo < MF_PROOF_LO || last_t >= MF_MAX_FWD))
        return "a tested offset lies outside the proof range [MF_PROOF_LO, MF_MAX_FWD) "
               "(R-45 R-out)";
    long end = last_s + 2 > last_t + 1 ? last_s + 2 : last_t + 1;
    if (end > MF_MAX_FWD) end = MF_MAX_FWD;
    if (end < 1) end = 1;           /* rows -1 and 0 always lie inside: the copies */
    /* (R-short) THE SELF-CHECK: the range reaches one past the statement. It
       shares its source with `end` (the kit checking its own computation) */
    if (end < proof_min_end(last_s))
        return "the proof range ends before the statement's following offset";
    uint32_t n = (uint32_t)(end - MF_PROOF_LO);
    uint8_t (*rows)[32] = NULL;
    if (st && st->rows) {
        if (n > st->cap)            /* (R-cap) */
            return "the proof range needs more rows than the caller's storage holds "
                   "(R-45 R-cap)";
        rows = st->rows;
    } else if (st && st->a) {
        rows = st->a->alloc(st->a->u, (size_t)n * 32);
        if (!rows) return "out of memory";
    } else if (st) {
        return NULL;                /* the verdict only */
    } else {
        return "the proof range has no storage (a NULL `rows`)";
    }
    memset(rows, 0xFF, (size_t)n * 32);
    out->proof = (const uint8_t (*)[32])rows;
    out->proof_n = n;
    *w = rows;
    return NULL;
}

void kit_proof_close(mf_class *out)
{
    long i0 = 0 - MF_PROOF_LO, im = -1 - MF_PROOF_LO;
    if (out->proof && (uint32_t)i0 < out->proof_n) memcpy(out->proven0, out->proof[i0], 32);
    else memset(out->proven0, 0xFF, 32);
    if (out->proof && (uint32_t)im < out->proof_n) memcpy(out->proven_prev, out->proof[im], 32);
    else memset(out->proven_prev, 0xFF, 32);
}

int kit_class_same(const mf_class *x, const mf_class *y)
{
    if (x->proof_n != y->proof_n) return 0;
    for (uint32_t i = 0; i < x->proof_n; i++)
        if (memcmp(x->proof[i], y->proof[i], 32)) return 0;
    mf_class a = *x, b = *y;        /* the by-value members: a pointer is
                                       never compared */
    a.proof = b.proof = NULL;
    return !memcmp(&a, &b, sizeof a);
}

const char *kit_class(const arm *a, const mf_site *s, mf_class *out, const kit_proof_st *st)
{
    memset(out, 0, sizeof *out);
    out->v = MF_CLASS_V;
    out->exists = 1;
    out->libc_free = !a->libc;
    out->includes = a->includes;
    const char *why = NULL;
    if (s->op == MF_OP_FIND && a->tests == ARM_TESTS_UNSTATED) {
        why = "the row states no `tests` (which terms its text tests), so its "
              "class cannot say what a candidate's bytes are (R-25)";
    } else if (s->op == MF_OP_FIND) {
        /* THE PER-OFFSET PROOF (MF_CLASS_V 5, R-26.4): every candidate satisfies
           the site's predicate (span 0, or a context stop), so each term the
           row TESTS proves its bytes at every position it reads. A proving
           class: its rows over the proof range (MF_CLASS_V 11); the old-field
           term's tested set is its stated one, so no R-out (the clip) */
        long last = kit_last_stated(s);
        uint8_t (*rows)[32];
        if ((why = kit_proof_open(out, last, 0, last, 0, st, &rows))) {
            memset(out, 0, sizeof *out);
            return why;
        }
        for (unsigned t = 0; rows && t < s->pred.nterm && t < MF_MAX_TERM; t++)
            if (row_tests(a, &s->pred, &s->pred.term[t]))
                term_prove(&s->pred.term[t], MF_PROOF_LO, MF_PROOF_LO + (long)out->proof_n - 1,
                           rows, MF_PROOF_LO);
    }
    /* proven0 and proven_prev are COPIES (kit_proof.md §4.2), equal by
       construction */
    kit_proof_close(out);
    return why;
}

const gate_contract *kit_arm_contract(size_t i)
{
    return i < NARMS ? arms[i]->ct : NULL;
}

/* ---- the per-site vocabulary rules ----------------------------------------
 *
 * NULL iff the site is one the vocabulary describes, else why not. These
 * are the contract's rules, not an arm's: every arm renders every site that
 * passes, the generic row included (§8.2 "Totality"). (op, handoff, term
 * kinds) is mf_vocab_has's table; the form follows from the handoff. */

/* 1 iff `v` names a member of an enum whose members run 0..last: a field
 * outside its enum is refused like any other shape outside the vocabulary,
 * never given some reading (F3). */
static int in_enum(unsigned v, unsigned last)
{
    return v <= last;
}

/* 1 iff the predicate's position ranking (mf_pred.rank_*, D157) is one the
 * contract describes, else 0 with *why: rank_n 0, or at most MF_RANK_MAX
 * DISTINCT positions of the RUN term plan_hint names. Only entries below
 * rank_n are read. The order and the rates are pcrec's facts and are not
 * checked here; a kit form that reads a ranking (vrun.c) reads only these
 * validated entries. */
static int rank_ok(const mf_pred *p, const char **why)
{
    if (p->rank_n == 0) return 1;
    if (p->rank_n > MF_RANK_MAX) { *why = "rank_n > MF_RANK_MAX"; return 0; }
    if (p->plan_hint >= p->nterm || p->term[p->plan_hint].kind != MF_T_RUN) {
        *why = "a position ranking whose plan_hint names no RUN term";
        return 0;
    }
    const mf_term *t = &p->term[p->plan_hint];
    if (p->rank_n > t->run_len) { *why = "rank_n > the RUN term's run_len"; return 0; }
    for (unsigned i = 0; i < p->rank_n; i++) {
        if (p->rank_pos[i] >= t->run_len) {
            *why = "a ranked position outside its RUN term";
            return 0;
        }
        for (unsigned j = 0; j < i; j++)
            if (p->rank_pos[j] == p->rank_pos[i]) {
                *why = "a position ranked twice";
                return 0;
            }
    }
    return 1;
}

/* Adds the term kinds one predicate uses to *kinds (MF_TK_* bits); 0 if a
 * term is malformed or its ranking is (sets *why). */
static int pred_kinds(const mf_pred *p, uint32_t *kinds, const char **why)
{
    if (p->nterm == 0) { *why = "a predicate with no terms (nterm 0)"; return 0; }
    if (p->nterm > MF_MAX_TERM) { *why = "nterm > MF_MAX_TERM"; return 0; }
    if (!in_enum(p->need, MF_OPTIONAL)) { *why = "predicate need outside mf_need"; return 0; }
    if (p->need == MF_NEED_UNSTATED) {
        *why = "predicate need UNSTATED (`need`: 0 is no need, MF_SITE_ABI 13)";
        return 0;
    }
    for (unsigned t = 0; t < p->nterm; t++) {
        const mf_term *tm = &p->term[t];
        if (tm->offset < -MF_MAX_BACK) { *why = "term offset < -MF_MAX_BACK"; return 0; }
        if (!in_enum(tm->need, MF_OPTIONAL)) { *why = "term need outside mf_need"; return 0; }
        if (tm->need == MF_NEED_UNSTATED) {
            *why = "term need UNSTATED (`need`: 0 is no need, MF_SITE_ABI 13)";
            return 0;
        }
        if (tm->kind == MF_T_SET) {
            *kinds |= MF_TK_SET;
        } else if (tm->kind == MF_T_RUN) {
            if (tm->run_len == 0) { *why = "RUN term of length 0"; return 0; }
            if (!tm->run) { *why = "RUN term without bytes"; return 0; }
            *kinds |= MF_TK_RUN;
        } else if (tm->kind == MF_T_REF) {
            *kinds |= MF_TK_REF;    /* its operands are hooks: no data to check */
        } else {
            *why = "unknown term kind";
            return 0;
        }
    }
    return rank_ok(p, why);
}

/* SKIP's predicate rule, NULL iff it holds. RULED Q-G2-9: one SET term at
 * offset 0 (the candidate's own byte). RULED Q-R10-2 (MF_SITE_ABI 8): an
 * ADVANCE may be STRIDED, W = nterm SET terms, every one REQUIRED, term i at
 * offset i (one step of W contiguous positions), and then forward only
 * (no customer reads a strided run backward, D77). At W = 1 the rule is
 * Q-G2-9's, unchanged. */
static const char *skip_check(const mf_site *s)
{
    const mf_pred *p = &s->pred;
    if (s->handoff != MF_H_ADVANCE || p->nterm == 1) {
        if (p->nterm != 1 || p->term[0].kind != MF_T_SET)
            return "SKIP takes exactly one SET term (`pred`): only an ADVANCE may stride";
        if (p->term[0].offset != 0)
            return "SKIP's SET term is at offset 0 (the candidate's own byte)";
        return NULL;
    }
    for (unsigned t = 0; t < p->nterm; t++) {
        const mf_term *tm = &p->term[t];
        if (tm->kind != MF_T_SET)
            return "a strided ADVANCE's terms are SET terms (`pred`)";
        if (tm->offset != (int32_t)t)
            return "a strided ADVANCE's term i sits at offset i (`pred`)";
        if (tm->need != MF_REQUIRED)
            return "a strided ADVANCE's terms are REQUIRED (`pred`)";
    }
    if (s->reverse)
        return "a strided ADVANCE (nterm > 1) has no reverse reading (`reverse`)";
    return NULL;
}

/* The declaration point's rule (W4, MF_SITE_ABI 11; setfind.md §7.1): 0 or
 * 1. (W0-W2, the window fields, left the site at D172 S2 commit 6.) */
static const char *window_check(const mf_site *s)
{
    if (s->decl_point > 1) return "`decl_point` is not 0 or 1";
    return NULL;
}

/* THE PRESENCE CLASS's rules (MF_SITE_ABI 16, R17-b' B3a; r17b_prime.md
 * §4.1, window_contract C-1/C-2), NULL iff they hold. Every predicate the
 * site renders from (`pred`, `preds[]`) states no class, no `omin` and no
 * member order: those are a presence span's facts. A presence span (an entry
 * of `pspans`, an ALL_PRESENT site's only) is PRESENCE, states no `omax`
 * (C-1), a need, and is either a MEMBER (one SET term of one byte, an `omin`
 * >= 0, a member order; since MF_SITE_ABI 31 after a context of w terms,
 * pres_member_ctx) or, LAST and at most once, THE RUN (MF_SITE_ABI 27:
 * its positions one window statement, `nterm` 0, an `omin` of either sign;
 * memfn.h mf_pred's THE RUN paragraph; every constant a true fact, refused
 * where it is not). `ctx_exact` is a pspans entry's only (MF_SITE_ABI 31).
 * `head_max` is an ALL_PRESENT site's. */
static const char *pres_pred_clear(const mf_pred *p)
{
    if (p->span_class || p->omin || p->member_order || p->ctx_exact)
        return "a rendered predicate states a presence class (`span_class`, `omin`, "
               "`member_order` or `ctx_exact`): only an `pspans` entry is a presence span";
    return NULL;
}

/* The site's own predicate: span 0's class (BOUNDED, or CONTEXT on a context
 * stop) is R-26's (kit_proof_check), so only the presence facts are held
 * here (MF_SITE_ABI 18). */
static const char *pres_span0_clear(const mf_pred *p)
{
    if (p->span_class == MF_SPAN_PRESENCE || p->omin || p->member_order || p->ctx_exact)
        return "a rendered predicate states a presence class (`span_class`, `omin`, "
               "`member_order` or `ctx_exact`): only an `pspans` entry is a presence span";
    return NULL;
}

/* THE RUN's statement (MF_SITE_ABI 27; span_runs_sheet.md §2.1): pspans[i]
 * of site `s`, NULL iff it is the run's set form. Each constant is a true
 * fact the kit reads, refused where it is not. Since MF_SITE_ABI 31 (R-55
 * LC-1a, landctx_design.md rev 3.1 "The statement") the span may state a
 * CONTEXT of w = -`start` positions (0..MF_MAX_BACK) before position 0, so
 * the run's OWN length is L = `len` + `start`: the 2-position floor is L's
 * (kit_run_decide and run_part_terms read the run's own positions), the
 * MF_WSPAN_POS cap the whole span's (the host's storage is `len` entries),
 * and the core, set and table rules cover every span index, the context's
 * included. */
static const char *pres_run_check(const mf_site *s, unsigned i)
{
    const mf_pred *p = &s->pspans[i];
    if (i + 1 != s->npspan)
        return "the run presence span (`nterm` 0 or a window statement) is the LAST of "
               "`pspans`, at most one (MF_SITE_ABI 27)";
    if (p->nterm)
        return "the run presence span states no term (`nterm` 0: its positions are its "
               "window statement, MF_SITE_ABI 27)";
    if (!in_enum(p->need, MF_OPTIONAL) || p->need == MF_NEED_UNSTATED)
        return "the run presence span's `need` UNSTATED or outside mf_need";
    if (p->member_order) return "the run presence span states no `member_order`";
    if (p->nalt != 1 || !p->alts)
        return "the run presence span states ONE window statement (`nalt` 1, `alts`)";
    if (p->wfloor != MF_WFLOOR_SUBJECT)
        return "the run presence span's floor is the SUBJECT (`wfloor`)";
    const mf_walt *a = &p->alts[0];
    if (a->entry != MF_ENTRY_NONE || a->nspan != 1 || !a->spans)
        return "the run presence span's statement is ONE span with no entry fact "
               "(`entry` NONE, `nspan` 1)";
    const mf_wspan *w = &a->spans[0];
    if (w->start > 0)
        return "the run presence span's positions are occurrence-relative (`start` 0, or "
               "-w where it states a context)";
    if (w->start < -MF_MAX_BACK)
        return "the run presence span states a context deeper than MF_MAX_BACK (`start` "
               "below -MF_MAX_BACK)";
    if ((int32_t)w->len + w->start < 2)
        return "the run presence span's OWN length (`len` + `start`) is below 2";
    if (w->len > MF_WSPAN_POS)
        return "the run presence span is at most MF_WSPAN_POS positions (`len`)";
    if (p->ctx_exact >> -w->start)
        return "the run presence span marks a position outside its context EXACT "
               "(`ctx_exact` bit at or above w = -`start`)";
    if (w->verify != MF_VERIFY_NO)
        return "the run presence span's verify fact is NO (the host's exact finish follows)";
    if (w->core != MF_CORE_STATED || w->core_lo != 0 || w->core_len != w->len)
        return "the run presence span's core is STATED over every position (every "
               "successful attempt holds the whole run inside the subject)";
    for (unsigned j = 0; j < w->len; j++) {
        if (w->table_ref[j]) return "a run presence position offers no table (`table_ref` 0)";
        unsigned m = kit_pos_count(w->set[j]);
        if (!m)
            return "a run presence position states the EMPTY set (the span would never hold, "
                   "D187)";
    }
    return NULL;
}

/* A MEMBER's CONTEXT (MF_SITE_ABI 31, R-55 LC-1a; memfn.h THE PRESENCE
 * CLASS): its terms before the last, w = `nterm` - 1 of them (0..
 * MF_MAX_BACK), each ONE position (a SET term), OPTIONAL, at offset -w + i
 * (ascending, contiguous to -1), a non-empty set offering no table, and
 * `ctx_exact` marking none at or above w. NULL iff they hold. The own term
 * (term[w]) is kit_presence_check's. PRECONDITION `nterm` >= 1 (so w does
 * not wrap): kit_presence_check routes an `nterm` 0 entry to the run's rules
 * (pres_run_check) and calls this only on a member. */
static const char *pres_member_ctx(const mf_pred *p)
{
    unsigned w = p->nterm - 1u;
    if (w > MF_MAX_BACK)
        return "a member presence span states a context deeper than MF_MAX_BACK (`nterm` "
               "over MF_MAX_BACK + 1)";
    for (unsigned i = 0; i < w; i++) {
        const mf_term *t = &p->term[i];
        if (t->kind != MF_T_SET)
            return "a member presence span's context term is ONE position (a SET term, "
                   "`term` before its own)";
        if (t->offset != (int32_t)i - (int32_t)w)
            return "a member presence span's context terms sit at offsets -w..-1, ascending "
                   "and contiguous (`term` offset)";
        if (t->need != MF_OPTIONAL)
            return "a member presence span's context term is OPTIONAL (`term` need)";
        if (t->table_ref)
            return "a member presence span's context term offers no table (`table_ref` 0)";
        if (!kit_pos_count(t->set))
            return "a member presence span's context term states the EMPTY set (the span "
                   "would never hold, D187)";
    }
    if (p->ctx_exact >> w)
        return "a member presence span marks a position outside its context EXACT "
               "(`ctx_exact` bit at or above w = `nterm` - 1)";
    return NULL;
}

const char *kit_presence_check(const mf_site *s)
{
    const char *why = pres_span0_clear(&s->pred);
    for (unsigned i = 0; !why && s->preds && i < s->npred; i++)
        why = pres_pred_clear(&s->preds[i]);
    if (why) return why;
    const mf_pres_proof *pf = &s->pres_proof;
    int proof_zero = !pf->byte && !pf->stop && !pf->run && !pf->stated;
    if (s->op != MF_OP_ALL_PRESENT) {
        if (s->npspan || s->pspans)
            return "`pspans` is for an ALL_PRESENT site only (the pre-check composite)";
        if (s->head_max) return "`head_max` is for an ALL_PRESENT site only";
        if (!proof_zero) return "`pres_proof` is for an ALL_PRESENT site only";
        return NULL;
    }
    if (s->npspan > MF_MAX_PRES) return "npspan > MF_MAX_PRES";
    if (s->npspan && !s->pspans) return "`npspan` without `pspans`";
    if (!s->npspan && s->pspans) return "`pspans` without `npspan`";
    /* THE START SEARCH'S PROOF (MF_SITE_ABI 17, R17-b' B3b): a fact P2
       reads, stated wherever presence spans are, and nowhere else; its
       UNSTATED zero is refused, never read as "byte 0 proven" */
    if (s->npspan && pf->stated != 1)
        return pf->stated ? "`pres_proof.stated` is not 0 or 1"
                          : "a site stating presence spans leaves `pres_proof` UNSTATED "
                            "(`stated` 0: P2 reads it, MF_SITE_ABI 17)";
    if (!s->npspan && !proof_zero)
        return "`pres_proof` is stated only where presence spans are (`pspans`)";
    if (s->npspan && (pf->byte < -1 || pf->byte > 255 || pf->stop > 1 || pf->run > 1 ||
                      (pf->byte < 0 && (pf->stop || pf->run))))
        return "`pres_proof` outside its facts (`byte` -1..255; `stop`, `run` 0 or 1, "
               "and 0 where no byte is proven)";
    if (s->head_max && s->handoff != MF_H_ASSIGN)
        return "`head_max` is stated only where the site ASSIGNs its landmark";
    for (unsigned i = 0; i < s->npspan; i++) {
        const mf_pred *p = &s->pspans[i];
        uint32_t kinds = 0;
        if (p->span_class != MF_SPAN_PRESENCE)
            return p->span_class == MF_SPAN_UNSTATED
                 ? "a `pspans` entry leaves `span_class` UNSTATED (0 is no class)"
                 : "a `pspans` entry states a class other than PRESENCE (`span_class`; "
                   "BOUNDED and CONTEXT are reserved)";
        if (p->plan_hint != MF_NO_PRED || p->plan_pos || p->fn_ref || p->rank_n)
            return "a presence span carries no plan (`plan_hint`, `plan_pos`, `fn_ref`, "
                   "`rank_n`): the ports decide it";
        if (p->nterm == 0 || p->nalt) {         /* THE RUN (MF_SITE_ABI 27) */
            if ((why = pres_run_check(s, i))) return why;
            continue;
        }
        if ((why = pres_member_ctx(p))) return why;
        if (!pred_kinds(p, &kinds, &why)) return why;
        if (p->alts || p->wfloor)
            return "a member presence span states no window (`alts`, `wfloor`: the run's "
                   "set form only, MF_SITE_ABI 27)";
        if (p->omin < 0)
            return "a member presence span's `omin` is below the attempt start (only the "
                   "run's may be negative, MF_SITE_ABI 27)";
        const mf_term *t = &p->term[p->nterm - 1];
        if (t->offset != 0) return "a presence span's term sits at offset 0";
        if (t->kind != MF_T_SET)
            return "a member presence span is ONE SET term (MF_SITE_ABI 27: the run is "
                   "stated in set form, `nterm` 0, never as a RUN term)";
        unsigned m = kit_pos_count(t->set);
        if (m != 1) return "a SET presence span is ONE member (PR-5: unpicked)";
        if (p->member_order == 0)
            return "a member presence span leaves `member_order` UNSTATED (0)";
        if (p->member_order != MF_ORDER_UNKNOWN && p->member_order > 256)
            return "`member_order` beyond 256 members";
    }
    return NULL;
}

/* THE PRESENCE LAYOUT (R17-b' B3b; r17b_prime.md §1.4, §1.6): the rendered
 * parts an ALL_PRESENT site's routed PRES links lay out, in chain order:
 *   the HEAD member, one SET term of its byte (REQUIRED, except a LEAD in
 *   front of a stated run, which carries its span's need: speed only on a
 *   DFA-scanned route, §14.5);
 *   the RUN, where its link is tested: ONE FUNC part, the part the kit
 *   DERIVES from the run's span and its reply (MF_SITE_ABI 27; the host
 *   states it with no window and no term, wf_parts_check), and none where
 *   the link is not tested;
 *   the REST, every other verified member, ascending byte, REQUIRED.
 * NULL iff `s->preds` is exactly that, else why not. Since R-38 K38-2 the
 * run half is a STATEMENT rule, not a pick agreement: the host lays out no
 * window, so there is no pick of its own to hold equal (span_runs_sheet.md
 * §2.4); its chain-order clause, the part's index against mf_link.order, is
 * a duplicated slot kept by a check. */
static int part_is_byte(const mf_pred *p, int b, mf_need need)
{
    if (p->nterm != 1 || p->term[0].kind != MF_T_SET || p->term[0].offset || p->fn_ref ||
        p->need != need)
        return 0;
    for (unsigned x = 0; x < 256; x++)
        if (kit_pos_in(p->term[0].set, x) != ((int)x == b)) return 0;
    return 1;
}

static int span_byte(const mf_pred *p)
{
    return kit_pos_first(kit_pres_member_term(p)->set);
}

static const char *pres_layout_check(const mf_art *art, const mf_site *s, const mf_class *c)
{
    (void)art;
    int run = kit_pres_run(s), head = kit_pres_head(s, c), member = 0;
    /* the run is TESTED (part_d.md §2.4 item 4): a declined run's site is
       laid out as a run-less one */
    int trun = run >= 0 && c->pres[run].verify;
    for (unsigned i = 0; i < s->npspan; i++)
        if ((int)i != run && c->pres[i].verify) member = 1;
    if (!trun && member && head < 0)
        return "no run is tested and a member is verified, yet no presence link is the HEAD "
               "(a run-less layout leads with the set's pick)";
    unsigned k = 0;
    if (head >= 0) {
        mf_need need = trun ? (mf_need)s->pspans[head].need : MF_REQUIRED;
        if (k >= s->npred || !part_is_byte(&s->preds[k], span_byte(&s->pspans[head]), need))
            return "its first part is not the HEAD member its presence links lead with";
        k++;
    }
    if (trun) {
        if (k >= s->npred || !s->preds[k].fn_ref)
            return "its run part (the FUNC part the kit derives) is not where the run's "
                   "tested link orders it";
        k++;
    }
    for (unsigned x = 0; x < 256; x++)
        for (unsigned i = 0; i < s->npspan; i++) {
            if ((int)i == run || !c->pres[i].verify || c->pres[i].order != 2 ||
                span_byte(&s->pspans[i]) != (int)x)
                continue;
            if (k >= s->npred || !part_is_byte(&s->preds[k], (int)x, MF_REQUIRED))
                return "its rest parts are not the REST members its presence links verify, "
                       "in ascending byte order";
            k++;
        }
    if (k != s->npred)
        return k ? "it renders a part no presence link verifies (a run part where the "
                   "run's link is not tested, or a second one)"
                 : "no presence link verifies a span (every span proven or dropped): the "
                   "host defines no pre-check there";
    return NULL;
}

/* ---- R-26 (MF_SITE_ABI 18): span 0 and the context stop -----------------
 *
 * kit_proof.md rev 2.1 §4.1; memfn.h's mf_span_class. A forward FIND's
 * `pred` is span 0 (BOUNDED) or a context stop (CONTEXT): a class the
 * window family's translation and G2 write (the renderer interface, D172
 * S2 commit 6), refused UNSTATED. Span 0's prefix facts, the context spans,
 * `absent`/`consumable` and `read_floor` retired at that commit: a context
 * stop's read outside the subject fails its term, the one rule every row
 * renders. */

/* The extent of term `t`: the bytes it reads from its offset. */
static long term_extent(const mf_term *t)
{
    return t->kind == MF_T_RUN ? (long)t->run_len : 1;
}

/* 1 iff every term of `p` reads below the candidate (offset + extent <= 0):
 * a context stop's shape (memfn.h MF_OP_FIND's reads-below FIND). */
static int pred_reads_below(const mf_pred *p)
{
    for (unsigned t = 0; t < p->nterm && t < MF_MAX_TERM; t++)
        if (p->term[t].offset + term_extent(&p->term[t]) > 0) return 0;
    return p->nterm > 0;
}

static const char *kit_proof_check(const mf_site *s)
{
    const mf_pred *p = &s->pred;
    int fwd = kit_window_site(s);
    int bounded = fwd && p->span_class == MF_SPAN_BOUNDED;
    int stop = fwd && p->span_class == MF_SPAN_CONTEXT;

    /* span 0's class on the site's own predicate (an ALL_PRESENT site's is not
       read and states none) */
    if (!in_enum(p->span_class, MF_SPAN_PRESENCE)) return "`span_class` outside mf_span_class";
    if (fwd && !bounded && !stop)
        return p->span_class == MF_SPAN_UNSTATED
             ? "a forward FIND leaves span 0's class UNSTATED (`span_class`: BOUNDED, or "
               "CONTEXT on a context stop; 0 is no class, MF_SITE_ABI 18)"
             : "a forward FIND's `pred` states a class other than BOUNDED or CONTEXT "
               "(`span_class`)";
    if (!fwd && p->span_class)
        return "`span_class` on the `pred` of a site that is not a forward FIND: only "
               "a forward FIND has span 0 or a context stop";
    if (stop && !pred_reads_below(p))
        return "a CONTEXT `pred` reads at or after its candidate: a context stop's every "
               "term reads below it (`span_class`)";

    /* THE REPORT KIND (R-26.3; kit_proof.md §2.5) */
    if (s->site_kind == MF_SK_REPORT) {
        if (!bounded) return "a REPORT site reports span 0's candidate: a BOUNDED span 0";
        if (p->need != MF_REQUIRED) return "a REPORT site's span 0 is REQUIRED (`need`)";
        for (unsigned t = 0; t < p->nterm; t++)
            if (p->term[t].need != MF_REQUIRED)
                return "a REPORT site states every span-0 term REQUIRED (`need`): NONE is "
                       "not a legal reply";
    }
    return NULL;
}

/* THE WALKER KIND's names (MF_SITE_ABI 32, R-54 U1): the kit's one table,
 * designated, read through mf_walker_name (pcrec's trace prints through it).
 * Here rather than in memfn.h beside the enum: a table in the public header
 * would be defined in every includer. */
static const char *const walker_name[] = {
    [MF_WK_UNSTATED] = "UNSTATED", [MF_WK_DFA_STAY] = "DFA_STAY",
    [MF_WK_DFA_EDGE] = "DFA_EDGE", [MF_WK_VM_SPAN] = "VM_SPAN",
};
_Static_assert(sizeof walker_name / sizeof walker_name[0] == MF_WK__COUNT,
               "walker_name names every mf_walker");

const char *mf_walker_name(uint8_t w)
{
    return w < MF_WK__COUNT ? walker_name[w] : "?";
}

/* THE WALKER KIND's refusals (spans_design rev 4 "REFUSALS", r260 F41, F44),
 * NULL iff they hold: an ADVANCE site states its walker, no other site
 * states one, the value is in the enum, an ADVANCE site states no
 * `site_kind` (F32: the walker is its kind), and a STAY walker's site is
 * one position, unbounded, with no caller counter (three facts, three
 * refusals; a kit-declared counter, `count` with `count_by_caller` 0, is
 * legal). "VM_SPAN with `nterm != stride`" is not spelled: the kit's stride
 * IS `pred.nterm` on an ADVANCE site (gate.c cl_stride; r260 F41 (b)). Run
 * by site_check AFTER its vocabulary, handoff and `empty` checks, so every
 * older ADVANCE refusal keeps its reason and named field; a window site,
 * which never reaches site_check, is refused in wf_old_fields. */
static const char *walker_check(const mf_site *s)
{
    if (s->walker >= MF_WK__COUNT) return "`walker` outside mf_walker";
    if (s->handoff == MF_H_ADVANCE && s->walker == MF_WK_UNSTATED)
        return "an ADVANCE site states its `walker` (MF_SITE_ABI 32): UNSTATED is refused";
    if (s->handoff != MF_H_ADVANCE && s->walker != MF_WK_UNSTATED)
        return "`walker` is for an ADVANCE site only (MF_SITE_ABI 32)";
    if (s->handoff == MF_H_ADVANCE && s->site_kind != MF_SK_UNSTATED)
        return "an ADVANCE site states no `site_kind`: its `walker` is its kind (MF_SITE_ABI 32)";
    if (s->walker == MF_WK_DFA_STAY) {
        if (s->pred.nterm != 1) return "a DFA_STAY `walker` reads one position (`pred.nterm` 1)";
        if (s->span_hi != MF_SPAN_UNBOUNDED)
            return "a DFA_STAY `walker` is unbounded (`span_hi` MF_SPAN_UNBOUNDED)";
        if (s->count_by_caller)
            return "a DFA_STAY `walker` counts nothing of the caller's (`count_by_caller` 0)";
    }
    return NULL;
}

static const char *site_check(const mf_site *s)
{
    const char *why = NULL;
    uint32_t kinds = 0;
    if (!in_enum(s->form, MF_FORM_FUNC)) return "form outside mf_form";
    if (!in_enum(s->empty, MF_EMPTY_AT_N)) return "empty outside mf_empty";
    if (!in_enum(s->use, MF_USE_ENTRY)) return "use outside mf_use_kind";
    if (s->use == MF_USE_ENTRY && s->op != MF_OP_ALL_PRESENT)
        return "`use` ENTRY is the presence verdict's: an ALL_PRESENT site only "
               "(MF_VOCAB 4)";
    if (s->end_back > 1) return "end_back is not 0 or 1";
    if (s->on_miss_leaves != 0 && s->on_miss_leaves != 1)
        return "on_miss_leaves is not 0 or 1";
    if (s->on_miss_leaves && s->handoff != MF_H_ON_MISS && s->handoff != MF_H_ASSIGN &&
        s->handoff != MF_H_ON_DIFF)
        return "on_miss_leaves is for an ON_MISS/ASSIGN/ON_DIFF site only";
    if (s->count_by_caller > 1) return "`count_by_caller` is not 0 or 1";
    if (s->count_by_caller && s->handoff != MF_H_ADVANCE)
        return "`count_by_caller` is for an ADVANCE site only (Q-R4h-1 (a))";
    if (!in_enum(s->fold_kind, MF_FOLD_UCP)) return "`fold_kind` outside mf_fold";
    if (!in_enum(s->body, MF_BODY_PARAM)) return "`body` outside mf_body";
    if (s->body == MF_BODY_UNSTATED)
        return "`body` UNSTATED (`body`: 0 is no call mode, MF_SITE_ABI 14)";
    if (!in_enum(s->site_kind, MF_SK_REPORT)) return "`site_kind` outside mf_site_kind";
    if (s->body == MF_BODY_PARAM)
        return "`body` PARAM is reserved for R17-b'' (its mode-expression hook): no "
               "row serves it yet";
    if (s->fold_kind && s->op != MF_OP_MISMATCH)
        return "`fold_kind` is for a MISMATCH site only (Q-R8-4)";
    if (s->op == MF_OP_MISMATCH) {
        /* F8's shape (RULED Q-R8-2/4/5, MF_VOCAB 3): one REQUIRED REF term at
           offset 0, forward over [lo, n), its empty reference EQUAL, and an
           on_miss that leaves the kit's loop */
        const mf_pred *p = &s->pred;
        if (p->nterm != 1 || p->term[0].kind != MF_T_REF)
            return "MISMATCH takes exactly one REF term (`pred`)";
        if (p->term[0].offset != 0 || p->term[0].need != MF_REQUIRED)
            return "MISMATCH's REF term is REQUIRED at offset 0 (`pred`)";
        if (s->reverse) return "MISMATCH has no reverse reading (`reverse`)";
        if (s->end_back) return "MISMATCH reads [lo, n): `end_back` is 0";
        if (s->empty != MF_EMPTY_NOP)
            return "MISMATCH's empty reference is EQUAL: `empty` is NOP";
        if (s->handoff == MF_H_ON_DIFF && s->on_miss_leaves != 1)
            return "ON_DIFF's on_miss must leave the kit's loop (`on_miss_leaves` 1)";
    }
    if (s->op == MF_OP_ALL_PRESENT) {
        if (s->npred && !s->preds) return "ALL_PRESENT without preds";
        for (unsigned i = 0; i < s->npred; i++)
            if (!pred_kinds(&s->preds[i], &kinds, &why)) return why;
        if (s->ret_pred != MF_NO_PRED && s->ret_pred >= s->npred)
            return "ret_pred outside preds";
        /* the handoff is ASSIGN/RETURN iff ret_pred names a pred (§R4.6.1 4) */
        int valued = s->handoff == MF_H_RETURN || s->handoff == MF_H_ASSIGN;
        if (valued != (s->ret_pred != MF_NO_PRED))
            return "ret_pred must be set exactly for RETURN/ASSIGN";
        if (s->reverse) return "ALL_PRESENT has no reverse reading";
    } else if (!pred_kinds(&s->pred, &kinds, &why)) {
        return why;
    }
    if (s->op == MF_OP_SKIP) {
        const char *skip = skip_check(s);
        if (skip) return skip;
    }
    if (!mf_vocab_has(s->op, s->handoff, kinds))
        return "(op, handoff, term kinds) is not in the vocabulary";

    int stmt = s->handoff == MF_H_ASSIGN || s->handoff == MF_H_ON_MISS
            || s->handoff == MF_H_ON_CAND || s->handoff == MF_H_ADVANCE
            || s->handoff == MF_H_ON_DIFF;
    if (stmt != (s->form == MF_FORM_STMT))
        return stmt ? "this handoff is a STMT form" : "this handoff is an EXPR or FUNC form";
    if (s->empty == MF_EMPTY_NOP && s->form != MF_FORM_STMT)
        return "an EXPR or FUNC site cannot write nothing on an empty range";
    if ((s->empty == MF_EMPTY_MISS || s->empty == MF_EMPTY_AT_N) &&
        s->handoff == MF_H_ADVANCE)
        return "ADVANCE has no miss to give an empty range (`empty`)";
    if ((why = walker_check(s))) return why;
    if (s->guard_by_caller) {
        if (!(s->op == MF_OP_VERIFY && s->form == MF_FORM_EXPR))
            return "guard_by_caller is for an EXPR VERIFY only";
        for (unsigned t = 0; t < s->pred.nterm; t++)
            if (s->pred.term[t].offset < 0)
                return "guard_by_caller needs every term offset >= 0";
    }
    if ((why = kit_presence_check(s))) return why;
    if ((why = window_check(s))) return why;
    return kit_proof_check(s);
}

/* ---- mf_art -------------------------------------------------------------- */

/* The set's rows as R-MS1 hands them (memfn.h mf_measures), NULL iff they
 * are, else why not: a `kit.`-owned key, no key twice, every value inside
 * MF_MEASURE_MAX (refused, never clamped: r17b_prime.md §2.5 [D9]), every
 * noise STATED and in shape (MF_SITE_ABI 24, span_cards.md §4.1). */
static const char *measures_check(const mf_measures *ms)
{
    if (ms->nrows && !ms->rows) return "rows missing (nrows > 0, rows NULL)";
    for (uint32_t i = 0; i < ms->nrows; i++) {
        const mf_measure *r = &ms->rows[i];
        if (!r->key || strncmp(r->key, "kit.", 4))
            return "a row whose key is not the kit's (`kit.`): pcrec hands the kit "
                   "its own rows only (R-MS1)";
        if (r->value_e6 > MF_MEASURE_MAX || r->value_e6 < -MF_MEASURE_MAX)
            return "a value past MF_MEASURE_MAX (refused, never clamped)";
        if (r->noise_state == MF_NOISE_MEASURED) {
            if (r->noise_e6 < 0 || r->noise_e6 > MF_MEASURE_MAX)
                return "a MEASURED noise outside 0..MF_MEASURE_MAX (refused, never clamped)";
        } else if (r->noise_state == MF_NOISE_UNMEASURED) {
            if (r->noise_e6 != 0) return "an UNMEASURED row whose noise_e6 is not 0";
        } else {
            return "a row whose noise state is UNSTATED or unknown (MF_SITE_ABI 24: "
                   "every row states MEASURED or UNMEASURED)";
        }
        for (uint32_t j = 0; j < i; j++)
            if (!strcmp(ms->rows[j].key, r->key)) return "a key twice";
    }
    return NULL;
}

/* The analysis object's kinds as the host hands them, NULL iff they are, else
 * why not: every kind STATES its presence (PRESENT or ABSENT), and a kind
 * with a payload is PRESENT. kit_byte_rate reads `present`; an UNSTATED zero
 * would be taken as "no table" and silently answer the NONE row, so it is
 * refused where the object arrives (SEAM-2, r8 review of S2a). */
static const char *analysis_check(const mf_analysis *an)
{
    if (an->nkinds && !an->kinds) return "kinds missing (nkinds > 0, kinds NULL)";
    for (uint16_t i = 0; i < an->nkinds; i++) {
        const mf_akind *k = &an->kinds[i];
        if (k->present != MF_KIND_PRESENT && k->present != MF_KIND_ABSENT)
            return "a kind whose presence is UNSTATED or unknown (every kind "
                   "states PRESENT or ABSENT)";
    }
    return NULL;
}

mf_art *mf_art_begin(mf_arena *a, const char *prefix, uint64_t denies,
                     const mf_measures *ms, const mf_analysis *an)
{
    mf_art *art = a->alloc(a->u, sizeof *art);
    if (!art) return NULL;
    memset(art, 0, sizeof *art);
    kb_init(&art->forms, a);
    art->a = a;
    art->prefix = prefix ? prefix : "mf";
    art->denies = denies;
    art->ms = ms;
    art->an = an;       /* the handed rates: kit_byte_rate reads them (the PRES
                           picks, KEY's A-parked/A-model/A-mass, MARGIN, the
                           run member (C-member), translate's ranking, D-hors:
                           the readers of `d->rate`, found by grep) */
    gate_trace_art(art);
    const char *why = wf_tables_check();
    if (!why) why = fd_tables_check();
    if (why) {
        kit_fail(art, "mf_art_begin: the kit's window tables are refused: %s", why);
        return art;
    }
    why = ms ? measures_check(ms) : NULL;
    if (why) kit_fail(art, "mf_art_begin: the measurement set `%s` is refused: %s",
                      ms->id ? ms->id : "(no id)", why);
    why = an ? analysis_check(an) : NULL;
    if (why) kit_fail(art, "mf_art_begin: the analysis object is refused: %s", why);
    return art;
}

const char *mf_art_error(const mf_art *art)
{
    return art && art->err[0] ? art->err : NULL;
}

int mf_art_target(mf_art *art, const mf_target *t)
{
    if (!art) return -1;
    if (!t || !mf_target_c_of(t))
        return kit_fail(art, "mf_art_target: the target is not a row of the kit's table");
    if (art->target && art->target != t)
        return kit_fail(art, "mf_art_target: the art's target is `%s`; it cannot become `%s`",
                        art->target->name, t->name);
    art->target = t;
    art->levels = kit_target_levels(t);
    return 0;
}

/* A copy of `t` in the art's arena (NULL for NULL); *oom set on failure. */
static const char *art_copy(mf_art *art, const char *t, int *oom)
{
    if (!t) return NULL;
    size_t len = strlen(t);
    char *c = art->a->alloc(art->a->u, len + 1);
    if (!c) { *oom = 1; return NULL; }
    memcpy(c, t, len + 1);
    return c;
}

/* 1 iff two hook texts are the same bytes (both unstated included). The
 * comparison is of UNRENDERED text: equal before pcrec renders its prefix
 * placeholder implies equal after, so an accept is right and the only
 * possible error is a loud false refusal (setfind.md §7.6, r5 K3-11). */
static int same_text(const char *a, const char *b)
{
    return a == b || (a && b && !strcmp(a, b));
}

/* The record behind `handle`, or NULL after recording why. */
static site_rec *rec_of(mf_art *art, uint32_t handle, const char *who)
{
    if (handle == 0 || handle > art->nsites) {
        kit_fail(art, "%s: handle %u was never defined", who, handle);
        return NULL;
    }
    return &art->sites[handle - 1];
}

/* THE WINDOW SITE's route (D172; window.c): since S2 commit 6 the window
 * family decides and renders EVERY site stating alternatives, on every art,
 * from its window facts alone (`*s` becomes the plan translated into a
 * legacy row's site, or `*plan` the family floor's plan). A pre-check's FUNC
 * parts state their own (wsc3 ruling 3): each part's plan replaces its terms
 * (`*s` the translated copy). 0, or -1 with *why. */
static int window_route(const mf_art *art, const mf_site *site, const mf_hooks *def,
                        unsigned gphases, int quiet, const mf_site **s,
                        const struct wf_plan **plan, const char **path, const char **why)
{
    const char *pid;
    *plan = NULL;
    if (path) *path = NULL;
    if ((*why = wf_parts_check(site))) return -1;
    /* the presence statement is refused BEFORE ITS FIRST READER (review r256
       F1): the parts' preparation reads the run's own view and every member's
       own term (run_part_terms -> fd_pres_run -> kit_pres_picks), so
       kit_presence_check runs here on mf_define, mf_ask and mf_emit alike,
       as mf_pres_ports runs it before kit_pres_picks; site_check's later
       call sees the same verdict (the preparation rewrites no presence fact) */
    if (wf_has_parts(site) &&
        ((*why = kit_presence_check(site)) || wf_parts_prepare(art, site, def, quiet, s, why)))
        return -1;
    if (!WF_STATES(site)) return 0;
    if ((*why = wf_check(site, 1))) return -1;
    const mf_site *leg;
    if (wf_prepare(art, site, def, gphases, quiet, &leg, plan, &pid, why)) return -1;
    if (leg) *s = leg;
    if (path) *path = pid;
    return 0;
}

/* THE DEFINE-TIME QUERY's body (r17b_prime.md §4.5): mf_define's checks and
 * selection over the phases `gphases`, writing nothing: no text, no handle,
 * no helper, no art state, no error, and no trace record of its walk (the
 * walk is quiet: a query is not a selection). The class of the row the
 * define would choose, or -1 where the define would refuse. */
static int ask_sel(const mf_art *art, const mf_site *s, const mf_hooks *def,
                   unsigned gphases, mf_class *out, mf_rows *rows)
{
    const char *why;
    memset(out, 0, sizeof *out);
    if (art->err[0] || s->abi != MF_SITE_ABI) return -1;
    /* the caller's storage (MF_SITE_ABI 30): NULL refuses a proving class */
    const kit_proof_st st = { rows ? rows->proof : NULL, rows ? rows->proof_cap : 0, NULL };
    const kit_proof_st *stp = rows && rows->proof ? &st : NULL;
    /* D172: a window site is the family's (its floor's class, or the class
       of the row its plan's translation takes) */
    const mf_site *ws = s;
    const struct wf_plan *wplan = NULL;
    if (window_route(art, s, def, gphases, 1, &s, &wplan, NULL, &why)) return -1;
    if (wplan) {
        if (s->denies != art->denies) return -1;
        if (wf_plan_class(wplan, ws, out, stp)) { memset(out, 0, sizeof *out); return -1; }
        return 0;
    }
    if (site_check(s) || s->denies != art->denies)
        return -1;
    /* THE PRESENCE ASK (R17-b' B3b, §1.4): the host lays a pre-check's parts
       out from its presence links, so it asks before any part exists (an
       ALL_PRESENT site stating spans and no `preds`). No row renders such a
       site: the class answers the links, and nothing else (exists 0, every
       proof all ones: a search text is not yet decided) */
    if (s->op == MF_OP_ALL_PRESENT && s->npspan && !s->npred) {
        out->v = MF_CLASS_V;
        /* proof_n 0, proof NULL: the legal all-ones class */
        memset(out->proven0, 0xFF, sizeof out->proven0);
        memset(out->proven_prev, 0xFF, sizeof out->proven_prev);
        if (fd_pres(art, art->nsites + 1, s, FD_PRES_QUIET, out, &why)) {
            memset(out, 0, sizeof *out);    /* On -1 *out is zeroed (memfn.h) */
            return -1;
        }
        return 0;
    }
    /* THE STAY ASK (R-54 U1; spans_design rev 4 "THE ASK BRANCH"): a site in
       slot STAY's scope is decided by the slot's rows (fd_admit, quiet). STEP
       is answered here, in the presence ask's shape (exists 0, every proof
       all ones: no search text is rendered, and pcrec emits no site); SKIP
       falls through to the walk below, so the class is the define's */
    {
        const char *arow;
        if (fd_admit(art, s, def, FD_ADMIT_QUIET, &arow) == FA_STEP) {
            out->v = MF_CLASS_V;
            memset(out->proven0, 0xFF, sizeof out->proven0);
            memset(out->proven_prev, 0xFF, sizeof out->proven_prev);
            return 0;
        }
    }
    gate_verdict declined = { 0, 0 };
    const char *rid;
    const ren_key *ren;
    const arm *row = select_arm(art, s, def, gphases, &declined, 1, &rid, &ren);
    if (!row) return -1;
    /* every refusal before the first write to `rows` (review r27 SEAM-1): the
       presence decision and the layout read no proof row, so they are held
       on the class's verdict first; only then is the proof written.
       UNREACHED today (review r28 R28-2, recorded by lane forms): kit_class
       writes a proof only on a FIND site, fd_pres refuses only in its PRES
       scope (an ALL_PRESENT site stating pspans, fd_scope) and the layout
       check runs only with npspan, which site_check refuses on every
       non-ALL_PRESENT site (kit_presence_check); so no site both writes a
       proof and is refused after it. The order is kept for the day a
       presence-stating FIND exists; a witness is owed then */
    const kit_proof_st verdict = { NULL, 0, NULL };
    if (kit_class(row, s, out, &verdict) ||
        fd_pres(art, art->nsites + 1, s, FD_PRES_QUIET, out, &why) ||
        (s->npspan && pres_layout_check(art, s, out))) {
        memset(out, 0, sizeof *out);
        return -1;
    }
    /* the proving class into the caller's rows (R-cap and a NULL `rows`
       refuse before any write, kit_proof_open), then the same presence
       decision again: kit_class rewrote the whole class */
    if (kit_class(row, s, out, stp) || fd_pres(art, art->nsites + 1, s, FD_PRES_QUIET, out, &why)) {
        memset(out, 0, sizeof *out);
        return -1;
    }
    return 0;
}

int mf_rows_need(const mf_site *site, uint32_t *proof_cap, uint32_t *plan_cap)
{
    if (!site || !proof_cap || !plan_cap) return -1;
    *proof_cap = *plan_cap = 0;
    if (site->nalt || site->op == MF_OP_FIND) {
        *proof_cap = (uint32_t)(proof_min_end(kit_last_stated(site)) - MF_PROOF_LO);
    }
    *plan_cap = wf_stated_offsets(site);
    return 0;
}

int mf_ask(const mf_art *art, const mf_site *site, const mf_hooks *def, mf_class *out,
           mf_rows *rows)
{
    int rc = ask_sel(art, site, def, MF_PH_DEFINE, out, rows);
#ifdef MF_TRACE
    fprintf(stderr, "MFTRACE ASK art=%u rc=%d exists=%d libc_free=%d includes=%u proof_n=%u\n",
            art->trace_id, rc, out->exists, out->libc_free, (unsigned)out->includes,
            (unsigned)out->proof_n);
    /* R17-b' B3b: a presence site's links, recorded (phase SHADOW: never
       counted as chosen); a site whose every span P2 drops is asked and never
       defined, so this is its only observation */
    if (!rc && out->npres) {
        mf_class rec;
        const char *why;
        fd_pres(art, art->nsites + 1, site, FD_PRES_ASK, &rec, &why);
    }
    /* R-54 U1 (spans_design rev 4 "THE ASK BRANCH"): slot STAY's
       admission, recorded at the ask (one `MFTRACE FD ... slot=STAY ...
       phase=ask` record, phase SHADOW, counted as `asked`): a STEP site is
       asked and never defined, so this is its only observation */
    if (!rc) {
        const char *arow;
        fd_admit(art, site, def, FD_ADMIT_ASK, &arow);
    }
#endif
    return rc;
}

/* ---- the define's close: the `pc` table's last ask and PCTX (R-55 LC-1b) ----
 *
 * landctx_design.md rev 3.1, THE EVALUATION ORDER step 5. After the arm's
 * define: a site of THE ASK POPULATION (kit_pc_asks) whose record is still
 * UNDECIDED (its render row is no landmark row: generic, by a deny, by
 * `on_miss_leaves` 0 or by a stated floor) is asked now, with that row as
 * the render and no BODY or rung; a decision made inside the define (the
 * member landmark's, the FUNC's decide half) is never re-asked, so `pc` is
 * asked exactly once per site of the population and on no other. Then, in a
 * trace build, one PCTX record per entry stating a context, on EVERY site
 * (trace_format.md "The landmark context (PCTX)"): the landmark's decision
 * read off the record, every other entry PC2 `why=role`, with no ask. */
#ifdef MF_TRACE
static unsigned pc_pbits(const uint8_t *set)
{
    unsigned c = kit_pos_count(set), lg = 0;
    while ((1u << lg) < c) lg++;
    return 8u - lg;
}

static const char *const pc_why_name[] = { "-", "deny", "render", "body", "rung", "role" };

static void pc_trace(const mf_art *art, uint32_t h, const site_rec *r)
{
    const mf_site *s = &r->site;
    int run = kit_pres_run(s);
    int lm = r->pc.decided ? (int)r->pc.entry : -1;
    for (unsigned i = 0; i < s->npspan; i++) {
        kit_ctx c;
        kit_pres_ctx(s, i, &c);
        if (c.w < 1 || c.w > MF_MAX_BACK) continue;
        const mf_link *pl = &r->cls.pres[i];
        const char *role = (int)i == lm ? "landmark"
                         : (int)i == run ? (pl->verify ? "test" : "presence")
                         : !pl->verify ? "presence" : pl->order == 0 ? "lead" : "rest";
        unsigned bits = 0;
        char pb[8 * 4 + 1] = "";
        size_t at = 0;
        for (unsigned j = 0; j < c.w; j++) {
            unsigned b = c.set[j] ? pc_pbits(c.set[j]) : 0;
            bits += b;
            at += (size_t)snprintf(pb + at, sizeof pb - at, "%s%u", j ? "," : "", b);
        }
        int mine = (int)i == lm;
        const gate_contract *bc = mine && r->pc.body ? fn_row_contract(r->pc.body - 1u) : NULL;
        /* the landmark's render row is the record's (THE RECORD); another
           entry's is the site's arm */
        const gate_contract *rc = mine && r->pc.render ? kit_arm_contract(r->pc.render - 1u)
                                                       : r->arm->ct;
        fprintf(stderr, "MFTRACE PCTX art=%u site=%u entry=%u kind=%s role=%s w=%u exact=%u "
                "bits=%u pbits=%s row=%s checked=%u render=%s body=%s rungs=%u why=%s\n",
                art->trace_id, h, i, (int)i == run ? "run" : "member", role, c.w,
                (unsigned)c.exact, bits, pb, mine && r->pc.row == KIT_PC1 ? "PC1" : "PC2",
                mine ? (unsigned)r->pc.checked : 0u, rc->row, bc ? bc->row : "-",
                mine ? (unsigned)r->pc.rungs : 0u,
                pc_why_name[mine ? r->pc.why : KIT_PCW_ROLE]);
    }
}
#endif

int kit_pc_close(mf_art *art, uint32_t h)
{
    site_rec *r = &art->sites[h - 1];
    if (!r->wplan && !r->pc.decided && kit_pc_asks(&r->site, &r->cls) &&
        kit_pc_ask(art, h, kit_pres_landmark(&r->site, &r->cls), r->arm, NULL, 0))
        return -1;
#ifdef MF_TRACE
    if (!r->wplan) pc_trace(art, h, r);
#endif
    return 0;
}

/* mf_define's body, over the phases the selection gate reads. */
static int define_sel(mf_art *art, const mf_site *s, const mf_hooks *def,
                      mf_sink *file_scope, uint32_t *handle, unsigned gphases)
{
    if (art->err[0]) return -1;
    if (s->abi != MF_SITE_ABI)
        return kit_fail(art, "mf_define: site abi %u, kit abi %u", s->abi,
                        (unsigned)MF_SITE_ABI);
    if (!art->target)
        return kit_fail(art, "mf_define: the art states no target (mf_art_target before the "
                        "first define, unit U2)");
    if (s->policy & ~(uint32_t)MF_P_KIT_NAMED)
        return kit_fail(art, "mf_define: policy bits 0x%x are not in the kit's named set 0x%x "
                        "(unit U2)",
                        (unsigned)(s->policy & ~(uint32_t)MF_P_KIT_NAMED),
                        (unsigned)MF_P_KIT_NAMED);
    const char *why = NULL, *wpath = NULL;
    const struct wf_plan *wplan = NULL;
    const mf_site *ws = s;      /* the window site, where the family routes */
    if (window_route(art, s, def, gphases, 0, &s, &wplan, &wpath, &why))
        return kit_fail(art, "mf_define: %s", why);
    why = wplan ? NULL : site_check(s);
    if (why)
        return kit_fail(art, "mf_define: outside the vocabulary%s: %s",
                        s != ws ? " (the window family's plan, translated)" : "", why);
    /* the compile's denies are one value (RULED Q-M1b-1): a site's text and
       the art's helpers and stamps read the same ones */
    if (s->denies != art->denies)
        return kit_fail(art, "mf_define: site denies 0x%llx are not the art's 0x%llx",
                        (unsigned long long)s->denies,
                        (unsigned long long)art->denies);
    /* R-54 U1: a STEP verdict is answered by mf_ask only */
    {
        const char *arow;
        if (!wplan && fd_admit(art, s, def, FD_ADMIT_QUIET, &arow) == FA_STEP)
            return kit_fail(art, "mf_define: slot STAY's row `%s` does not admit this "
                            "site (STEP): a step verdict is answered by mf_ask only; "
                            "pcrec emits no site for it", arow);
    }
    gate_verdict declined = { 0, 0 };
    const char *rid = NULL;
    const ren_key *ren = NULL;
    const arm *row = wplan ? wf_plan_row(wplan)
                           : select_arm(art, s, def, gphases, &declined, 0, &rid, &ren);
    if (!row) {
        /* ONE refusal (ruling (d)), walked or routed: it names the routed
           finder row where one decided the site, and what the gate declined
           (the walk's last row, or the routed pick's own arm). The generic
           row applies to every site, so on a walk only the gate can leave a
           site with no row; a routed arm can also be DENIED or not apply,
           which declines nothing and so names no field */
        if (s->site_kind == MF_SK_REPORT)
            return kit_fail(art, "mf_define: no row serves `site_kind` REPORT stated in "
                            "`pred`'s terms: a REPORT site is a window site (its spans; "
                            "window.c's E-find row renders it, D172 S3), and NONE is not "
                            "a legal reply (R-26.3)");
        if (rid && !strcmp(rid, WF_STREAM_REFUSAL))
            return kit_fail(art, "mf_define: no row serves this site: E-stmt: %s",
                            wf_stream_refusal());
        gate_in in = { .s = s, .h = def };
        char f[200], r[64] = "";
        gate_describe(f, sizeof f, &declined, &in);
        if (rid) snprintf(r, sizeof r, " (the finder row %s's routed pick)", rid);
        return kit_fail(art, "mf_define: no row serves this site%s: %s", r,
                        f[0] ? f : rid ? "(its arm is denied or does not apply)"
                                       : "(no row applies; the generic row must)");
    }
    mf_class cls;
    const char *cw = NULL;
    /* a define's rows are the ART's (r45_reply.md §5), exactly proof_n */
    const kit_proof_st st = { NULL, 0, art->a };
    if (wplan) cw = wf_plan_class(wplan, ws, &cls, &st);
    else cw = kit_class(row, s, &cls, &st);
    if (cw) return kit_fail(art, "mf_define: %s", cw);

    if (art->nsites == art->cap) {
        uint32_t cap = art->cap ? art->cap * 2 : 8;
        site_rec *grown = art->a->alloc(art->a->u, cap * sizeof *grown);
        if (!grown) return kit_fail(art, "mf_define: out of memory");
        if (art->nsites) memcpy(grown, art->sites, art->nsites * sizeof *grown);
        art->sites = grown;
        art->cap = cap;
    }
    uint32_t h = ++art->nsites;
    site_rec *r = &art->sites[h - 1];
    memset(r, 0, sizeof *r);
    r->site = wplan ? *ws : *s;
    r->arm = row;
    r->fd_row = rid;
    r->fd_ren = ren;
    r->reach_k = -1;
    r->wplan = wplan;
    r->wpath = wpath;
    if (art->reach_stem && rid) {
        /* R-MS6: one counter per arm of a routed site (one arm: no dispatch
           is emitted before B4/B8) */
        if (art->nreach == art->reach_cap) {
            uint32_t cap = art->reach_cap ? art->reach_cap * 2 : 8;
            const char **g = art->a->alloc(art->a->u, cap * sizeof *g);
            if (!g) return kit_fail(art, "mf_define: out of memory");
            if (art->nreach) memcpy(g, art->reach_row, art->nreach * sizeof *g);
            art->reach_row = g;
            art->reach_cap = cap;
        }
        r->reach_k = (int)art->nreach;
        art->reach_row[art->nreach++] = rid;
    }
    r->cls = cls;
#ifdef MF_TRACE
    /* the finder row deciding the site's find: the routed row, or (D172 S3)
       the FIND slot's row deciding E-find's stop (fd_find), whose pick
       E-find renders; `ren` is the renderer row that did (the search
       renderer table's E-stmt row, or E-find's search or fused row), and
       `frame` the T-FRAME row it rendered on, each read off that row: the
       key the text is keyed by */
    const char *frow = rid ? rid : wplan ? wf_plan_brow(wplan) : NULL;
    if (frow)
        fprintf(stderr, "MFTRACE FDROUTE art=%u site=%u row=%s arm=%s ren=%s frame=%s\n",
                art->trace_id, h, frow, row->ct->row, ren ? ren->id : wf_plan_bren(wplan),
                ren ? wf_frame_name(ren->frame) : wf_plan_frame(wplan));
    /* D172 §2.7: the family's PATH ID per site (the decision's path, the row
       rendering it, the finder row deciding its find where one does) */
    if (wpath)
        fprintf(stderr, "MFTRACE WPATH art=%u site=%u path=%s arm=%s fd=%s\n",
                art->trace_id, h, wpath, row->id, frow ? frow : "-");
#endif
    /* R17-b' B3b: the presence links, by the routed PRES rows, and the
       rendered parts held to their layout (§1.6: a routed row's pick is what
       renders). The window family's floor states no presence span */
    if (!wplan) {
        const char *pw = NULL;
        if (fd_pres(art, h, s, FD_PRES_DEFINE, &r->cls, &pw))
            return kit_fail(art, "mf_define: the presence decision refuses this site: %s", pw);
        if (s->npspan && (pw = pres_layout_check(art, s, &r->cls)))
            return kit_fail(art, "mf_define: the pre-check's parts are not its presence "
                            "links' layout (r17b_prime.md §1.4): %s", pw);
    }
    if (s->decl_point) {
        int oom = 0;
        r->def_s = art_copy(art, def ? def->s : NULL, &oom);
        r->def_n = art_copy(art, def ? def->n : NULL, &oom);
        r->def_start = art_copy(art, def ? def->start : NULL, &oom);
        if (oom) return kit_fail(art, "mf_define: out of memory");
    }
#ifdef MF_TRACE
    /* §4.5 rule 2, the trace build's half: the query, re-asked over the
       define's own phases, answers the class the define chose, and a class
       that searches nothing proves nothing (Q-R17P-25) */
    {
        /* the re-ask takes its OWN storage, at the ceiling (r45_reply.md §5
           (a)), freed after; the compare is the deep one (kit_class_same) */
        mf_class q;
        mf_rows qr = { calloc(MF_MAX_FWD - MF_PROOF_LO, 32), MF_MAX_FWD - MF_PROOF_LO,
                       NULL, NULL, NULL, 0 };
        if (!qr.proof) return kit_fail(art, "mf_define: out of memory");
        int differs = ask_sel(art, ws, def, gphases, &q, &qr) || !kit_class_same(&q, &r->cls);
        free(qr.proof);
        if (differs)
            return kit_fail(art, "mf_define: the define-time query's class differs "
                            "from the define's (r17b_prime.md §4.5 rule 2)");
        /* R-26.4: for EVERY offset d, and the two copies equal by
           construction (kit_proof.md §4.2) */
        if (!r->cls.exists)
            for (unsigned d = 0; d < r->cls.proof_n; d++)
                for (unsigned i = 0; i < 32; i++)
                    if (r->cls.proof[d][i] != 0xFF)
                        return kit_fail(art, "mf_define: a class with exists 0 proves "
                                        "bytes at offset %d (Q-R17P-25)",
                                        (int)d + MF_PROOF_LO);
        mf_class c = r->cls;
        kit_proof_close(&c);
        if (memcmp(r->cls.proven0, c.proven0, 32) || memcmp(r->cls.proven_prev, c.proven_prev, 32))
            return kit_fail(art, "mf_define: proven0/proven_prev are not the proof's rows "
                            "for offsets 0 and -1 (R-26.4: copies)");
    }
#endif

    if (row->define(art, h, def, file_scope)) return -1;
    if (kit_pc_close(art, h)) return -1;
#ifdef MF_TRACE
    /* plan_frame.md §4.1 (unit 3.0b), THE AGREEMENT: a window site's framed
       phase-1 ask, re-asked with the define's site, hooks and call, answers
       the reply re-derived from the decision and the define's record */
    if (ws->nalt) {
        const char *d = wf_agree(art, ws, def, gphases, &art->sites[h - 1]);
        if (d)
            return kit_fail(art, "mf_define: the window family's phase-1 reply differs from "
                            "the define's record at `%s` (plan_frame.md §4.1, the agreement)",
                            d);
    }
#endif
    *handle = h;
    return 0;
}

int mf_define(mf_art *art, const mf_site *s, const mf_hooks *def,
              mf_sink *file_scope, uint32_t *handle)
{
    return define_sel(art, s, def, file_scope, handle, MF_PH_DEFINE);
}

int mf_use(mf_art *art, uint32_t handle, const mf_hooks *use, mf_sink *body,
           mf_result *res)
{
    if (art->err[0]) return -1;
    site_rec *r = rec_of(art, handle, "mf_use");
    if (!r) return -1;
    /* the gate's re-check of the chosen row against the use hooks: the
       definition is written, so a use it does not serve is REFUSED, naming
       the fields; it cannot re-select (N3) */
    if (r->site.decl_point && !r->placed)
        return kit_fail(art, "mf_use: handle %u is used before its mf_locals "
                        "(`decl_point` 1: its storage point dominates every use)",
                        handle);
    wf_facts wff = { &r->site, NULL };
    gate_in in = { .s = &r->site, .h = use, .wf = r->wplan ? &wff : NULL };
    gate_tctx tc = { art, "arms", handle, MF_PH_USE, &in, 0, 0, 0, NULL };
    gate_verdict v = gate_check(r->arm->ct, MF_PH_USE, &in);
    gate_trace_sel(&tc);
    gate_trace_row(&tc, r->arm->ct, "RECHECK", 0, &v);
    gate_trace_end(&tc, r->arm->ct, &v, NULL, NULL);
    if (v.r1 | v.r2) {
        char f[200];
        gate_describe(f, sizeof f, &v, &in);
        return kit_fail(art, "mf_use: row `%s` does not serve this use of handle %u: %s",
                        r->arm->ct->row, handle, f);
    }
    /* R-MS6: the arm's first statement counts its entry (a block-scope
       extern: the definition is mf_reach_table's, after every use) */
    if (r->reach_k >= 0)
        kit_out(body, "%s{ extern unsigned long %s[]; %s[%d]++; }\n",
                use && use->indent ? use->indent : "", art->reach_stem,
                art->reach_stem, r->reach_k);
    if (r->arm->use(art, handle, use, body)) return -1;
    r->used = 1;
    if (res) {
        memset(res, 0, sizeof *res);
        snprintf(res->form_id, sizeof res->form_id, "%s", r->arm->id);
        res->handle = handle;
        snprintf(res->row, sizeof res->row, "%s", r->fd_row ? r->fd_row : "");
    }
    return 0;
}

/* 1 iff some SET term of the site (its pred, or any of its preds) names a
 * table of pcrec's (rule 7). */
static int site_tabled(const mf_site *s)
{
    for (unsigned t = 0; t < s->pred.nterm && t < MF_MAX_TERM; t++)
        if (s->pred.term[t].kind == MF_T_SET && s->pred.term[t].table_ref) return 1;
    for (unsigned i = 0; s->preds && i < s->npred; i++)
        for (unsigned t = 0; t < s->preds[i].nterm && t < MF_MAX_TERM; t++)
            if (s->preds[i].term[t].kind == MF_T_SET && s->preds[i].term[t].table_ref)
                return 1;
    return 0;
}

int mf_locals(mf_art *art, uint32_t handle, const mf_hooks *at, mf_sink *body)
{
    if (art->err[0]) return -1;
    site_rec *r = rec_of(art, handle, "mf_locals");
    if (!r) return -1;
    if (!r->site.decl_point)
        return kit_fail(art, "mf_locals: handle %u offers no declaration point "
                        "(`decl_point` 0)", handle);
    if (r->placed)
        return kit_fail(art, "mf_locals: storage for handle %u placed twice "
                        "(`decl_point`: one mf_locals per site)", handle);
    /* the binding: the storage is the define's `s`/`n` (setfind.md §4.3,
       K3-9), so the point must name the same texts */
    if (!same_text(at ? at->s : NULL, r->def_s))
        return kit_fail(art, "mf_locals: handle %u's `s` text differs from its "
                        "define's", handle);
    if (!same_text(at ? at->n : NULL, r->def_n))
        return kit_fail(art, "mf_locals: handle %u's `n` text differs from its "
                        "define's", handle);
    /* R-19's START hook binds as `s`/`n` do (MF_SITE_ABI 12): N = n - start
       is read once, here, so the point must name the define's origin */
    if (!same_text(at ? at->start : NULL, r->def_start))
        return kit_fail(art, "mf_locals: handle %u's `start` text differs from its "
                        "define's", handle);
    /* No row keeps storage yet (R17-b's are the first), so nothing is
       written: `body` is the point a storage row's declarations go to. */
    (void)body;
    r->placed = 1;
    return 0;
}

int mf_defined(const mf_art *art, uint32_t handle, mf_result *out)
{
    if (art->err[0]) return -1;
    site_rec *r = rec_of((mf_art *)art, handle, "mf_defined");
    if (!r) return -1;
    memset(out, 0, sizeof *out);
    snprintf(out->form_id, sizeof out->form_id, "%s", r->arm->id);
    out->handle = handle;
    out->reads_table = r->wplan ? wf_plan_reads_table(r->wplan)
                                : r->arm->reads_table && site_tabled(&r->site);
    out->includes = r->wplan ? r->cls.includes : r->arm->includes;
    out->cls = r->cls;
    snprintf(out->row, sizeof out->row, "%s", r->fd_row ? r->fd_row : "");
    return 0;
}

int mf_emit(mf_art *art, const mf_site *s, const mf_hooks *h, mf_sink *body,
            mf_sink *file_scope, mf_result *res)
{
    uint32_t handle;
    /* define and use hooks are the same here: select over both phases */
    if (define_sel(art, s, h, file_scope, &handle, MF_PH_DEFINE | MF_PH_USE))
        return -1;
    return mf_use(art, handle, h, body, res);
}

int mf_call(mf_art *art, uint32_t handle, const mf_hooks *h, mf_sink *body)
{
    if (art->err[0]) return -1;
    site_rec *r = rec_of(art, handle, "mf_call");
    if (!r) return -1;
    if (r->site.form != MF_FORM_FUNC)
        return kit_fail(art, "mf_call: handle %u is not a FUNC site", handle);
    return mf_use(art, handle, h, body, NULL);
}

int mf_art_end(mf_art *art, uint8_t *consulted)
{
    if (art->err[0]) return -1;
    for (uint32_t i = 0; i < art->nsites; i++) {
        const site_rec *r = &art->sites[i];
        if (r->site.decl_point && !r->placed)
            return kit_fail(art, "mf_art_end: handle %u declared storage, never "
                            "placed (`decl_point` 1, no mf_locals)", i + 1);
        if (r->placed && !r->used)
            return kit_fail(art, "mf_art_end: handle %u's storage placed, never "
                            "read (`decl_point`: an mf_locals no use followed)",
                            i + 1);
        if (!r->used)
            return kit_fail(art, "mf_art_end: handle %u defined, never used",
                            i + 1);
    }
    if (consulted) *consulted = art->consulted;
    return 0;
}

int mf_reach(mf_art *art, const char *stem)
{
    if (art->err[0]) return -1;
    if (art->reach_stem)
        return kit_fail(art, "mf_reach: called twice on one art");
    if (art->nsites)
        return kit_fail(art, "mf_reach: called after the first define");
    if (!stem || !*stem)
        return kit_fail(art, "mf_reach: no stem");
    int oom = 0;
    art->reach_stem = art_copy(art, stem, &oom);
    if (oom) return kit_fail(art, "mf_reach: out of memory");
    return 0;
}

/* THE TEST-ONLY LEVERS (R-30), one row each: the name a harness passes and
 * the art bit it sets. A lever restores the OLD form of a kit change that
 * cannot make a caller slower and so has no options.def row, or (R-38
 * K38-2a) PROBES a decision no shipped compile varies. */
static const struct {
    const char *name;
    unsigned    bit;
} kit_levers[] = {
    /* presence.c kit_run_opts_of: the run decision's ties go LEFTMOST, for
       every reader of it on the art (span_runs_sheet.md §2.4 C4, §5) */
    { "run-tie-left", KIT_LEVER_RUN_LEFT },
    /* ofsskip.c fn_rows[]: the BODY row fn-mfind (the inline one-member
       finder, vrun.c's mfind_text) holds where fn-memchr would: a PROBE of
       an unpicked measuring instrument, D197 (lane mfind) */
    { "mfind",        KIT_LEVER_MFIND },
};

/* THE VALUED LEVER (R-45 r45_reply rev 6 §3 "The head lever"): `span-head=N`,
 * N in 0..MF_SPAN_HEAD_MAX decimal, sets the span forms' inline head h on
 * the art (window.c, the span form table's T-lever row), so the form cards time every H(h) on one
 * binary. 1 iff `name` is that lever (*bad set where N is malformed). */
static int lever_span_head(mf_art *art, const char *name, int *bad)
{
    const char *key = "span-head=";
    size_t kl = strlen(key);
    if (!name || strncmp(name, key, kl)) return 0;
    const char *v = name + kl;
    unsigned long n = 0;
    *bad = !*v;
    for (; *v && !*bad; v++) {
        if (*v < '0' || *v > '9') *bad = 1;
        else if ((n = n * 10 + (unsigned long)(*v - '0')) > MF_SPAN_HEAD_MAX) *bad = 1;
    }
    if (!*bad) {
        art->levers |= KIT_LEVER_SPAN_HEAD;
        art->span_head = (unsigned)n;
    }
    return 1;
}

int mf_lever(mf_art *art, const char *name)
{
    if (art->err[0]) return -1;
    if (art->nsites)
        return kit_fail(art, "mf_lever: called after the first define");
    int bad = 0;
    if (lever_span_head(art, name, &bad))
        return bad ? kit_fail(art, "mf_lever: `%s` wants a head of 0..%u positions", name,
                              (unsigned)MF_SPAN_HEAD_MAX)
                   : 0;
    for (size_t i = 0; i < sizeof kit_levers / sizeof kit_levers[0]; i++)
        if (name && !strcmp(name, kit_levers[i].name)) {
            art->levers |= kit_levers[i].bit;
            return 0;
        }
    return kit_fail(art, "mf_lever: the kit lists no lever `%s`", name ? name : "(null)");
}

int mf_reach_table(const mf_art *art, mf_sink *out)
{
    if (art->err[0]) return -1;
    if (!art->reach_stem) return 0;
    if (kit_sink_ok((mf_art *)art, out, "mf_reach_table")) return -1;
    const char *st = art->reach_stem;
    uint32_t n = art->nreach;
    kit_out(out, "unsigned long %s[%u];\n", st, n ? n : 1u);
    kit_out(out, "const char *const %s_row[%u] = {", st, n ? n : 1u);
    for (uint32_t k = 0; k < n; k++) kit_out(out, "%s\"%s\"", k ? ", " : " ", art->reach_row[k]);
    kit_out(out, "%s};\n", n ? " " : " 0 ");
    kit_out(out, "const unsigned %s_n = %u;\n", st, n);
    return 0;
}

uint32_t mf_includes(const mf_art *art)
{
    return art->includes;
}

/* §R4.3.3: sorted insertion, so mf_stamps writes the list as it stands. */
int mf_art_note_libc(mf_art *art, const char *name)
{
    if (art->err[0]) return -1;
    if (!kit_is_ident(name))
        return kit_fail(art, "mf_art_note_libc: not a C identifier");
    uint32_t at = 0;
    while (at < art->nlibc) {
        int c = strcmp(art->libc[at], name);
        if (c == 0) return 0;
        if (c > 0) break;
        at++;
    }
    if (art->nlibc == art->libc_cap) {
        uint32_t cap = art->libc_cap ? art->libc_cap * 2 : 8;
        const char **grown = art->a->alloc(art->a->u, cap * sizeof *grown);
        if (!grown) return kit_fail(art, "mf_art_note_libc: out of memory");
        if (art->nlibc) memcpy(grown, art->libc, art->nlibc * sizeof *grown);
        art->libc = grown;
        art->libc_cap = cap;
    }
    size_t len = strlen(name);
    char *copy = art->a->alloc(art->a->u, len + 1);
    if (!copy) return kit_fail(art, "mf_art_note_libc: out of memory");
    memcpy(copy, name, len + 1);
    memmove(art->libc + at + 1, art->libc + at,
            (art->nlibc - at) * sizeof *art->libc);
    art->libc[at] = copy;
    art->nlibc++;
    return 0;
}

/* RUN_WORDS is the run compare's count (runcmp.c), over UNBRACKETED text
 * only (a SIMD helper's own compare is not counted, §R4.9.2.4). MEMFN_FORMS
 * is "none" iff no SIMD row rendered on this art (R4e' batch 1: the forms
 * the seam recorded, `<form>@<level>+<level>` per FUNC in site order, the
 * RENDERED levels top-down, [r9 C-9, F-15]); at -fno-memfn-simd no SIMD row
 * renders, so every SIMD-off artifact says "none" (Q55). */
int mf_stamps(const mf_art *art, mf_sink *out)
{
    if (art->err[0]) return -1;
    if (!out || !out->stamp || !out->stamp_int)
        return kit_fail((mf_art *)art, "mf_stamps: the sink offers no stamp/stamp_int op");
    kb libc;
    kb_init(&libc, art->a);
    for (uint32_t i = 0; i < art->nlibc; i++)
        kb_printf(&libc, "%s%s", i ? "," : "", art->libc[i]);
    if (libc.oom) return kit_fail((mf_art *)art, "mf_stamps: out of memory");
    out->stamp_int(out->u, "RUN_WORDS", art->words);
    if (art->forms.oom) return kit_fail((mf_art *)art, "mf_stamps: out of memory");
    out->stamp(out->u, "MEMFN_FORMS", art->forms.len ? art->forms.p : "none");
    out->stamp(out->u, "MEMFN_LIBC", art->nlibc ? libc.p : "none");
    return 0;
}

/* ---- the vocabulary -------------------------------------------------------
 *
 * (op, handoff) pairs the kit renders, in some form, and the term kinds each
 * takes. generic_check holds the per-site rules; this is the same table at
 * DELEG_SITES' granularity (§8.2: a site whose op the vocabulary lacks is a
 * pcrec build failure, never a silent fallback). */
static const struct { mf_op op; mf_handoff h; uint32_t kinds; } vocab[] = {
    { MF_OP_FIND,        MF_H_RETURN,  MF_TK_SET | MF_TK_RUN },
    { MF_OP_FIND,        MF_H_BOOL,    MF_TK_SET | MF_TK_RUN },
    { MF_OP_FIND,        MF_H_ASSIGN,  MF_TK_SET | MF_TK_RUN },
    { MF_OP_FIND,        MF_H_ON_MISS, MF_TK_SET | MF_TK_RUN },
    { MF_OP_FIND,        MF_H_ON_CAND, MF_TK_SET | MF_TK_RUN },
    { MF_OP_SKIP,        MF_H_RETURN,  MF_TK_SET },
    { MF_OP_SKIP,        MF_H_ASSIGN,  MF_TK_SET },
    { MF_OP_SKIP,        MF_H_ADVANCE, MF_TK_SET },
    { MF_OP_VERIFY,      MF_H_BOOL,    MF_TK_SET | MF_TK_RUN },
    { MF_OP_VERIFY,      MF_H_ON_MISS, MF_TK_SET | MF_TK_RUN },
    { MF_OP_ALL_PRESENT, MF_H_RETURN,  MF_TK_SET | MF_TK_RUN },
    { MF_OP_ALL_PRESENT, MF_H_BOOL,    MF_TK_SET | MF_TK_RUN },
    { MF_OP_ALL_PRESENT, MF_H_ASSIGN,  MF_TK_SET | MF_TK_RUN },
    { MF_OP_ALL_PRESENT, MF_H_ON_MISS, MF_TK_SET | MF_TK_RUN },
    { MF_OP_MISMATCH,    MF_H_ON_DIFF, MF_TK_REF },  /* MF_VOCAB 3 (M7, R-8) */
};

int mf_vocab_has(mf_op op, mf_handoff h, uint32_t term_kinds)
{
    for (size_t i = 0; i < sizeof vocab / sizeof vocab[0]; i++)
        if (vocab[i].op == op && vocab[i].h == h)
            return (term_kinds & ~vocab[i].kinds) == 0;
    return 0;
}
