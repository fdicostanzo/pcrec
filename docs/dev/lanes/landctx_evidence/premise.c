/* landctx premise probe: state R-55's widened presence entries to the kit
 * (memfn.h, MF_SITE_ABI 30) and print kit_presence_check's verdict and
 * mf_ask's rc. Scratch only. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "memfn.h"
const char *pcrec_mf_kit_presence_check(const mf_site *s);
static void *al(void *u, size_t n) { (void)u; return calloc(1, n ? n : 1); }
static mf_arena A = { NULL, al };
static void add(uint8_t *set, int b) { set[b >> 3] |= (uint8_t)(1u << (b & 7)); }
static void base(mf_site *s) {
    memset(s, 0, sizeof *s); s->abi = MF_SITE_ABI; s->ret_pred = MF_NO_PRED;
    s->span_hi = MF_SPAN_UNBOUNDED; s->cand_ppm_hi = MF_PPM_FULL; s->pred.plan_hint = MF_NO_PRED;
    s->body = MF_BODY_ONESHOT; s->form = MF_FORM_STMT; s->op = MF_OP_ALL_PRESENT;
    s->handoff = MF_H_ON_MISS; s->empty = MF_EMPTY_MISS; s->use = MF_USE_ENTRY;
    s->site_kind = MF_SK_DFA_SCAN; s->pres_proof = (mf_pres_proof){ -1, 0, 0, 1 };
}
static void member(mf_pred *p, int b, int nctx, const char *ctx, int32_t omin) {
    memset(p, 0, sizeof *p);
    for (int i = 0; i < nctx; i++) {        /* context terms at -nctx..-1 */
        mf_term *t = &p->term[i]; t->kind = MF_T_SET; t->need = MF_OPTIONAL;
        t->offset = i - nctx; add(t->set, ctx[i]); t->ppm_hi = MF_PPM_FULL;
    }
    mf_term *t = &p->term[nctx]; t->kind = MF_T_SET; t->need = MF_OPTIONAL;
    t->offset = 0; add(t->set, b); t->ppm_hi = MF_PPM_FULL;
    p->nterm = (uint8_t)(nctx + 1); p->need = MF_OPTIONAL; p->plan_hint = MF_NO_PRED;
    p->span_class = MF_SPAN_PRESENCE; p->member_order = 1; p->omin = omin;
}
static mf_wspan rw; static uint8_t rws[16][32]; static uint32_t rwt[16]; static mf_walt ra;
static void run(mf_pred *p, const char *ctx_and_run, int start) {
    memset(p, 0, sizeof *p); memset(&rw, 0, sizeof rw); memset(rws, 0, sizeof rws);
    int L = (int)strlen(ctx_and_run);
    for (int j = 0; j < L; j++) add(rws[j], ctx_and_run[j]);
    rw.start = start; rw.len = (uint16_t)L; rw.set = (const uint8_t (*)[32])rws; rw.table_ref = rwt;
    rw.verify = MF_VERIFY_NO; rw.core = MF_CORE_STATED; rw.core_lo = 0; rw.core_len = (uint16_t)L;
    ra = (mf_walt){ MF_ENTRY_NONE, 1, &rw };
    p->nalt = 1; p->alts = &ra; p->wfloor = MF_WFLOOR_SUBJECT; p->need = MF_OPTIONAL;
    p->plan_hint = MF_NO_PRED; p->span_class = MF_SPAN_PRESENCE;
}
static void verdict(const char *label, mf_art *art, mf_site *s) {
    const char *why = pcrec_mf_kit_presence_check(s);
    mf_pres_picks pk; int rc = mf_pres_ports(art, s, NULL, NULL, &pk);
    printf("%-44s kit_presence_check: %s | mf_pres_ports rc=%d\n", label, why ? why : "ACCEPTED", rc);
}
int main(void) {
    mf_art *art = mf_art_begin(&A, "probe", 0, NULL, NULL);
    if (!art) { puts("art refused"); return 2; }
    mf_site s; mf_pred ps[2];
    base(&s); member(&ps[0], 'z', 0, "", 0); s.npspan = 1; s.pspans = ps;
    verdict("A control: member z, omin 0 (today)", art, &s);
    base(&s); member(&ps[0], 'z', 0, "", -3); s.npspan = 1; s.pspans = ps;
    verdict("B member z, omin -3", art, &s);
    base(&s); member(&ps[0], 'z', 3, "abc", 0); s.npspan = 1; s.pspans = ps;
    verdict("C member z widened: terms -3..0 'abcz'", art, &s);
    base(&s); run(&ps[0], "done", 0); s.npspan = 1; s.pspans = ps;
    verdict("D control: run 'done' start 0 (today)", art, &s);
    base(&s); run(&ps[0], "item done", -5); s.npspan = 1; s.pspans = ps;
    verdict("E run widened: 'item done' start -5", art, &s);
    return 0;
}
