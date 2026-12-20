/* FIXIND r262: render U3 cases through a tree's libpcrec.a (kit) and print
 * the text or the refusal. Usage: drv CASE  (prints to stdout) */
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "kit.h"

static char outbuf[1 << 16];
static size_t outn;
static void s_puts(void *u, const char *s) { (void)u; size_t l = strlen(s); if (outn + l < sizeof outbuf) { memcpy(outbuf + outn, s, l); outn += l; outbuf[outn] = 0; } }
static void s_vprintf(void *u, const char *f, va_list ap) { char t[4096]; vsnprintf(t, sizeof t, f, ap); s_puts(u, t); }
static int s_cmt_open(void *u, int tier) { (void)u; (void)tier; return 0; }
static void s_cmt_close(void *u) { (void)u; }
static void s_stamp(void *u, const char *n, const char *v) { (void)u; (void)n; (void)v; }
static void s_cstr(void *u, const uint8_t *b, size_t l) { (void)u; (void)b; (void)l; }
static void s_cbyte(void *u, int *p, uint8_t b, int (*x)(uint8_t)) { (void)u; (void)p; (void)b; (void)x; }
static void s_lbyte(void *u, uint8_t b) { (void)u; (void)b; }
static void s_sint(void *u, const char *n, long long v) { (void)u; (void)n; (void)v; }
static void s_so(void *u, int l) { (void)u; (void)l; }
static void s_sc(void *u) { (void)u; }
static mf_sink sink = { NULL, s_puts, s_vprintf, s_cmt_open, s_cmt_close, s_stamp, s_cstr,
                        s_cbyte, s_lbyte, s_sint, s_so, s_sc };
static void *a_alloc(void *u, size_t n) { (void)u; return calloc(1, n ? n : 1); }
static mf_arena arena = { NULL, a_alloc };
static const char *member(void *u, uint32_t term, const char *b) { (void)u; (void)term; (void)b; return "MEMBER(c)"; }

static void note_fn(void *u, mf_sink *c, uint32_t part) { (void)u; (void)c; (void)part; }
static mf_site adv(int walker, int stay_is_not_one, int byte)
{
    mf_site s; memset(&s, 0, sizeof s);
    s.abi = MF_SITE_ABI; s.ret_pred = MF_NO_PRED; s.span_hi = MF_SPAN_UNBOUNDED;
    s.cand_ppm_hi = MF_PPM_FULL; s.body = MF_BODY_ONESHOT; s.form = MF_FORM_STMT;
    s.op = MF_OP_SKIP; s.handoff = MF_H_ADVANCE; s.use = MF_USE_POSITION; s.empty = MF_EMPTY_NOP;
    s.walker = (uint8_t)walker;
    s.pred.nterm = 1; s.pred.need = MF_REQUIRED; s.pred.plan_hint = MF_NO_PRED;
    mf_term *t = &s.pred.term[0];
    t->kind = MF_T_SET; t->ppm_hi = MF_PPM_FULL; t->need = MF_REQUIRED;
    if (stay_is_not_one) { memset(t->set, 0xff, 32); t->set[byte >> 3] &= (uint8_t)~(1u << (byte & 7)); }
    else t->set[byte >> 3] = (uint8_t)(1u << (byte & 7));      /* g2 s0: STAY {'a'} */
    return s;
}

int main(int argc, char **argv)
{
    const char *cs = argc > 1 ? argv[1] : "";
    int walker = MF_WK_VM_SPAN, notone = 1, byte = '\n', eb = 0, peek = 1, nstated = 1, count = 0, rd = 0, om = 0, nt = 0, mv = 0, twocall = 0, cbc = 0;
    /* CASE spec: walker=V|E|S notone=0|1 eb=0|1 peek=0|1 n=0|1 count=0|1 */
    for (const char *p = cs; *p; p++) {
        if (!strncmp(p, "W=V", 3)) walker = MF_WK_VM_SPAN;
        if (!strncmp(p, "W=E", 3)) walker = MF_WK_DFA_EDGE;
        if (!strncmp(p, "W=S", 3)) walker = MF_WK_DFA_STAY;
        if (!strncmp(p, "set=a", 5)) { notone = 0; byte = 'a'; }
        if (!strncmp(p, "eb=1", 4)) eb = 1;
        if (!strncmp(p, "peek=0", 6)) peek = 0;
        if (!strncmp(p, "n=0", 3)) nstated = 0;
        if (!strncmp(p, "count=1", 7)) count = 1;
        if (!strncmp(p, "rd=1", 4)) rd = 1;
        if (!strncmp(p, "om=1", 4)) om = 1;
        if (!strncmp(p, "note=1", 6)) nt = 1;
        if (!strncmp(p, "moved=1", 7)) mv = 1;
        if (!strncmp(p, "two=1", 5)) twocall = 1;
        if (!strncmp(p, "cbc=1", 5)) cbc = 1;
    }
    mf_site s = adv(walker, notone, byte);
    s.end_back = (uint8_t)eb;
    s.count_by_caller = (uint8_t)cbc;
    mf_art *a = mf_art_begin(&arena, "rx", 0, NULL, NULL);
    if (!a || mf_art_target(a, mf_portable_target())) { puts("art failed"); return 2; }
    if (getenv("LEVER") && mf_lever(a, getenv("LEVER"))) { printf("LEVER REFUSED %s\n", mf_art_error(a)); return 2; }
    mf_hooks h = { .s = "s", .n = nstated ? "n" : NULL, .lo = "lo", .floor = "fl",
                   .more = eb ? "c + 1 < n" : "c < n",
                   .peek = peek ? "s[c]" : NULL, .step = "c++", .cursor = "c",
                   .count = count ? "k_" : NULL,
                   .member = member, .indent = "    " };
    if (rd) h.result_decl = "size_t ";
    if (om) h.on_miss = "return 0;";
    if (nt) h.note = note_fn;
    if (mv) h.moved = "mv_++;";
    mf_result r; memset(&r, 0, sizeof r);
    outn = 0; outbuf[0] = 0;
    int rc;
    if (twocall) { uint32_t hd = 0; rc = mf_define(a, &s, &h, &sink, &hd); if (rc) { printf("DEFINE "); } else { rc = mf_use(a, hd, &h, &sink, &r); if (rc) printf("USE "); } }
    else rc = mf_emit(a, &s, &h, &sink, &sink, &r);
    if (rc) { const char *e = mf_art_error(a); printf("REFUSED: %s\n", e ? e : "?"); return 1; }
    printf("RENDERED form_id=%s\n%s", r.form_id, outbuf);
    return 0;
}
