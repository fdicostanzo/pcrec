/* hunt_emit.c -- D244 rule hunt, group 1, the second instrument: the EMITTED C
 * against libpcre2. Same patterns as hunt_rule.c (included). Each pattern gets
 * one random configuration (engine, and the levers that put a loop on another
 * rung); a batch is one -O0 shared object, asked in a child process so a crash
 * or a hang is a result.
 *   hunt_emit SEED SECONDS PROFILE|-1 WORKDIR
 *   hunt_emit -f FILE WORKDIR      one line each: FLAGS TAB CONFIG TAB PATTERN
 * A difference is EMIT when pcrec also differs from its own unmarked tree run
 * by libpcre2, PRE when it agrees with that tree (U1, K275: not the loops). */
#define HUNT_LIB
#include "hunt_rule.c"
#include <dlfcn.h>
#include <sys/wait.h>
#include <unistd.h>

enum { NB = 16 };
static const char *cfg_name[] = { "vm", "auto", "vm,no-possessify", "vm,no-revdet", "vm,no-counter", "vm,unroll=1", "vm,unroll=3",
    "vm,no-atomic-discharge", "vm,no-revdet,no-counter", "vm,no-possessify,unroll=2", "vm,no-poss-ctx-follow", "vm,no-possessify,no-counter" };
enum { NCFG = sizeof cfg_name / sizeof *cfg_name };
typedef struct { char pat[160]; char *C; int ic, utf, ucp, cfg, marks, n; const char *ch[4]; } Row;
static long e_try, e_ref, e_rows, e_marked, e_big; static int e_all;

static int emit(Row *r, int slot, FILE *f)
{
    pcrec_options o; pcrec_default_options(&o);
    char px[16]; snprintf(px, sizeof px, "p%d", slot);
    o.prefix = px; o.features = "all"; o.encoding = r->utf ? PCREC_ENC_UTF8 : 0;
    if (r->ic) o.flags |= PCREC_CASELESS;
    if (r->ucp || r->utf) o.flags |= PCREC_UCP;
    PcrecHarnessOptions h; memset(&h, 0, sizeof h);
    char c[80]; strcpy(c, cfg_name[r->cfg]);
    for (char *t = strtok(c, ","); t; t = strtok(NULL, ",")) {
        if (!strcmp(t, "vm")) o.engine = PCREC_ENGINE_VM;
        else if (!strcmp(t, "auto")) o.engine = 0;
        else if (!strncmp(t, "unroll=", 7)) o.unroll_k = atoi(t + 7);
        else { PcrecXKey k = pcrec_xaxis_by_lever(t); if (!k) { fprintf(stderr, "no lever %s\n", t); exit(2); } pcrec_xset_add(&h.xdeny, k); }
    }
    pcrec_output out; pcrec_error err; memset(&out, 0, sizeof out);
    hk_ran = 0; hk_marks = 0; up_utf = r->utf; hk_go_on = 1;
    int rc = pcrec_harness_compile(r->pat, &o, &h, &out, &err);
    if (rc) { if (strstr(err.msg, "internal error")) printf("INTERNAL\t%s\t%s\t%s\n", cfg_name[r->cfg], r->pat, err.msg); return 0; }
    r->marks = hk_marks;
    int big = strlen(out.c_src) > 400000 || (!e_all && !r->marks && !strstr(cfg_name[r->cfg], "no-possessify") && chance(75));
    if (!big) fputs(out.c_src, f); else e_big++;
    pcrec_output_free(&out);
    free(r->C); r->C = hk_ran && !hk_bad ? strdup(bufC.s) : NULL;
    return !big;
}

typedef int SearchFn(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
/* Confirms by the interpreter and reports; 0 when only the JIT differed. */
static int differs(const Row *r, pcre2_code *Ac, pcre2_code *Cc, pcre2_match_data *md, const char *s, int n, int st, int nc, Ans *a, Ans *p, FILE *res)
{
    ask(Ac, md, s, n, st, nc, PCRE2_NO_JIT, a);
    if (same(a, p, nc)) return 0;
    Ans c = *a; int pre = 0;
    if (Cc) { ask(Cc, md, s, n, st, nc, PCRE2_NO_JIT, &c); pre = same(&c, p, nc); }
    fflush(stdout);
    fprintf(res, "%s\t%s%s%s\t%s\t%s\t", pre ? "PRE" : "EMIT", r->ic ? "i" : "", r->utf ? "u" : "", r->ucp ? "U" : "", cfg_name[r->cfg], r->pat);
    fflush(res); int sv = dup(1); dup2(fileno(res), 1);
    showtext(s, n); printf(" @%d", st); show("pcre2", a, nc); show("pcrec", p, nc); show("tree", &c, nc); printf("\n");
    fflush(stdout); dup2(sv, 1); close(sv);
    return 1;
}
static void check(const Row *r, SearchFn *fn, int maxlen, FILE *res)
{
    uint32_t po = (r->utf ? PCRE2_UTF | PCRE2_UCP : 0) | (r->ucp ? PCRE2_UCP : 0) | PCRE2_DUPNAMES;
    pcre2_code *Ac = comp(r->pat, po | (r->ic ? PCRE2_CASELESS : 0), 1), *Cc = r->C ? comp(r->C, po, 1) : NULL;
    if (!Ac) { fprintf(res, "PCRE2REFUSES\t%s\n", r->pat); return; }
    uint32_t nc; pcre2_pattern_info(Ac, PCRE2_INFO_CAPTURECOUNT, &nc);
    if (nc > 8) return;
    pcre2_match_data *md = pcre2_match_data_create(12, NULL);
    long cells = 0, hit = 0; int idx[16];
    for (int len = 0; len <= maxlen; len++) {
        memset(idx, 0, sizeof idx);
        for (int more = 1; more; ) {
            char s[80]; int off[17], n = 0;
            for (int i = 0; i < len; i++) { off[i] = n; size_t l = strlen(r->ch[idx[i]]); memcpy(s + n, r->ch[idx[i]], l); n += (int)l; }
            off[len] = n;
            for (int st = 0; st <= len; st += len ? 1 + (int)rnd((unsigned)len) : 1) {
                Ans a, p; ptrdiff_t k[24][2]; memset(k, 0xff, sizeof k);
                ask(Ac, md, s, n, off[st], (int)nc, 0, &a);
                if (a.rc < 0) goto out;
                int rc = fn((const unsigned char *)s, (size_t)n, (size_t)off[st], k);
                if (rc < 0) { fprintf(res, "GIVEUP%d\t%s\t%s\n", rc, cfg_name[r->cfg], r->pat); goto out; }
                p.rc = rc; for (unsigned i = 0; i <= nc; i++) { p.v[2*i] = rc ? k[i][0] : -1; p.v[2*i+1] = rc ? k[i][1] : -1; }
                cells++; hit += a.rc > 0;
                if (same(&a, &p, (int)nc)) continue;
                if (differs(r, Ac, Cc, md, s, n, off[st], (int)nc, &a, &p, res)) goto out;
            }
            int i = len - 1; while (i >= 0 && ++idx[i] == r->n) idx[i--] = 0;
            more = i >= 0;
        }
    }
    for (int t = 0; t < 60; t++) {
        char s[400]; int off[64], k, n = longtext(s, off, &k, r->ch, r->n), st = off[rnd(3) ? 0 : rnd((unsigned)k)];
        Ans a, p; ptrdiff_t v[24][2]; memset(v, 0xff, sizeof v);
        ask(Ac, md, s, n, st, (int)nc, PCRE2_NO_JIT, &a);
        if (a.rc < 0) break;
        int rc = fn((const unsigned char *)s, (size_t)n, (size_t)st, v);
        if (rc < 0) { fprintf(res, "GIVEUP%d\t%s\t%s\n", rc, cfg_name[r->cfg], r->pat); goto out; }
        p.rc = rc; for (unsigned i = 0; i <= nc; i++) { p.v[2*i] = rc ? v[i][0] : -1; p.v[2*i+1] = rc ? v[i][1] : -1; }
        cells++; hit += a.rc > 0;
        if (!same(&a, &p, (int)nc) && differs(r, Ac, Cc, md, s, n, st, (int)nc, &a, &p, res)) goto out;
    }
out:
    fprintf(res, "CELLS\t%ld\t%ld\n", cells, hit); fflush(res);
}

static int batch_no;
static long t_cells, t_hit, t_emit, t_pre, t_crash, t_give;
static void run_batch(Row *rows, int n, FILE *src, char *cpath, const char *dir)
{
    fclose(src);
    char so[300], cmd[900], rp[300]; snprintf(so, sizeof so, "%s/b%d.so", dir, batch_no % 4); snprintf(rp, sizeof rp, "%s/res", dir);
    snprintf(cmd, sizeof cmd, "gcc -O0 -w -fPIC -shared -o %s %s 2>%s/gcc.err", so, cpath, dir);
    if (system(cmd)) { printf("GCCFAILS %s (see %s/gcc.err)\n", cpath, dir); fflush(stdout); return; }
    batch_no++;
    FILE *res = fopen(rp, "w"); fclose(res);
    for (int from = 0; from < n; ) {
        fflush(stdout);
        pid_t p = fork();
        if (!p) {
            res = fopen(rp, "a");
            void *d = dlopen(so, RTLD_NOW); if (!d) { fprintf(res, "DLOPEN %s\n", dlerror()); fflush(res); _exit(0); }
            for (int i = from; i < n; i++) {
                char nm[32]; snprintf(nm, sizeof nm, "p%d_search", i);
                fprintf(res, "ROW\t%d\n", i); fflush(res); alarm(20);
                check(&rows[i], (SearchFn *)dlsym(d, nm), rows[i].n > 3 ? 5 : 6, res);
            }
            fflush(res); _exit(0);
        }
        int st; waitpid(p, &st, 0);
        if (WIFEXITED(st)) break;
        int last = from; char l[4096]; res = fopen(rp, "r");
        while (fgets(l, sizeof l, res)) if (!strncmp(l, "ROW\t", 4)) last = atoi(l + 4);
        fclose(res);
        t_crash++; printf("SIGNAL%d\t%s%s%s\t%s\t%s\n", WTERMSIG(st), rows[last].ic ? "i" : "", rows[last].utf ? "u" : "", rows[last].ucp ? "U" : "", cfg_name[rows[last].cfg], rows[last].pat);
        from = last + 1;
    }
    char l[4096]; res = fopen(rp, "r");
    while (fgets(l, sizeof l, res)) {
        long a, b;
        if (sscanf(l, "CELLS\t%ld\t%ld", &a, &b) == 2) { t_cells += a; t_hit += b; continue; }
        if (!strncmp(l, "ROW", 3)) continue;
        if (!strncmp(l, "EMIT", 4)) t_emit++; else if (!strncmp(l, "PRE", 3)) t_pre++; else if (!strncmp(l, "GIVEUP", 6)) t_give++;
        fputs(l, stdout);
    }
    fclose(res); fflush(stdout);
}

int main(int argc, char **argv)
{
    hunt_hook = hook; mc = pcre2_match_context_create(NULL);
    pcre2_set_match_limit(mc, 200000); pcre2_set_depth_limit(mc, 20000);
    for (w_get = 0; w_get < 2; w_get++) test(w_get ? "\\W" : "\\w", 0, 1, 0, NULL, 0, -1, 0);
    w_get = -1;
    static Row rows[NB]; static Buf b; Gen g; int n = 0; char cp[300];
    int file = !strcmp(argv[1], "-f"); e_all = file; if (getenv("PLANT")) hunt_plant = atoi(getenv("PLANT")); const char *dir = file ? argv[3] : argv[4];
    snprintf(cp, sizeof cp, "%s/b.c", dir);
    FILE *in = file ? fopen(argv[2], "r") : NULL, *src = fopen(cp, "w");
    double secs = file ? 1e9 : atof(argv[2]); int pr = file ? -1 : atoi(argv[3]);
    rs = (file ? 5 : strtoull(argv[1], 0, 10)) * 0x9E3779B97F4A7C15ull + 88172645463325252ull; for (int i = 0; i < 20; i++) rnd(2);
    struct timespec t0, t; clock_gettime(CLOCK_MONOTONIC, &t0);
    for (;;) {
        Row *r = &rows[n]; char *C = r->C; memset(r, 0, sizeof *r); r->C = C;
        if (file) {
            char l[512]; if (!fgets(l, sizeof l, in)) break;
            l[strcspn(l, "\n")] = 0; char *c = strchr(l, '\t'), *p = c ? strchr(c + 1, '\t') : NULL; if (!p) continue;
            *c++ = 0; *p++ = 0; snprintf(r->pat, sizeof r->pat, "%s", p);
            r->ic = !!strchr(l, 'i'); r->utf = !!strchr(l, 'u'); r->ucp = !!strchr(l, 'U');
            for (int i = 0; i < NCFG; i++) if (!strcmp(c, cfg_name[i])) r->cfg = i;
            static const char *asc[] = { "a", "b", "c", "\n" }; for (int i = 0; i < 4; i++) r->ch[i] = asc[i]; r->n = 4;
        } else {
            clock_gettime(CLOCK_MONOTONIC, &t); if ((double)(t.tv_sec - t0.tv_sec) > secs) break;
            if (!gen(&g, &b, pr)) continue;
            const Prof *p = g.p; int all = 0; while (p->ch[all]) all++;
            for (int i = 0; i < all && r->n < 3; i++) if ((int)rnd((unsigned)(all - i)) < 3 - r->n) r->ch[r->n++] = p->ch[i];
            strcpy(r->pat, b.s); r->ic = p->icase; r->utf = p->utf; r->ucp = p->ucp; r->cfg = chance(45) ? 0 : (int)rnd(NCFG);
        }
        e_try++;
        if (!emit(r, n, src)) { e_ref++; continue; }
        e_rows++; if (r->marks) e_marked++;
        if (++n == NB) { run_batch(rows, n, src, cp, dir); n = 0; src = fopen(cp, "w"); }
    }
    if (n) run_batch(rows, n, src, cp, dir);
    printf("DONE seed=%s tried=%ld refused=%ld rows=%ld marked=%ld toobig=%ld cells=%ld matched=%ld giveup=%ld signal=%ld EMIT=%ld PRE=%ld\n", argv[1], e_try, e_ref, e_rows, e_marked, e_big, t_cells, t_hit, t_give, t_crash, t_emit, t_pre);
    return 0;
}
