/* selftest.c -- the oracle against an independently written second reference,
 * hand cases with derived expectations, and the PLANTS (each must go red by its
 * own detector).  `selftest` runs the generator in-process; `selftest --stream`
 * reads the line stream from stdin (a driver stand-in: it recomputes every
 * expectation from the stream's own fields with the second reference). */
#include "g2_forms_oracle.h"
#include "g2_forms_gen.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* ---------------- the second reference: sorted member list + traced reads ---------------- */
typedef struct { uint8_t m[256]; int n; int pad; } MList;   /* sorted ascending members; pad: a nonmember byte or 0 */
static void mlist(MList *l, const uint8_t X[32])
{   /* built by a different loop than the oracle's bitmap test: shifts a 256-bit value out byte by byte */
    l->n = 0; l->pad = 0; int padset = 0;
    for (int by = 0; by < 32; by++) {
        unsigned v = X[by];
        for (int bit = 0; bit < 8; bit++, v >>= 1) {
            int b = by * 8 + bit;
            if (v & 1) l->m[l->n++] = (uint8_t)b; else if (!padset) { l->pad = b; padset = 1; }
        }
    }
}
static int lmem(const MList *l, int b)
{
    int lo = 0, hi = l->n - 1;
    while (lo <= hi) { int mid = (lo + hi) / 2; if (l->m[mid] == b) return 1; if (l->m[mid] < b) lo = mid + 1; else hi = mid - 1; }
    return 0;
}
typedef struct { const uint8_t *s; size_t m, lo, hi; unsigned viol; uint8_t pad; } Tr;
static uint8_t rd(Tr *t, size_t i)
{
    if (i < t->lo || i >= t->hi) t->viol++;
    return i < t->m ? t->s[i] : t->pad;
}
static size_t ref2_fwd(Tr *t, const MList *l, size_t n, size_t eb, size_t c)
{
    size_t lim = n > eb ? n - eb : 0;
    if (c >= lim) return c;
    for (size_t i = c; i < lim; i++) if (lmem(l, rd(t, i))) return i;
    return lim;
}
static size_t ref2_rev(Tr *t, const MList *l, size_t floor, size_t c)
{
    if (c <= floor) return c;
    for (size_t j = c; j-- > floor; ) if (lmem(l, rd(t, j))) return j + 1;
    return floor;
}

/* ---------------- the plants ---------------- */
enum { P_BOUND, P_EB, P_REVIDX, P_WRAP, P_WRAPREV, P_BORROW, P_STAYEXIT, NPLANT };
static const char *PNAME[NPLANT] = {
    "off-by-one at the bound (fwd c+eb<=n; rev c>=floor)", "end_back ignored (fwd)",
    "reverse reads s[c] not s[c-1]", "fwd past-bound entry wraps (n-eb unsigned)",
    "rev past-bound entry wraps (c-floor unsigned)", "set test also flags the byte above a member (borrow)",
    "skip stops on a STAY byte (set sense inverted)" };
static const char *PDET[NPLANT] = {
    "cases whose answer is the bound, entered at or before it", "fwd cases with end_back = 1", "reverse cases",
    "fwd cases entered past the bound (c > n - eb)", "rev cases entered past the bound (c < floor)",
    "cases whose subject holds a nonmember b with b-1 a member", "ADVANCE-flavoured sets" };

static int stops(int plant, const forms_set *S, uint8_t b)
{
    int h = forms_set_has(S->b, b);
    if (plant == P_BORROW) return h || (b > 0 && forms_set_has(S->b, (uint8_t)(b - 1)));
    if (plant == P_STAYEXIT) return !h;
    return h;
}
static size_t mut(int plant, const forms_case *k, const forms_set *S, Tr *t)
{
    size_t c = k->c, n = k->n;
    if (!k->dir) {
        size_t eb = plant == P_EB ? 0 : k->eb;
        if (plant == P_WRAP) {
            size_t rem = (n - eb) - c;               /* wraps when c > n - eb */
            while (rem) { uint8_t b = rd(t, c); if (stops(plant, S, b) || t->viol) break; c++; rem--; }
            return c;
        }
        for (;;) {
            int more = plant == P_BOUND ? (c + eb <= n) : (c < n && n - c > eb);
            if (!more) return c;
            uint8_t b = rd(t, c);
            if (t->viol || stops(plant, S, b)) return c;
            c++;
        }
    }
    size_t fl = k->floor;
    if (plant == P_WRAPREV) {
        size_t rem = c - fl;                         /* wraps when c < floor */
        while (rem) { uint8_t b = rd(t, c - 1); if (stops(plant, S, b) || t->viol) break; c--; rem--; }
        return c;
    }
    for (;;) {
        int more = plant == P_BOUND ? (c >= fl) : (c > fl);
        if (!more) return c;
        uint8_t b = rd(t, plant == P_REVIDX ? c : c - 1);
        if (t->viol || stops(plant, S, b)) return c;
        c--;
    }
}
static int detector(int plant, const forms_case *k, const forms_set *S)
{
    size_t lim = k->n > k->eb ? k->n - k->eb : 0;
    switch (plant) {
    case P_BOUND: return !k->dir ? (k->exp == lim && k->c <= lim) : (k->exp == k->floor && k->c >= k->floor);
    case P_EB: return !k->dir && k->eb == 1;
    case P_REVIDX: return k->dir;
    case P_WRAP: return !k->dir && k->c > lim;
    case P_WRAPREV: return k->dir && k->c < k->floor;
    case P_BORROW:
        for (size_t i = 0; i < k->m; i++) { uint8_t b = k->subj[i]; if (b > 0 && !forms_set_has(S->b, b) && forms_set_has(S->b, (uint8_t)(b - 1))) return 1; }
        return 0;
    default: return S->adv;
    }
}

/* ---------------- running a case ---------------- */
typedef struct {
    unsigned long cases, bad_oracle, bad_ref2, bad_window, bad_cmp;
    unsigned long red_in[NPLANT], red_out[NPLANT], det_total[NPLANT], clean_red[NPLANT];
    size_t minw[NPLANT];
    unsigned long ax_cases[4], ax_subj[4]; size_t ax_minm[4]; unsigned long ax_lastser[4];
    unsigned long dir[2], eb1, entry_eq, entry_gt, c_n1, floor_mid, rev_below, adv, trapcases;
    size_t maxm;
} Stats;
static const char *AXN[4] = { "exh", "hit1", "past", "none" };
static int axi(const char *a) { for (int i = 0; i < 4; i++) if (!strcmp(a, AXN[i])) return i; return 0; }
static MList *mcache; static unsigned ncache;

static void run_case(Stats *st, const forms_case *k)
{
    const forms_set *S = forms_gen_set(k->set);
    if (!mcache) { ncache = forms_gen_nsets(); mcache = calloc(ncache, sizeof *mcache); for (unsigned i = 0; i < ncache; i++) { mlist(&mcache[i], forms_gen_set(i)->b); } }
    const MList *l = &mcache[k->set];
    st->cases++;
    Tr t = { k->subj, k->m, k->ok_lo, k->ok_hi, 0, (uint8_t)l->pad };
    size_t r2 = k->dir ? ref2_rev(&t, l, k->floor, k->c) : ref2_fwd(&t, l, k->n, k->eb, k->c);
    size_t r1 = k->dir ? forms_ref_rev(k->subj, k->floor, k->c, S->b) : forms_ref_fwd(k->subj, k->n, k->eb, k->c, S->b);
    if (r1 != k->exp) st->bad_oracle++;
    if (r2 != k->exp) { st->bad_ref2++; if (st->bad_ref2 < 5) printf("ref2 mismatch set %s dir %d n %zu eb %zu floor %zu c %zu: ref2 %zu oracle %zu\n", S->name, k->dir, k->n, k->eb, k->floor, k->c, r2, k->exp); }
    if (t.viol) st->bad_window++;
    /* the case's own fields must be consistent with the contract */
    size_t lim = k->n > k->eb ? k->n - k->eb : 0;
    int past = k->dir ? k->c <= k->floor : k->c >= lim;
    if (past != (k->ok_lo == k->ok_hi) || (k->dir && k->eb) || k->n > k->m || (!k->dir && k->c < k->floor) || (k->dir && k->c > k->n)) st->bad_cmp++;
    /* stats */
    int a = axi(k->axis);
    st->ax_cases[a]++;
    if (st->ax_lastser[a] != k->serial) { st->ax_lastser[a] = k->serial; st->ax_subj[a]++; }
    if (k->m < st->ax_minm[a]) st->ax_minm[a] = k->m;
    if (k->m > st->maxm) st->maxm = k->m;
    st->dir[k->dir]++;
    if (!k->dir && k->eb) st->eb1++;
    if (!k->dir) { if (k->c == lim && k->c >= lim) st->entry_eq++; if (k->c > lim) st->entry_gt++; if (k->c == k->n + 1) st->c_n1++; }
    else if (k->c < k->floor) st->rev_below++;
    if (k->floor > 0) st->floor_mid++;
    if (S->adv) st->adv++;
    if (past && k->m > k->n) st->trapcases++;
    for (int p = 0; p < NPLANT; p++) {
        Tr tm = { k->subj, k->m, k->ok_lo, k->ok_hi, 0, (uint8_t)l->pad };
        size_t rm = mut(p, k, S, &tm);
        int red = rm != k->exp || tm.viol;
        int in = detector(p, k, S);
        if (in) st->det_total[p]++;
        if (red) { if (in) { st->red_in[p]++; if (k->m < st->minw[p]) st->minw[p] = k->m; } else st->red_out[p]++; }
    }
}
static void cb(const forms_case *k, void *ud) { run_case(ud, k); }

/* ---------------- hand cases ---------------- */
static int hfail;
#define HEXP(name, got, want) do { size_t g_ = (got), w_ = (want); if (g_ != w_) { printf("FAIL hand %s: got %zu want %zu\n", name, g_, w_); hfail++; } } while (0)
static void setof(uint8_t *X, const char *chars, int comp)
{
    memset(X, 0, 32);
    for (; *chars; chars++) X[(uint8_t)*chars >> 3] |= (uint8_t)(1u << ((uint8_t)*chars & 7));
    if (comp) for (int i = 0; i < 32; i++) X[i] = (uint8_t)~X[i];
}
static void hand(void)
{
    uint8_t X[32], E[32], F[32];
    const uint8_t *s = (const uint8_t *)"abcXdef";           /* X at index 3; n = 7 */
    setof(X, "X", 0); setof(E, "", 0); setof(F, "", 1);
    /* forward: more(c) iff c + eb < n; the X is at 3 */
    HEXP("f c0", forms_ref_fwd(s, 7, 0, 0, X), 3);
    HEXP("f c3", forms_ref_fwd(s, 7, 0, 3, X), 3);           /* the byte AT c is read: s[3] = X stops at once */
    HEXP("f c4 no hit", forms_ref_fwd(s, 7, 0, 4, X), 7);    /* nothing after 3: runs to n */
    HEXP("f c4 eb1", forms_ref_fwd(s, 7, 1, 4, X), 6);       /* holdback 1: stops at n - 1 = 6 */
    HEXP("f c=n", forms_ref_fwd(s, 7, 0, 7, X), 7);
    HEXP("f c=n eb1", forms_ref_fwd(s, 7, 1, 7, X), 7);      /* past the bound (7 > 6): unchanged, no wrap */
    HEXP("f c=n+1", forms_ref_fwd(s, 7, 0, 8, X), 8);
    HEXP("f c=n+1 eb1", forms_ref_fwd(s, 7, 1, 8, X), 8);
    HEXP("f n=0 eb1 c0", forms_ref_fwd(s, 0, 1, 0, X), 0);   /* n - eb would wrap unsigned: no read, 0 */
    HEXP("f n=0 eb1 c1", forms_ref_fwd(s, 0, 1, 1, X), 1);
    HEXP("f hit in holdback", forms_ref_fwd((const uint8_t *)"abcX", 4, 1, 0, X), 3);  /* bound 3; X at 3 is never read; stops at 3 */
    HEXP("f hit in holdback c1", forms_ref_fwd((const uint8_t *)"abcX", 4, 1, 1, X), 3);
    HEXP("f empty set", forms_ref_fwd(s, 7, 0, 2, E), 7);
    HEXP("f empty set eb1", forms_ref_fwd(s, 7, 1, 2, E), 6);
    HEXP("f full set", forms_ref_fwd(s, 7, 0, 2, F), 2);
    /* reverse: more(c) iff c > floor; byte read is s[c-1]; X at 3 */
    HEXP("r c7", forms_ref_rev(s, 0, 7, X), 4);              /* reads s[6],s[5],s[4] (def), then s[3] = X at c = 4: stops, c = 4 */
    HEXP("r c4", forms_ref_rev(s, 0, 4, X), 4);
    HEXP("r c3", forms_ref_rev(s, 0, 3, X), 0);              /* abc: no X below; runs to the floor */
    HEXP("r floor5 c7", forms_ref_rev(s, 5, 7, X), 5);
    HEXP("r c=floor", forms_ref_rev(s, 5, 5, X), 5);
    HEXP("r c<floor", forms_ref_rev(s, 5, 2, X), 2);         /* past the bound at entry: no read, unchanged */
    HEXP("r c0", forms_ref_rev(s, 0, 0, X), 0);
    HEXP("r empty set", forms_ref_rev(s, 2, 7, E), 2);
    HEXP("r full set", forms_ref_rev(s, 2, 7, F), 7);
    /* the borrow bytes: X = {'b'} ('b' = 0x62, 'a' = 0x61, 'c' = 0x63) must stop only on 'b' */
    uint8_t B[32]; setof(B, "b", 0);
    HEXP("borrow above", forms_ref_fwd((const uint8_t *)"acbc", 4, 0, 0, B), 2);   /* 'c' = 'b'+1 must not stop */
    HEXP("borrow below", forms_ref_fwd((const uint8_t *)"aabc", 4, 0, 0, B), 2);
    uint8_t Z[32]; setof(Z, "\x7f", 0);
    HEXP("sign byte", forms_ref_fwd((const uint8_t *)"\x80\xff\x7f", 3, 0, 0, Z), 2);  /* 0x80 = 0x7f + 1 */
}

/* ---------------- stream mode ---------------- */
static int stream_mode(void)
{
    static forms_set ss[1400]; unsigned ns = 0;
    static MList ml[1400];
    char *line = malloc(4096); size_t cap = 4096; uint8_t *subj = NULL; size_t m = 0; unsigned long ncase = 0, bad = 0, nsubj = 0; int ended = 0;
    ssize_t len;
    extern ssize_t getline(char **, size_t *, FILE *);
    while ((len = getline(&line, &cap, stdin)) > 0) {
        if (line[0] == '#') { if (!strncmp(line, "# end", 5)) ended = 1; continue; }
        if (line[0] == 'S') {
            unsigned id; char nm[64], fl; char hx[80];
            if (sscanf(line, "S %u %63s %c %79s", &id, nm, &fl, hx) != 4 || id != ns || strlen(hx) != 64) { printf("bad S line\n"); return 1; }
            for (int i = 0; i < 32; i++) { unsigned v; sscanf(hx + 2 * i, "%2x", &v); ss[ns].b[i] = (uint8_t)v; }
            ss[ns].adv = fl == 'A'; mlist(&ml[ns], ss[ns].b); ns++;
        } else if (line[0] == 'U') {
            size_t mm; int off; if (sscanf(line, "U %zu %n", &mm, &off) < 1) { printf("bad U line\n"); return 1; }
            free(subj); subj = malloc(mm + 1); m = mm;
            if (mm) for (size_t i = 0; i < mm; i++) { unsigned v; sscanf(line + off + 2 * i, "%2x", &v); subj[i] = (uint8_t)v; }
            nsubj++;
        } else if (line[0] == 'C') {
            char d, ax[16]; unsigned set; size_t fl, n, eb, c, olo, ohi, ex;
            if (sscanf(line, "C %c %u %zu %zu %zu %zu %zu %zu %zu %15s", &d, &set, &fl, &n, &eb, &c, &olo, &ohi, &ex, ax) != 10 || set >= ns) { printf("bad C line\n"); return 1; }
            Tr t = { subj, m, olo, ohi, 0, (uint8_t)ml[set].pad };
            size_t r = d == 'R' ? ref2_rev(&t, &ml[set], fl, c) : ref2_fwd(&t, &ml[set], n, eb, c);
            size_t lim = n > eb ? n - eb : 0;
            int past = d == 'R' ? c <= fl : c >= lim;
            if (r != ex || t.viol || past != (olo == ohi) || n > m) { bad++; if (bad < 5) printf("stream mismatch: %s", line); }
            ncase++;
        }
    }
    printf("stream: %u sets, %lu subjects, %lu cases, %lu bad, end marker %s\n", ns, nsubj, ncase, bad, ended ? "seen" : "MISSING");
    return bad || !ended || !ncase;
}

int main(int argc, char **argv)
{
    if (argc > 1 && !strcmp(argv[1], "--stream")) return stream_mode();
    forms_gen_opts o = FORMS_OPTS_QUICK;
    if (argc > 1 && !strcmp(argv[1], "--default")) { forms_gen_opts d = FORMS_OPTS_DEFAULT; o = d; }
    if (argc > 1 && !strcmp(argv[1], "--deep")) { forms_gen_opts d = FORMS_OPTS_DEEP; o = d; }
    hand();
    printf("hand cases: %s\n", hfail ? "FAIL" : "ok");
    Stats st; memset(&st, 0, sizeof st);
    for (int p = 0; p < NPLANT; p++) st.minw[p] = (size_t)-1;
    for (int a = 0; a < 4; a++) st.ax_minm[a] = (size_t)-1;
    forms_gen_run(&o, cb, &st);
    printf("cases %lu; oracle!=generator %lu; ref2!=oracle %lu; ref2 window violations %lu; case-field inconsistencies %lu\n",
           st.cases, st.bad_oracle, st.bad_ref2, st.bad_window, st.bad_cmp);
    for (int a = 0; a < 4; a++)
        printf("axis %-4s: %9lu cases, %8lu subjects, min subject length %zu\n", AXN[a], st.ax_cases[a], st.ax_subj[a], st.ax_minm[a]);
    printf("fwd %lu rev %lu; fwd eb=1 %lu; fwd c==n-eb %lu; fwd c>n-eb %lu; fwd c==n+1 %lu; rev c<floor %lu; floor>0 %lu; ADVANCE-set cases %lu; past-bound cases with trap bytes %lu; longest subject %zu; sets %u\n",
           st.dir[0], st.dir[1], st.eb1, st.entry_eq, st.entry_gt, st.c_n1, st.rev_below, st.floor_mid, st.adv, st.trapcases, st.maxm, forms_gen_nsets());
    int fail = hfail || st.bad_oracle || st.bad_ref2 || st.bad_window || st.bad_cmp;
    for (int p = 0; p < NPLANT; p++) {
        int red = st.red_in[p] > 0;
        printf("plant %d [%s]: detector [%s] %lu cases, red in detector %lu, red outside %lu, min witness subject length %zu -> %s\n",
               p + 1, PNAME[p], PDET[p], st.det_total[p], st.red_in[p], st.red_out[p], st.minw[p], red ? "RED (good)" : "NOT RED (FAIL)");
        if (!red) fail = 1;
    }
    printf(fail ? "SELFTEST FAIL\n" : "SELFTEST OK\n");
    return fail;
}
