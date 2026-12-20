/* spansdes3 U3 prototype unit witnesses (F29, F30, F36), linked against a
 * tree's build/libpcrec.a. Each case prints one line: its name, what the kit
 * did (RENDERED <form> / REFUSED <why> / decision), and the base-expected
 * reading. Built from the prototype's headers. */
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "kit.h"
#ifdef BASE
enum { MF_WK_UNSTATED, MF_WK_DFA_STAY, MF_WK_DFA_EDGE, MF_WK_VM_SPAN, MF_WK_DFA_SEED, MF_WK_PRIME };
#endif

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

static const char *member(void *u, uint32_t term, const char *b) { (void)u; (void)term; (void)b; return "member_(c)"; }

static mf_art *art(void)
{
    mf_art *a = mf_art_begin(&arena, "rx", 0, NULL, NULL);
    if (!a || mf_art_target(a, mf_portable_target())) { puts("art failed"); exit(2); }
    return a;
}

/* An ADVANCE site, STAY = every byte but `ex` (EXIT one byte) or but two bytes */
static mf_site adv(int walker, int reverse, int ex1, int ex2)
{
    mf_site s;
    memset(&s, 0, sizeof s);
    s.abi = MF_SITE_ABI;
    s.ret_pred = MF_NO_PRED;
    s.span_hi = MF_SPAN_UNBOUNDED;
    s.cand_ppm_hi = MF_PPM_FULL;
    s.body = MF_BODY_ONESHOT;
    s.form = MF_FORM_STMT;
    s.op = MF_OP_SKIP;
    s.handoff = MF_H_ADVANCE;
    s.use = MF_USE_POSITION;
    s.empty = MF_EMPTY_NOP;
    s.reverse = (uint8_t)reverse;
#ifndef BASE
    s.walker = (uint8_t)walker;
#else
    (void)walker;
#endif
    s.pred.nterm = 1;
    s.pred.need = MF_REQUIRED;
    s.pred.plan_hint = MF_NO_PRED;
    mf_term *t = &s.pred.term[0];
    t->kind = MF_T_SET;
    t->ppm_hi = MF_PPM_FULL;
    t->need = MF_REQUIRED;
    memset(t->set, 0xff, 32);
    t->set[ex1 >> 3] &= (uint8_t)~(1u << (ex1 & 7));
    if (ex2 >= 0) t->set[ex2 >> 3] &= (uint8_t)~(1u << (ex2 & 7));
    return s;
}

static void emit_case(const char *name, mf_site s, int with_peek, int with_n)
{
    mf_art *a = art();
    mf_hooks h = { .s = "subject", .n = with_n ? "lim_" : NULL, .more = "c + 1 <= lim_",
                   .peek = with_peek ? "subject[c]" : NULL, .step = "c += 1", .cursor = "c",
                   .member = member, .indent = "    " };
    mf_result r;
    outn = 0; outbuf[0] = 0;
    int rc = mf_emit(a, &s, &h, &sink, &sink, &r);
    if (rc) {
        const char *e = mf_art_error(a);
        printf("%-44s REFUSED: %s\n", name, e ? e : "?");
        return;
    }
    printf("%-44s RENDERED %s\n", name, strstr(outbuf, "memchr") ? "memchr (adv_libc)" :
           strstr(outbuf, "while") ? "the walk (generic)" : "?");
}

static void find_case(const char *name, mf_site s, wf_frame_row fr)
{
    mf_art *a = art();
    mf_hooks h = { .s = "subject", .n = "n", .more = "c < n", .peek = "subject[c]",
                   .step = "c++", .cursor = "c", .member = member };
    uint8_t set[32] = { 0 };
    set['"' >> 3] |= (uint8_t)(1u << ('"' & 7));
    set['\n' >> 3] |= (uint8_t)(1u << ('\n' & 7));
    fd_stop st = { set, 0, 0, 0, 0, NULL, NULL };
    fd_form pick;
    const char *row;
    int d = fd_find(a, &s, &h, &st, fr, 1, &pick, &row);
    printf("%-44s fd_find=%s row=%s pick=%s\n", name,
           d == FD_DECIDED ? "DECIDED" : d == FD_NO_ROW ? "NO_ROW" : "REFUSED", row ? row : "-",
           pick == FF_PAIR ? "PAIR" : pick == FF_LIBC ? "LIBC" : pick == FF_WALK ? "WALK" :
           pick == FF_UNSTATED ? "-" : "other");
}

int main(void)
{
    /* F32 at the unit level: an in-scope VM span, one-byte EXIT, bound stated */
    emit_case("F32 vmspan exit{\\n} s,n,peek stated", adv(MF_WK_VM_SPAN, 0, '\n', -1), 1, 1);
    /* F28: bound unstated -> D1 declines (R1 on the finder ROW): the walk, not a refusal */
    emit_case("F28 vmspan exit{\\n} n UNSTATED", adv(MF_WK_VM_SPAN, 0, '\n', -1), 1, 0);
    /* F30: out of scope (walker unstated), generic declines (no peek): the walk must not reach adv_libc */
    emit_case("F30 walker UNSTATED, no peek", adv(MF_WK_UNSTATED, 0, '\n', -1), 0, 1);
    /* F36: in scope, no peek: the routed arm uses peek -> refused, as generic refuses */
    emit_case("F36 vmspan, no peek", adv(MF_WK_VM_SPAN, 0, '\n', -1), 0, 1);
    /* scope: EDGE walker, two-byte EXIT: the walk */
    emit_case("scope edge walker exit{\\n}", adv(MF_WK_DFA_EDGE, 0, '\n', -1), 1, 1);
    /* F29: a reverse ADVANCE site with a two-member stop, asked under E-find's
       frame (which RENDERS PAIR): PAIR must not decide it */
    find_case("F29 reverse ADVANCE, stop {\",\\n}, E-find", adv(MF_WK_PRIME, 1, '"', '\n'), E_FIND);
    find_case("F29 forward ADVANCE, stop {\",\\n}, E-find", adv(MF_WK_PRIME, 0, '"', '\n'), E_FIND);
    /* F29 with the consumer kind STATED (so PAIR's use_kind does not hide the
       shape): only the forward-only nofact keeps PAIR off a reverse site */
    {
        mf_site s = adv(MF_WK_PRIME, 1, '"', '\n');
        s.site_kind = MF_SK_REPORT;
        find_case("F29 reverse ADVANCE+kind, stop 2, E-find", s, E_FIND);
        s.reverse = 0;
        find_case("F29 forward ADVANCE+kind, stop 2, E-find", s, E_FIND);
    }
    /* control: a forward FIND-shaped site asked by the window asker: PAIR, as today */
    {
        mf_site s = adv(MF_WK_UNSTATED, 0, '"', '\n');
        s.op = MF_OP_FIND;
        s.handoff = MF_H_ASSIGN;
        s.empty = MF_EMPTY_MISS;
        s.site_kind = MF_SK_REPORT;
        find_case("F29 control: forward FIND, E-find", s, E_FIND);
    }
    return 0;
}
