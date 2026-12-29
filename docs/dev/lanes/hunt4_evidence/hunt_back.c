/* hunt_back.c -- D244 rule hunt, group 4: the DFA's backward pass and accepts that carry a distance, the EMITTED C against libpcre2.
 * Cut down from group 3's hunt_skip.c. Patterns come from a file (gen_back.py); each is compiled under every set of cfg_name[]
 * (sets that give the same C are run once) and asked on EVERY text over its alphabet up to a length (2 letters: 10, 3: 6, 4: 5,
 * more: 4), on a^i b a^j to 17 and on the short texts with a newline after them. Per text: _search from every start, _next
 * from 0 and 1 against PCRE2's own loop, _match at every place against PCRE2_ANCHORED. Texts end at an unreadable page, or begin after one.
 *   hunt_back FILE WORKDIR [O]     lines: FLAGS TAB PATTERN TAB ALPHABET (flags i u; \n in the alphabet)
 * env PLANT=n planted mistake n (only with -DPLANTS). LEN=n text length for two letters. RUNS3=1 also a^x b a^y b a^z to 18. FIVE=1 only the brief's five sets. ONLYDIFF=1 only patterns whose C the planted mistake changes. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <time.h>
#include <dlfcn.h>
#include <unistd.h>
#include <signal.h>
#include <glob.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include "core/internal.h"
#include "pcrec.h"
#ifdef PLANTS
extern int hunt_plant;
#endif
static const char *const cfg_name[] = { "auto", "no-scan-edge", "no-long-look", "no-rev-end", "vm",
    "dfa", "nocap", "no-premul-table", "no-rev-end-onewalk", "no-rev-floor", "no-anchored-dfa", "no-view-edge", "no-ctx-node", "nocap,no-rev-end,no-scan-edge", "prefilter", "tune=-2", "tune=2",
    "no-start-pinned,no-start-width,no-start-landing", "m:no-span-loop", "m:no-pres-ctx" };
enum { NCFG = sizeof cfg_name / sizeof *cfg_name, NB = 12, MAXM = 24 };
static const struct { const char *n; uint64_t f; } flagtab[] = { { "no-rev-end", PCREC_NO_REV_END }, { "no-scan-edge", PCREC_NO_SCAN_EDGE }, { "no-long-look", PCREC_NO_LONG_LOOKAROUND_DFA },
    { "nocap", PCREC_NO_CAPTURES }, { "prefilter", PCREC_FORCE_PREFILTER } };
typedef struct { char pat[400], al[32]; int ic, utf; int cfg[NCFG], slot[NCFG], nc; } Row;
static long c_pat, c_run[NCFG], c_ref[NCFG], c_same[NCFG], c_big, c_code[NCFG], c_dist, c_edge, c_reach, c_twin, c_diff;
static volatile const char *now_who = ""; static char now_pat[400]; static const char *now_txt; static int now_n, now_st;
static uint64_t hash_c(const char *s, const char *px)
{
    uint64_t h = 1469598103934665603ull; size_t lp = strlen(px);
    while (*s) {
        const char *e = strchr(s, '\n'); if (!e) e = s + strlen(s);
        int skip = 0;
        if (!strncmp(s, "#define", 7)) { char l[256]; size_t n = (size_t)(e - s) < 255 ? (size_t)(e - s) : 255; memcpy(l, s, n); l[n] = 0;
            static const char *st[] = { "FLAGS","UNROLL","WHY","TUNE","ENGINE","_REQ_","_DFA_","_VM_","END_WINDOW","STRATS","RUNGS","PRUNES","PREFILTER","ALTCLS","SPLICE","_MAX_EMIT","MEMFN","LANG" }; for (unsigned i = 0; i < sizeof st / sizeof *st; i++) if (strstr(l, st[i])) skip = 1; }
        if (strstr(s, ".flags") && strstr(s, ".flags") < e) skip = 1;
        if (!skip) for (const char *q = s; q < e; q++) { if ((*q | 32) == *px && !strncasecmp(q, px, lp)) { q += lp - 1; continue; } h = (h ^ (unsigned char)*q) * 1099511628211ull; }
        s = *e ? e + 1 : e;
    }
    return h;
}

static void showtext(FILE *f, const char *s, int n) { fputc('"', f); for (int i = 0; i < n; i++) if (s[i] >= 32 && s[i] < 127) fputc(s[i], f); else fprintf(f, "\\x%02x", (unsigned char)s[i]); fputc('"', f); }
static void on_crash(int sg) { printf("IN\t%s\t%s\t@%d\t", (const char *)now_who, now_pat, now_st); if (now_txt) showtext(stdout, now_txt, now_n); puts(""); fflush(stdout); signal(sg, SIG_DFL); raise(sg); }
/* 1 written, 0 refused, 2 same C as an earlier set of this row */
static int emit(Row *r, int cfg, int slot, FILE *f, uint64_t *seen, int nseen, uint64_t *hv)
{
    pcrec_options o; pcrec_default_options(&o); char px[16], up[16], mem[80];
    snprintf(px, sizeof px, "q%03dz", slot); snprintf(up, sizeof up, "Q%03dZ", slot);
    o.prefix = px; o.features = "all"; o.encoding = r->utf ? PCREC_ENC_UTF8 : 0; o.step_budget = 3000000; o.work_budget = 30000000; o.flags |= PCREC_NO_COMMENTS;
    if (r->ic) o.flags |= PCREC_CASELESS; if (r->utf) o.flags |= PCREC_UCP;
    PcrecHarnessOptions h; memset(&h, 0, sizeof h); char c[160]; strcpy(c, cfg_name[cfg]);
    for (char *t = strtok(c, ","); t; t = strtok(NULL, ",")) {
        unsigned i = 0; while (i < sizeof flagtab / sizeof *flagtab && strcmp(flagtab[i].n, t)) i++;
        if (i < sizeof flagtab / sizeof *flagtab) { o.flags |= flagtab[i].f; continue; }
        if (!strcmp(t, "auto")) ; else if (!strcmp(t, "vm")) o.engine = PCREC_ENGINE_VM; else if (!strcmp(t, "dfa")) o.engine = PCREC_ENGINE_DFA;
        else if (!strncmp(t, "tune=", 5)) o.tune = atoi(t + 5); else if (!strncmp(t, "m:", 2)) { strcpy(mem, t + 2); o.memfn = mem; }
        else { PcrecXKey k = pcrec_xaxis_by_lever(t); if (!k) { fprintf(stderr, "no lever %s\n", t); exit(2); } pcrec_xset_add(&h.xdeny, k); }
    }
    pcrec_output out; pcrec_error err; memset(&out, 0, sizeof out); strcpy(now_pat, r->pat); now_who = cfg_name[cfg]; now_txt = NULL;
    if (pcrec_harness_compile(r->pat, &o, &h, &out, &err)) {
        if (strstr(err.msg, "internal error")) { printf("INTERNAL\t%s\t%s\t%s\n", cfg_name[cfg], r->pat, err.msg); fflush(stdout); }
        else if (getenv("SAYREF") && !cfg) printf("REFUSED\t%s\t%s\n", r->pat, err.msg);
        return 0; }
    *hv = hash_c(out.c_src, px); int ret = 1; for (int i = 0; i < nseen; i++) if (seen[i] == *hv) ret = 2;
    if (strlen(out.c_src) > 400000) { c_big++; ret = 0; }
    if (!cfg) { const char *d = strstr(out.c_src, "accept_cell - 1) < match_start"), *e = strstr(out.c_src, "scan_run_length =="); c_dist += d != NULL; c_edge += e != NULL; c_reach += d && e; c_twin += strstr(out.c_src, "_reverse_twin[") != NULL; }
    if (ret == 1) { fputs(out.c_src, f);
        fprintf(f, "\nint %s_all(const unsigned char *s, size_t n, size_t st, ptrdiff_t *o, int max) { rx_iter it = rx_iter_init(s, n); rx_iter_at(&it, st); ptrdiff_t c[%s_NCAPS][2]; int k = 0;\n"
                   " for (;;) { for (int i = 0; i < %s_NCAPS; i++) c[i][0] = c[i][1] = -1; if (!%s_next(&it, c)) return it.rc < 0 ? it.rc : k; *o++ = c[0][0]; *o++ = c[0][1]; if (++k == max) return k; } }\n"
                   "ptrdiff_t %s_here(const unsigned char *s, size_t n, size_t st) { rx_ctx x = { 0 }; x.subject = s; x.len = n; x.pos = st; return %s_match(&x); }\n", px, up, up, px, px, px); }
    pcrec_output_free(&out); return ret;
}
/* ---- the judge ---- */
static pcre2_match_context *mc;
typedef struct { int rc; long v[40]; } Ans;
typedef int SearchFn(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
typedef int AllFn(const unsigned char *, size_t, size_t, ptrdiff_t *, int);
typedef ptrdiff_t HereFn(const unsigned char *, size_t, size_t);
static pcre2_code *A; static pcre2_match_data *md; static Row *R; static FILE *res; static SearchFn *fn[NCFG]; static AllFn *al_[NCFG]; static HereFn *he[NCFG]; static int bad[NCFG]; static uint32_t nc; static long cells, hits, iters, heres; static int hasK; static char *pg;
static void ask(const char *s, int n, int st, uint32_t mo, Ans *a)
{
    int rc = pcre2_match(A, (PCRE2_SPTR)s, (PCRE2_SIZE)n, (PCRE2_SIZE)st, mo | PCRE2_NO_UTF_CHECK, md, mc); a->rc = rc >= 0 ? 1 : rc == PCRE2_ERROR_NOMATCH ? 0 : -1;
    PCRE2_SIZE *o = pcre2_get_ovector_pointer(md); for (uint32_t i = 0; i < 2 * (nc + 1); i++) a->v[i] = rc >= 0 && (int)i < 2 * rc ? (long)o[i] : -1;
}
static int same(const Ans *a, const Ans *b, int k) { return a->rc == b->rc && (!a->rc || !memcmp(a->v, b->v, sizeof(long) * 2 * (size_t)(k + 1))); }
static void show(const char *n, const Ans *a, int k)
{ fprintf(res, " %s=", n); if (a->rc <= 0) { fprintf(res, a->rc ? "giveup" : "none"); return; } for (int i = 0; i <= k; i++) fprintf(res, "%s%ld..%ld", i ? "," : "", a->v[2*i], a->v[2*i+1]); }
static int loop2(const char *s, int n, int st, uint32_t mo, long *o)
{
    int k = 0, pos = st; Ans a;
    for (;;) { ask(s, n, pos, mo, &a); if (a.rc < 0) return -1; if (!a.rc) return k;
        for (;;) { o[2*k] = a.v[0]; o[2*k+1] = a.v[1]; if (++k == MAXM) return k; int e = (int)a.v[1]; if (a.v[0] != a.v[1]) { pos = e; break; } if (e >= n) return k;
            ask(s, n, e, mo | PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED, &a); if (a.rc < 0) return -1; if (!a.rc) { pos = e + 1; if (R->utf) while (pos < n && ((unsigned char)s[pos] & 0xC0) == 0x80) pos++; break; } } }
}
static void wrong(int c, const char *how, const char *s, int n, int st) { bad[c]++; fprintf(res, "WRONG\t%s%s\t%s\t%s\t%s\t", R->ic ? "i" : "", R->utf ? "u" : "", cfg_name[R->cfg[c]], R->pat, how); showtext(res, s, n); fprintf(res, " @%d", st); }
static void one(const char *txt, int n)
{
    static unsigned turn; char *s = turn++ % 3 == 2 ? pg + 4096 : pg + 12288 - n; memcpy(s, txt, (size_t)n); long L[2 * MAXM + 2], LI[2 * MAXM + 2]; ptrdiff_t P[2 * MAXM + 2];
    now_txt = s; now_n = n;
    for (int st = 0; st <= n; st++) {
        if (R->utf && st < n && ((unsigned char)s[st] & 0xC0) == 0x80) continue;
        now_st = st; now_who = "libpcre2"; Ans a, i, h, hi; ask(s, n, st, 0, &a); int have = 0, haveh = 0; if (a.rc < 0) continue; hits += a.rc;
        if (!hasK) { if (a.rc && a.v[0] == st) h = a; else if (!a.rc) h.rc = 0; else ask(s, n, st, PCRE2_ANCHORED, &h); }
        int nm = st < 2 ? loop2(s, n, st, 0, L) : -1, nmi = -2;
        for (int c = 0; c < R->nc; c++) {
            if (bad[c] > 1) continue; now_who = cfg_name[R->cfg[c]]; int k = strstr(cfg_name[R->cfg[c]], "nocap") ? 0 : (int)nc; ptrdiff_t v[24][2]; memset(v, 0xff, sizeof v);
            int rc = fn[c]((const unsigned char *)s, (size_t)n, (size_t)st, v); cells++;
            if (rc < 0) { fprintf(res, "%s%d\t%s\t%s\t", rc >= -4 && rc <= -2 ? "GIVEUP" : "ERROR", rc, cfg_name[R->cfg[c]], R->pat); showtext(res, s, n); fprintf(res, "@%d\n", st); bad[c] = 2; continue; }
            Ans p; p.rc = rc; for (int g = 0; g <= k; g++) { p.v[2*g] = v[g][0]; p.v[2*g+1] = v[g][1]; }
            if (!same(&a, &p, k)) { if (!have) { ask(s, n, st, PCRE2_NO_JIT, &i); have = 1; if (!same(&i, &a, (int)nc)) fprintf(res, "JITDIFF\t%s\n", R->pat); }
                if (i.rc >= 0 && !same(&i, &p, k)) { wrong(c, "search", s, n, st); show("pcre2", &i, k); show("pcrec", &p, k); fputc('\n', res); continue; } }
            if (!hasK) { ptrdiff_t m = he[c]((const unsigned char *)s, (size_t)n, (size_t)st); heres++; long w = h.rc > 0 ? h.v[1] - st : h.rc ? -9 : -1;
                if (w != -9 && m != w) { if (!haveh) { ask(s, n, st, PCRE2_NO_JIT | PCRE2_ANCHORED, &hi); haveh = 1; } w = hi.rc > 0 ? hi.v[1] - st : hi.rc ? m : -1; if (m != w) { wrong(c, "match", s, n, st); fprintf(res, " pcre2 length %ld pcrec %td\n", w, m); continue; } } }
            if (nm < 0) continue; int m = al_[c]((const unsigned char *)s, (size_t)n, (size_t)st, P, MAXM); iters++;
            int b = m != nm; for (int x = 0; !b && x < 2 * m; x++) b = L[x] != P[x];
            if (b) { if (nmi == -2) nmi = loop2(s, n, st, PCRE2_NO_JIT, LI); if (nmi < 0) continue; b = m != nmi; for (int x = 0; !b && x < 2 * m; x++) b = LI[x] != P[x]; }
            if (b) { wrong(c, "next", s, n, st); fprintf(res, " pcre2 %d:", nmi); for (int x = 0; x < nmi && x < 8; x++) fprintf(res, " %ld..%ld", LI[2*x], LI[2*x+1]); fprintf(res, " pcrec %d:", m); for (int x = 0; x < m && x < 8; x++) fprintf(res, " %td..%td", P[2*x], P[2*x+1]); fputc('\n', res); }
        }
    }
}
static void check(Row *r, void *d)
{
    if (!pg) { pg = mmap(NULL, 16384, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); mprotect(pg + 12288, 4096, PROT_NONE); mprotect(pg, 4096, PROT_NONE); memset(pg + 4096, 'a', 8192); }
    int e; PCRE2_SIZE eo; R = r; strcpy(now_pat, r->pat); alarm(300);
    A = pcre2_compile((PCRE2_SPTR)r->pat, PCRE2_ZERO_TERMINATED, (r->ic ? PCRE2_CASELESS : 0) | (r->utf ? PCRE2_UTF | PCRE2_UCP : 0) | PCRE2_NO_AUTO_POSSESS | PCRE2_NO_START_OPTIMIZE | PCRE2_NO_DOTSTAR_ANCHOR, &e, &eo, NULL);
    if (!A) { fprintf(res, "PCRE2REFUSES\t%s\n", r->pat); return; }
    pcre2_jit_compile(A, PCRE2_JIT_COMPLETE); pcre2_pattern_info(A, PCRE2_INFO_CAPTURECOUNT, &nc); if (nc > 18) return; md = pcre2_match_data_create(20, NULL);
    memset(bad, 0, sizeof bad); cells = hits = iters = heres = 0; hasK = strstr(r->pat, "\\K") != NULL;
    for (int c = 0; c < r->nc; c++) { char nm[32]; snprintf(nm, sizeof nm, "q%03dz_search", r->slot[c]); fn[c] = (SearchFn *)dlsym(d, nm); snprintf(nm, sizeof nm, "q%03dz_all", r->slot[c]); al_[c] = (AllFn *)dlsym(d, nm); snprintf(nm, sizeof nm, "q%03dz_here", r->slot[c]); he[c] = (HereFn *)dlsym(d, nm); }
    char ch[8][5]; int na = 0; for (const char *q = r->al; *q && na < 8; na++) { int k = 0; do ch[na][k++] = *q++; while (r->utf && ((unsigned char)*q & 0xC0) == 0x80); ch[na][k] = 0; }
    int max = na <= 2 ? (getenv("LEN") ? atoi(getenv("LEN")) : 10) : na == 3 ? 6 : na == 4 ? 5 : 4; if (r->utf && na == 2 && max > 8) max = 8; static char t[256];
    for (int l = 0; l <= max; l++) { int dg[16] = { 0 }; for (;;) { int n = 0; for (int i = 0; i < l; i++) { int k = (int)strlen(ch[dg[i]]); memcpy(t + n, ch[dg[i]], (size_t)k); n += k; } one(t, n); if (na == 2 && l < 6) { t[n] = '\n'; one(t, n + 1); if (l < 5) { t[n + 1] = '\n'; one(t, n + 2); } }
            int i = 0; while (i < l && ++dg[i] == na) dg[i++] = 0; if (i == l) break; } }
    for (int x = 0; x <= 17; x++) for (int y = -1; x + y < 17; y++) { if (x + y < max) continue; int n = 0; for (int i = 0; i < x; i++) { memcpy(t + n, ch[0], strlen(ch[0])); n += (int)strlen(ch[0]); } if (y >= 0) { memcpy(t + n, ch[1], strlen(ch[1])); n += (int)strlen(ch[1]); } for (int i = 0; i < y; i++) { memcpy(t + n, ch[0], strlen(ch[0])); n += (int)strlen(ch[0]); } one(t, n); if (y < 0) { t[n] = '\n'; one(t, n + 1); } }
    if (getenv("RUNS3")) for (int x = 0; x <= 16; x++) for (int y = 0; x + y <= 16; y++) for (int z = 0; x + y + z <= 16; z += 1 + (z > 3)) { int n = 0; for (int i = 0; i < x + y + z + 2; i++) { const char *q = ch[i == x || i == x + y + 1]; memcpy(t + n, q, strlen(q)); n += (int)strlen(q); } one(t, n); }
    fprintf(res, "CELLS\t%ld\t%ld\t%ld\t%ld\n", cells, hits, iters, heres); fflush(res); pcre2_match_data_free(md); pcre2_code_free(A);
}
static long t_cells, t_hit, t_iter, t_here, t_wrong, t_crash, t_give; static int batch_no; static const char *olev = "0";
static void run_batch(Row *rows, int n, FILE *src, const char *cpath, const char *dir)
{
    fclose(src); char so[300], cmd[900], rp[300]; snprintf(so, sizeof so, "%s/b%d.so", dir, batch_no++ % 4); snprintf(rp, sizeof rp, "%s/res", dir);
    snprintf(cmd, sizeof cmd, "gcc -O%s -w -fPIC -shared -o %s %s 2>%s/gcc.err", olev, so, cpath, dir); if (system(cmd)) { printf("GCCFAILS %s (see %s/gcc.err)\n", cpath, dir); fflush(stdout); exit(3); }
    fclose(fopen(rp, "w"));
    for (int from = 0; from < n; ) {
        fflush(stdout); pid_t p = fork();
        if (!p) { res = fopen(rp, "a"); void *d = dlopen(so, RTLD_NOW); if (!d) { fprintf(res, "DLOPEN %s\n", dlerror()); fflush(res); _exit(0); } for (int i = from; i < n; i++) { fprintf(res, "ROW\t%d\n", i); fflush(res); if (rows[i].nc) check(&rows[i], d); } fflush(res); _exit(0); }
        int st; waitpid(p, &st, 0); if (WIFEXITED(st)) break;
        int last = from; char l[4096]; res = fopen(rp, "r"); while (fgets(l, sizeof l, res)) if (!strncmp(l, "ROW\t", 4)) last = atoi(l + 4); fclose(res); t_crash++; printf("SIGNAL%d\t%s\n", WTERMSIG(st), rows[last].pat); from = last + 1;
    }
    static char l[16384]; res = fopen(rp, "r");
    while (fgets(l, sizeof l, res)) { long a, b, e, g; if (sscanf(l, "CELLS\t%ld\t%ld\t%ld\t%ld", &a, &b, &e, &g) == 4) { t_cells += a; t_hit += b; t_iter += e; t_here += g; continue; } if (!strncmp(l, "ROW", 3)) continue; t_give += !strncmp(l, "GIVEUP", 6); t_wrong += !strncmp(l, "WRONG", 5); fputs(l, stdout); }
    fclose(res); fflush(stdout);
}
static int box_timed(void) { glob_t g; int r = glob("/home/pcrec/projects/pcrec/worktrees/.boxqueue/[rp]*ing/*timing*", 0, NULL, &g) == 0; if (r) globfree(&g); return r; }
int main(int argc, char **argv)
{
    static char alt[65536]; stack_t ss = { .ss_sp = alt, .ss_size = sizeof alt }; sigaltstack(&ss, NULL); struct sigaction sa = { .sa_handler = on_crash, .sa_flags = SA_ONSTACK }; int sg[] = { SIGSEGV, SIGABRT, SIGBUS, SIGALRM, SIGFPE }; for (int i = 0; i < 5; i++) sigaction(sg[i], &sa, NULL);
    mc = pcre2_match_context_create(NULL); pcre2_set_match_limit(mc, 500000);
#ifdef PLANTS
    if (getenv("PLANT")) hunt_plant = atoi(getenv("PLANT"));
#endif
    int ncfg = getenv("FIVE") ? 5 : NCFG; static Row rows[NB]; int n = 0, slot = 0; const char *dir = argv[2]; if (argc > 3) olev = argv[3]; char cp[300], l[1024]; snprintf(cp, sizeof cp, "%s/b.c", dir); FILE *in = fopen(argv[1], "r"), *src = fopen(cp, "w"); if (!in || !src) return 2;
    while (fgets(l, sizeof l, in)) {
        l[strcspn(l, "\n")] = 0; char *a = strchr(l, '\t'); if (!a) continue; *a++ = 0; char *b = strchr(a, '\t'); if (b) *b++ = 0; else b = "ab"; Row *r = &rows[n]; snprintf(r->pat, sizeof r->pat, "%s", a); int k = 0; for (char *q = b; *q && k < 30; q++) if (*q == '\\' && q[1] == 'n') { r->al[k++] = '\n'; q++; } else r->al[k++] = *q; r->al[k] = 0;
        r->ic = !!strchr(l, 'i'); r->utf = !!strchr(l, 'u'); r->nc = 0; c_pat++; uint64_t seen[NCFG], hv; int ns = 0;
#ifdef PLANTS
        if (getenv("ONLYDIFF")) { static FILE *nul; if (!nul) nul = fopen("/dev/null", "w"); int pl = hunt_plant, d = 0; for (int c = 0; c < 4 && !d; c++) { uint64_t h0 = 0, h1 = 0; hunt_plant = 0; int e0 = emit(r, c, 0, nul, seen, 0, &h0); hunt_plant = pl; int e1 = emit(r, c, 0, nul, seen, 0, &h1); d = e0 != e1 || h0 != h1; } if (!d) continue; c_diff++; }
#endif
        for (int c = 0; c < ncfg; c++) { int e = emit(r, c, slot, src, seen, ns, &hv); c_run[c]++; if (!e) { c_ref[c]++; continue; } if (e == 2) { c_same[c]++; continue; } c_code[c]++; seen[ns++] = hv; r->cfg[r->nc] = c; r->slot[r->nc++] = slot++; }
        if (!r->nc) continue;
        if (++n == NB) { run_batch(rows, n, src, cp, dir); n = 0; slot = 0; src = fopen(cp, "w"); if (box_timed()) { printf("STOPPED: a timing job runs or waits\n"); break; } }
    }
    if (n) run_batch(rows, n, src, cp, dir);
    printf("DONE O%s patterns=%ld answers=%ld iterations=%ld match-here=%ld matched=%ld toobig=%ld giveup=%ld signal=%ld WRONG=%ld | default: dist=%ld edge=%ld dist+edge=%ld twin=%ld planted-C=%ld\n", olev, c_pat, t_cells, t_iter, t_here, t_hit, c_big, t_give, t_crash, t_wrong, c_dist, c_edge, c_reach, c_twin, c_diff);
    for (int i = 0; i < ncfg; i++) printf("SET\t%s\ttried=%ld refused=%ld same-C=%ld own-C=%ld\n", cfg_name[i], c_run[i], c_ref[i], c_same[i], c_code[i]);
    return 0;
}
