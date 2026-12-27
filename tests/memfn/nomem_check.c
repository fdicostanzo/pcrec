/* tests/memfn/nomem_check.c -- R-59 (K222): THE KIT'S HEAP ANSWERS
 * MF_NOMEM. Every entry that allocates outside the caller's arena answers a
 * refused heap block with MF_NOMEM (memfn.h "THE OUT-OF-MEMORY ANSWER"),
 * never with -1 (a refusal: "no form applies") and never with an answer
 * built on the part that fitted.
 *
 * Run by tests/memfn/run_link_checks.sh (section R-59), linked against the
 * check's OWN build of memfn/src with tests/memfn/nomem_inject.h, which
 * routes every kit malloc/calloc/realloc/free here. This file is compiled
 * WITHOUT it: the art's arena below is the caller's, plain calloc, never
 * counted and never failed (pcrec's arena never returns NULL).
 *
 * Per CASE: one clean call (heap never refused) must answer 0 and makes K
 * heap calls; then for EVERY N in 1..K, the call with its N-th heap call
 * refused must answer exactly MF_NOMEM, write nothing to the caller's rows
 * (a sentinel) and strand no block (the live count); a refused ask must also
 * leave its art unpoisoned (no mf_art_error, and the same ask on the same
 * art answers 0). K is held to a floor per case (K35: a case whose path
 * stopped reaching the heap would otherwise pass vacuously).
 *
 * CASES: ask-none and ask-define (mf_wdecide's NONE and framed DEFINE ask
 * on a window FIND site), form-hash (mf_form_hash over a three-instance
 * id whose renderer calls no mf_emit), form-pair and form-span (ids rendered
 * through mf_emit; form-span, the window shape, takes the span lists and the
 * sink's block for a long line too), hash-cls (mf_form_hash_cls, one
 * instance), hash-text (mf_form_hash_text over a text that grows its scratch),
 * and define / emit: in a plain build mf_define (and mf_emit) on the same
 * site makes NO heap call (its storage is the caller's arena; K must be 0); in an MF_TRACE
 * build (-DNM_TRACE, the kit built -DMF_TRACE) its trace checks allocate
 * and every refusal answers MF_NOMEM with an "out of memory" error.
 *
 * Not a case: the EMIT ask and a STMT frame, which take their heap from the
 * ask's one allocator and answer through its one last test.
 *
 * Prints `ok`/`FAIL:` lines and `checks passed: N` / `checks failed: M`;
 * exit 1 on any failure.
 */
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "memfn.h"
#include "kit.h"        /* mf_form_hash_cls, a test entry */

/* ---- the counted heap (nomem_inject.h's functions) ---------------------- */

static long nm_calls, nm_fail_at, nm_live;

static int nm_refuse(void)
{
    return ++nm_calls == nm_fail_at;
}
void *nm_malloc(size_t n)
{
    if (nm_refuse()) return NULL;
    void *p = malloc(n);
    if (p) nm_live++;
    return p;
}
void *nm_calloc(size_t n, size_t sz)
{
    if (nm_refuse()) return NULL;
    void *p = calloc(n, sz);
    if (p) nm_live++;
    return p;
}
void *nm_realloc(void *p, size_t n)
{
    if (nm_refuse()) return NULL;
    void *q = realloc(p, n);
    if (q && !p) nm_live++;
    return q;
}
void nm_free(void *p)
{
    if (p) nm_live--;
    free(p);
}

static int passed, failed;

static void check(int ok, const char *fmt, const char *a, long n)
{
    if (ok) {
        passed++;
        return;
    }
    failed++;
    printf("FAIL: ");
    printf(fmt, a, n);
    printf("\n");
}

/* ---- the caller's side: arena, art, site, hooks, rows ------------------- */

static void *a_alloc(void *u, size_t n) { (void)u; return calloc(1, n); }
static mf_arena arena = { NULL, a_alloc };

static mf_art *art_new(void)
{
    mf_art *art = mf_art_begin(&arena, "nm", 0, NULL, NULL);
    if (!art || mf_art_target(art, mf_portable_target())) {
        printf("FAIL: the art does not begin\n");
        exit(1);
    }
    return art;
}

static mf_wspan wsp;
static uint8_t wsp_set[MF_WSPAN_POS][32];
static uint32_t wsp_tab[MF_WSPAN_POS];
static mf_walt walt;

/* A FUNC FIND / RETURN window site stating `run` as one verify-YES span
 * (pcrec's offset-skip statement shape, src/gen/emit_dfa.c). */
static mf_site run_site(const char *run)
{
    unsigned n = (unsigned)strlen(run);
    memset(&wsp, 0, sizeof wsp);
    memset(wsp_set, 0, sizeof wsp_set);
    wsp.set = (const uint8_t (*)[32])wsp_set;
    wsp.table_ref = wsp_tab;
    wsp.len = (uint16_t)n;
    wsp.verify = MF_VERIFY_YES;
    wsp.core = MF_CORE_STATED;
    wsp.core_len = (uint16_t)n;
    for (unsigned j = 0; j < n; j++)
        wsp_set[j][(unsigned char)run[j] >> 3] |= (uint8_t)(1u << ((unsigned char)run[j] & 7));
    walt = (mf_walt){ MF_ENTRY_NONE, 1, &wsp };
    mf_site s;
    memset(&s, 0, sizeof s);
    s.abi = MF_SITE_ABI;
    s.ret_pred = MF_NO_PRED;
    s.span_hi = MF_SPAN_UNBOUNDED;
    s.cand_ppm_hi = MF_PPM_FULL;
    s.empty = MF_EMPTY_MISS;
    s.body = MF_BODY_ONESHOT;
    s.op = MF_OP_FIND;
    s.form = MF_FORM_FUNC;
    s.handoff = MF_H_RETURN;
    s.use = MF_USE_POSITION;
    s.site_kind = MF_SK_DFA_SCAN;
    s.pred.fn_ref = 1;
    s.pred.plan_hint = MF_NO_PRED;
    s.nalt = 1;
    s.alts = &walt;
    s.wfloor = MF_WFLOOR_SUBJECT;
    return s;
}

static const char *h_fn(void *u, uint32_t ref) { (void)u; (void)ref; return "nm_fn"; }
static const char *h_tab(void *u, uint32_t ref) { (void)u; (void)ref; return "nm_tab"; }
static const mf_hooks hooks = { .fn_name = h_fn, .table_name = h_tab, .miss = MF_MISS_N };
/* mf_emit's one-call hooks: the define's, and the call's subject text */
static const mf_hooks emit_hooks = { .fn_name = h_fn, .table_name = h_tab, .miss = MF_MISS_N,
                                     .s = "s", .n = "n", .lo = "lo", .result = "r",
                                     .indent = "" };

static int32_t plan[MF_WPLAN_MAX];
static uint16_t plan_term[MF_WPLAN_MAX];
static uint8_t plan_test[MF_WPLAN_MAX];
static mf_rows rows = { NULL, 0, plan, plan_term, plan_test, MF_WPLAN_MAX };

static void rows_mark(void)
{
    memset(plan, 0xA5, sizeof plan);
    memset(plan_term, 0xA5, sizeof plan_term);
    memset(plan_test, 0xA5, sizeof plan_test);
}
static int rows_marked(void)
{
    for (unsigned i = 0; i < MF_WPLAN_MAX; i++)
        if (plan[i] != (int32_t)0xA5A5A5A5 || plan_term[i] != 0xA5A5 || plan_test[i] != 0xA5)
            return 0;
    return 1;
}

/* A sink that keeps its text (the define's file scope). */
typedef struct { char *p; size_t len, cap; } txt;
static void t_puts(void *u, const char *s)
{
    txt *t = u;
    size_t n = strlen(s);
    if (t->len + n + 1 > t->cap) {
        t->cap = (t->len + n + 1) * 2;
        t->p = realloc(t->p, t->cap);
        if (!t->p) exit(2);
    }
    memcpy(t->p + t->len, s, n + 1);
    t->len += n;
}
static void t_vprintf(void *u, const char *fmt, va_list ap)
{
    char b[4096];
    vsnprintf(b, sizeof b, fmt, ap);
    t_puts(u, b);
}
static int t_cmt_open(void *u, int tier) { (void)u; (void)tier; return 0; }
static void t_cmt_close(void *u) { (void)u; }
static void t_cstr(void *u, const uint8_t *b, size_t n)
{
    char c[8];
    for (size_t i = 0; i < n; i++) {
        snprintf(c, sizeof c, "\\%03o", b[i]);
        t_puts(u, c);
    }
}
static void t_simd_open(void *u, int level) { (void)u; (void)level; }
static void t_simd_close(void *u) { (void)u; }

/* ---- the cases ---------------------------------------------------------- */

enum { C_ASK_NONE, C_ASK_DEFINE, C_FORM_HASH, C_FORM_PAIR, C_FORM_SPAN, C_HASH_CLS, C_HASH_TEXT,
       C_DEFINE, C_EMIT };
static const char *const case_name[] = { "ask-none", "ask-define", "form-hash", "form-pair",
                                         "form-span", "hash-cls", "hash-text", "define", "emit" };
static char long_text[6000];

/* One call of case `c` on a fresh art; its rc, and the answer's bytes into
 * `ans` (the reply's decision fields and plan, or the hash). */
static int run_case(int c, char *ans, size_t cap, const char **err)
{
    mf_art *art = art_new();
    mf_site s = run_site("qzxq");
    mf_wreply r;
    int rc = -1;
    *err = NULL;
    memset(ans, 0, cap);
    rows_mark();
    switch (c) {
    case C_ASK_NONE:
    case C_ASK_DEFINE:
        rc = mf_wdecide(art, &s, c == C_ASK_NONE ? NULL : &hooks,
                        c == C_ASK_NONE ? MF_WCALL_NONE : MF_WCALL_DEFINE, &r, &rows);
        if (!rc)
            snprintf(ans, cap, "alt=%u stop=%d np=%u p0=%d member=%d path=%s row=%s",
                     (unsigned)r.alt, (int)r.stop, (unsigned)r.nplan,
                     r.nplan ? (int)r.plan[0] : -1, (int)r.run_member, r.path, r.frame_row);
        else if (!rows_marked())
            snprintf(ans, cap, "ROWS-WRITTEN");
        else if (mf_art_error(art) ||
                 mf_wdecide(art, &s, c == C_ASK_NONE ? NULL : &hooks,
                            c == C_ASK_NONE ? MF_WCALL_NONE : MF_WCALL_DEFINE, &r, &rows))
            snprintf(ans, cap, "ART-POISONED");
        break;
    case C_FORM_HASH:
        rc = mf_form_hash("settest", ans);
        break;
    case C_FORM_PAIR:
        rc = mf_form_hash("pair", ans);
        break;
    case C_FORM_SPAN:
        rc = mf_form_hash("span-vector", ans);
        break;
    case C_HASH_CLS:
        rc = mf_form_hash_cls("pair", NULL, ans);
        break;
    case C_HASH_TEXT:
        rc = mf_form_hash_text(long_text, ans);
        break;
    case C_DEFINE:
    case C_EMIT: {
        txt fs = { 0 }, bd = { 0 };
        mf_sink sk = { .u = &fs, .puts = t_puts, .vprintf = t_vprintf, .cmt_open = t_cmt_open,
                       .cmt_close = t_cmt_close, .cstr = t_cstr, .simd_open = t_simd_open,
                       .simd_close = t_simd_close };
        mf_sink sb = sk;
        sb.u = &bd;
        uint32_t h = 0;
        mf_result res;
        rc = c == C_DEFINE ? mf_define(art, &s, &hooks, &sk, &h)
                           : mf_emit(art, &s, &emit_hooks, &sb, &sk, &res);
        if (!rc) snprintf(ans, cap, "%.*s|%.*s", (int)(cap / 2), fs.p ? fs.p : "",
                          (int)(cap / 4), bd.p ? bd.p : "");
        *err = mf_art_error(art);
        free(fs.p);
        free(bd.p);
        break;
    }
    }
    return rc;
}

/* The floors (K35), hand-written: the heap calls each case's clean path
 * made when the check was born (2026-12-26, Mac, gcc-16 -O1: ask-none 4,
 * ask-define 15, form-hash 24, hash-text 4 by doubling to 6,000 bytes, the
 * trace build's define and emit 26 each; on Linux, gcc 15.2, plain: form-pair
 * 80, form-span 380, hash-cls 79), set at half or under. */
static const long floor_k[] = { 2, 7, 12, 40, 190, 39, 2, 13, 13 };
_Static_assert(sizeof floor_k / sizeof *floor_k == sizeof case_name / sizeof *case_name,
               "a floor per case");

int main(void)
{
    for (size_t i = 0; i + 1 < sizeof long_text; i++)
        long_text[i] = "int a_b = 1; /* c */\n"[i % 21];
#ifdef NM_TRACE
    const int trace = 1;
#else
    const int trace = 0;
#endif
    char ref[8192], ans[8192];
    for (int c = 0; c < (int)(sizeof case_name / sizeof *case_name); c++) {
        const char *err;
        nm_fail_at = 0;
        nm_calls = 0;
        long live0 = nm_live;
        int rc = run_case(c, ref, sizeof ref, &err);
        long k = nm_calls;
        check(rc == 0, "%s: the clean call answers %ld", case_name[c], rc);
        if (rc && err) printf("      (%s)\n", err);
        check(nm_live == live0, "%s: the clean call strands %ld block(s)", case_name[c], nm_live - live0);
        if ((c == C_DEFINE || c == C_EMIT) && !trace) {
            check(k == 0, "a plain build's %s takes %ld heap block(s) (its storage is the "
                  "caller's arena)", case_name[c], k);
            if (!k) printf("ok   %s: plain build, 0 heap calls\n", case_name[c]);
            continue;
        }
        long fl = floor_k[c];
        check(k >= fl, "%s: the clean call made %ld heap call(s), under its floor", case_name[c], k);
        long bad_rc = 0, bad_rows = 0, bad_art = 0, bad_live = 0, bad_err = 0;
        for (long n = 1; n <= k; n++) {
            nm_calls = 0;
            nm_fail_at = n;
            live0 = nm_live;
            rc = run_case(c, ans, sizeof ans, &err);
            nm_fail_at = 0;
            if (rc != MF_NOMEM) {
                if (!bad_rc++)
                    printf("FAIL: %s: heap call %ld of %ld refused, the entry answered %d "
                           "(want MF_NOMEM %d)%s%s\n", case_name[c], n, k, rc, MF_NOMEM,
                           err ? ": " : "", err ? err : "");
            }
            if (!strcmp(ans, "ROWS-WRITTEN")) bad_rows++;
            if (!strcmp(ans, "ART-POISONED")) bad_art++;
            if (nm_live != live0) bad_live++;
            if ((c == C_DEFINE || c == C_EMIT) && (!err || !strstr(err, "out of memory"))) bad_err++;
        }
        check(!bad_rc, "%s: %ld refused heap call(s) not answered MF_NOMEM", case_name[c], bad_rc);
        check(!bad_rows, "%s: %ld refused call(s) wrote the caller's rows", case_name[c], bad_rows);
        check(!bad_art, "%s: %ld refused call(s) poisoned the art", case_name[c], bad_art);
        check(!bad_live, "%s: %ld refused call(s) stranded a block", case_name[c], bad_live);
        check(!bad_err, "%s: %ld refused define(s) without an \"out of memory\" error",
              case_name[c], bad_err);
        nm_calls = 0;
        rc = run_case(c, ans, sizeof ans, &err);
        check(rc == 0 && !strcmp(ans, ref), "%s: a clean call after the refusals answers "
              "differently (rc %ld)", case_name[c], rc);
        if (!bad_rc && !bad_rows && !bad_art && !bad_live && !bad_err)
            printf("ok   %s: %ld heap call(s), each refused one answered MF_NOMEM\n", case_name[c], k);
    }
    printf("checks passed: %d\nchecks failed: %d\n", passed, failed);
    return failed ? 1 : 0;
}
