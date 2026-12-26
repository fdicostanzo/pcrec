#include "core/internal.h"
#define pcre2_code pcre2_code_x
#undef pcre2_code
#define main pc_main
#include "tests/core/product_check.c"
#undef main
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
extern int span_end_mode;
typedef struct { int neg; const char *op; } Op;
typedef struct { const char *pre, *host, *post; Op op[3]; int nop; const char *alpha; int maxlen; } SC;
static const SC *sc;
static pcre2_code *opc[3];
static pcre2_match_data *omd;
static long tot_cases, tot_bad, tot_pos, progs;
static int quiet;
static int cb(pcre2_callout_block *b, void *u)
{
    (void)u;
    int i = (int)b->callout_number - 1;
    size_t a = b->offset_vector[2], e = b->offset_vector[3];
    int r = pcre2_match(opc[i], b->subject + a, e - a, 0, PCRE2_ANCHORED | PCRE2_ENDANCHORED, omd, NULL);
    return (r >= 0) != sc->op[i].neg ? 0 : 1;
}
static void shook_run(Ctx *cx, Ast *root)
{
    char op[400]; int erc; PCRE2_SIZE eo;
    int l = snprintf(op, sizeof op, "%s(%s)", sc->pre, sc->host);
    for (int i = 0; i < sc->nop; i++) l += snprintf(op + l, sizeof op - l, "(?C%d)", i + 1);
    snprintf(op + l, sizeof op - l, "%s", sc->post);
    pcre2_code *hc = pcre2_compile((PCRE2_SPTR)op, PCRE2_ZERO_TERMINATED, PCRE2_NO_START_OPTIMIZE | PCRE2_NO_AUTO_POSSESS, &erc, &eo, NULL);
    if (!hc) { printf("ORACLE FAIL %s\n", op); return; }
    for (int i = 0; i < sc->nop; i++)
        opc[i] = pcre2_compile((PCRE2_SPTR)sc->op[i].op, PCRE2_ZERO_TERMINATED, 0, &erc, &eo, NULL);
    pcre2_match_context *mc = pcre2_match_context_create(NULL);
    pcre2_set_callout(mc, cb, NULL);
    pcre2_match_data *md = pcre2_match_data_create(8, NULL);
    omd = pcre2_match_data_create(4, NULL);
    SaveList sl; point_looks(root, &sl, sc->host);
    memset(&B, 0, sizeof B);
    Nfa *fn = &B.fn, *rn = &B.rn;
    pcrec_build_nfa(cx, root, fn, false, false, &pcrec_nfa_lower_product, false);
    bool bot = pcrec_nfa_has_start_anchor(fn);
    int pre_n = 0, rpre = 0, spre = 0;
    if (bot) {
        pcrec_build_min_dfa(cx, &pcrec_bs_attempt, fn, &B.fd, fn->start);
    } else {
        pcrec_nfa_wrap_unanchored(cx, fn, PCREC_WRAP_GATE_NONE);
        pcrec_build_min_dfa(cx, &pcrec_bs_search, fn, &B.fd, fn->start);
        pcrec_build_dfa(cx, fn, &B.fr, true, false, 32000, 2000000, fn->start, false);
        pre_n = B.fr.n;
        pcrec_build_nfa(cx, root, rn, true, false, &pcrec_nfa_lower_product, false);
        pcrec_build_min_dfa(cx, &pcrec_bs_reverse, rn, &B.rd, rn->start);
        pcrec_build_dfa(cx, rn, &B.md2, false, true, 32000, 2000000, rn->start, false);
        rpre = B.md2.n;
    }
    (void)spre;
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, fn, &B.ad, fn->anch_start);
    B.ne.notempty = true;
    pcrec_build_min_dfa(cx, &pcrec_bs_retry, fn, &B.ne, fn->anch_start);
    int endv = 0;
    for (int i = 0; i < B.fd.n; i++) endv += B.fd.st[i].endvar >= 0;
    int na = (int)strlen(sc->alpha); long bad = 0, cs = 0, pos = 0; char first[80] = "";
    const Dfa *all[4] = { &B.fd, &B.ad, &B.ne, &B.rd };
    int factbad = 0;
    for (int i = 0; i < (bot ? 3 : 4); i++)
        factbad += all[i]->facts.resolves || all[i]->facts.dist_accepts || pcrec_dfa_primed(all[i]);
    for (int L = 0; L <= sc->maxlen; L++) {
        long w = 1; for (int i = 0; i < L; i++) w *= na;
        for (long x = 0; x < w; x++) {
            uint8_t s[24]; long r = x;
            for (int i = 0; i < L; i++) { s[i] = (uint8_t)sc->alpha[r % na]; r /= na; }
            for (int from = 0; from <= L; from++)
            for (int mode = 0; mode < 3; mode++) {
                uint32_t o = mode == 0 ? 0 : mode == 1 ? PCRE2_ANCHORED : PCRE2_ANCHORED | PCRE2_NOTEMPTY_ATSTART;
                int rc = pcre2_match(hc, s, (size_t)L, (size_t)from, o, md, mc);
                PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
                int es = rc >= 0 ? (int)ov[0] : -1, ee = rc >= 0 ? (int)ov[1] : -1;
                long h = 0; int gs = -1, ge;
                cs++; pos += es >= 0;
                if (mode == 0 && bot) {
                    ge = -1;
                    for (int p = from; p <= L && ge < 0; p++) { ge = fwd_end_from(&B.fd, fwd_seed(cx, &B.fd, s, p, 0, false), s, L, p, &h); gs = p; }
                    if (ge < 0) gs = -1;
                } else if (mode == 0) {
                    ge = fwd_end_from(&B.fd, fwd_seed(cx, &B.fd, s, from, 0, false), s, L, from, &h);
                    if (ge >= 0) { /* reverse down to from only */
                        int S = ge == L ? B.rd.s0 : pcrec_dfa_seed_of(cx, &B.rd, 0, atom_at(&B.rd, s, L, ge));
                        for (int p = ge; S >= 0; p--) {
                            S = view_at(&B.rd, S, p, s, L);
                            if (pcrec_dfa_view_accept(&B.rd, S, atom_at(&B.rd, s, L, p - 1))) gs = p;
                            if (p == from) break;
                            S = B.rd.st[S].tr[B.rd.clsmap[s[p - 1]]];
                        }
                    }
                } else {
                    const Dfa *d = mode == 1 ? &B.ad : &B.ne;
                    ge = fwd_end_from(d, fwd_seed(cx, d, s, from, 0, false), s, L, from, &h);
                    gs = ge >= 0 ? from : -1;
                }
                if (gs != es || ge != ee) {
                    if (!bad) snprintf(first, sizeof first, "'%.*s' from %d mode %d got (%d,%d) want (%d,%d)", L, (char *)s, from, mode, gs, ge, es, ee);
                    bad++;
                }
            }
        }
    }
    progs++; tot_cases += cs; tot_bad += bad; tot_pos += pos;
    if (!quiet || bad || factbad)
        printf("%-34s fwd %d->%d (endvar %d) rev %d->%d here %d retry %d %s cases=%ld pos=%ld bad=%ld facts=%s %s\n",
               op, pre_n, B.fd.n, endv, rpre, B.rd.n, B.ad.n, B.ne.n, bot ? "ATTEMPT" : "", cs, pos, bad, factbad ? "BAD" : "clean", first);
    if (!quiet) for (int i = 0; i < sc->nop; i++) printf("      %s /%s/\n", sc->op[i].neg ? "& ~" : "&", sc->op[i].op);
    restore_looks(&sl);
    pcre2_code_free(hc); for (int i = 0; i < sc->nop; i++) pcre2_code_free(opc[i]);
    pcre2_match_data_free(md); pcre2_match_data_free(omd); pcre2_match_context_free(mc);
}
static Ast *shook(Ctx *cx, Ast *root) { if (!hook_ran) { hook_ran = true; shook_run(cx, root); } return root; }
static void run1(const SC *c)
{
    char p[400]; sc = c; hook_ran = false;
    int l = snprintf(p, sizeof p, "%s((?:%s)", c->pre, c->host);
    for (int i = 0; i < c->nop; i++) l += snprintf(p + l, sizeof p - l, "(?%s%s)", c->op[i].neg ? "!" : "=", c->op[i].op);
    snprintf(p + l, sizeof p - l, ")%s", c->post);
    pcrec_options o; pcrec_default_options(&o); o.features = "all"; o.engine = PCREC_ENGINE_VM; o.flags |= SPAN_FLAGS;
    pcrec_output out; pcrec_error err; memset(&out, 0, sizeof out); memset(&err, 0, sizeof err);
    int rc = pcrec_compile_driver(p, &o, &out, &err, NULL, NULL, shook, NULL, NULL, NULL);
    if (!hook_ran || rc) printf("COMPILE %s: rc=%d %s\n", p, rc, err.msg);
    if (rc == 0) pcrec_output_free(&out);
}
int main(int argc, char **argv)
{
    setvbuf(stdout, NULL, _IOLBF, 0);
    span_end_mode = getenv("SPAN_END") != NULL;
    static const SC named[] = {
        { "", "\\d+", "", { { 1, "7\\d*" } }, 1, "71a", 6 },
        { "", "[a-z]+", "", { { 0, "b.*" }, { 1, ".*ab" } }, 2, "abc1", 5 },
        { "", "a+", "", { { 0, "(?:aa)*" } }, 1, "ab", 7 },
        { "", "a+?", "", { { 0, "(?:aa)*" } }, 1, "ab", 7 },
        { "", "a|b", "", { { 0, "[ab]|cc" } }, 1, "ab", 6 },
        { "x", "[ab]+", "y", { { 1, ".*ab" } }, 1, "abxy", 5 },
        { "", "[ab]+", "$", { { 1, ".*ab" } }, 1, "ab\n", 6 },
        { "", "[ab]+", "\\z", { { 1, ".*ab" } }, 1, "ab\n", 6 },
        { "(?m)", "[ab]+", "$", { { 1, ".*ab" } }, 1, "ab\n", 6 },
        { "^", "[ab]+", "", { { 1, ".*ab" } }, 1, "abc", 6 },
        { "(?:", "[ab]+", "c)+", { { 1, ".*ab" } }, 1, "abc", 6 },
        { "(?:", "[ab]*", ")+", { { 0, "a?b" } }, 1, "abc", 6 },
        { "\\b", "[ab]+", "\\b", { { 0, "(?:ab)*" } }, 1, "ab-", 6 },
        { "", "a+", "", { { 0, "(?:aa)*" }, { 0, "(?:aaa)*" } }, 2, "ab", 8 },
        { "", "[ab]+", "", { { 0, "[ab]*a[ab]{8}" } }, 1, "ab", 10 },
    };
    if (argc > 1 && strcmp(argv[1], "pool") == 0) {
        quiet = 1;
        static const char *ho[] = { "a*", "a+?", "a|ab", "(?:a|ab|abb)", "(?:ab|a)*", "[ab]{1,3}", "[ab]*?b", "(?:|a|b)", "ab?a?", "(?:a*b)*", "[ab]+a", "(?:b|ab)+?" };
        static const char *op[] = { "aa|b", "(?:aa)*", "a?b", "[ab]*b", "ab|ba", "a{2,3}", "(?:ab)+", "b*a", "(?:a|b){2}", "a*b*" };
        static const char *cxx[][2] = { { "", "" }, { "b", "a" }, { "(?:", "a)*" }, { "(?:", "|b)+" }, { "", "$" }, { "", "\\z" }, { "^", "" }, { "(?:", ")?b" } };
        for (int c = 0; c < 8; c++) for (int h = 0; h < 12; h++) for (int o1 = 0; o1 < 10; o1++) for (int n = 0; n < 2; n++) {
            SC x = { cxx[c][0], ho[h], cxx[c][1], { { n, op[o1] } }, 1, c == 4 ? "ab\n" : "ab", c == 4 ? 4 : 5 };
            run1(&x);
            if (c < 4) { SC y = x; y.op[1] = (Op){ !n, op[(o1 + 3) % 10] }; y.nop = 2; run1(&y); }
        }
    } else for (size_t i = 0; i < sizeof named / sizeof *named; i++) run1(&named[i]);
    printf("TOTAL programs=%ld cases=%ld positive=%ld bad=%ld\n", progs, tot_cases, tot_pos, tot_bad);
    return 0;
}
