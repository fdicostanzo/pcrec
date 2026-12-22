/* walk.c -- one table DFA, many table forms and state orders, the SAME per-byte loop (the emitted one).
 *
 *   walk check  MACHINE.dfa SUBJ.sub [layouts..]      answers of every form equal the reference walk's
 *   walk trace  MACHINE.dfa SUBJ.sub TRAIN.sub        touched lines/pages + cache simulation, per form x order
 *   walk count  MACHINE.dfa SUBJ.sub TRAIN.sub        instructions, branch misses (user space counters)
 *   walk time   MACHINE.dfa SUBJ.sub TRAIN.sub CELLS  timed; CELLS = form:order[,form:order..]
 *   walk short  MACHINE.dfa SUBJ.sub TRAIN.sub        lines a single short call (at most 100 bytes) touches, per form x order
 *   walk syn    MODE K SLOTS FORM                     synthetic machine (MODE trace|time|count)
 *   walk lock   MODE K rowN.dfa.. SUBJ.sub            K whole-match machines in lockstep (MODE check|trace|time|count)
 *   walk answers MACHINE.dfa SUBJ.sub                 one line per attempt: line, start, end (for the emitted-matcher check)
 * Family (searched / whole) is read from the subject's name: json, row, pwW, logW are whole-match (one attempt a line).
 *
 * FORMS. P16 u16 cells hold state*ncls, u8 accept per CELL (emitted "premultiplied"); I16 i16 cells hold the state,
 * accept per STATE (emitted "indexed"); P32, I32 the same with 32-bit cells; P8 u8 premultiplied (<= 255 cells),
 * I8 u8 indexed (<= 255 states); P16A, P32A premultiplied, accepting states numbered last, accept = one compare, no
 * accept array; COMB default-plus-exceptions: rows of exceptions overlapped in one array, each slot {next, owner},
 * a miss takes the class's default target. RD16 (at most 65,000 slots), RD32: the same packing with a default PER ROW,
 * kept in the row's first slot beside its accept flag; the other cells of the row are the exceptions.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <linux/perf_event.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>
#include <x86intrin.h>

typedef struct { uint32_t n, k; uint8_t map[256]; int32_t *T; uint8_t *acc; } Dfa;
typedef struct { uint32_t nl; uint32_t *len; uint8_t *b; size_t total; int whole; } Subj;
typedef struct { uint64_t steps, attempts, sum, hits; } Res;
enum { P16, I16, P32, I32, P8, I8, P16A, P32A, COMB, RD16, RD32, NFORM };
static const char *FN[] = { "P16", "I16", "P32", "I32", "P8", "I8", "P16A", "P32A", "COMB", "RD16", "RD32" };
enum { ASIS, SHUF, STRUCT, TRAIN, TRACE1, NORD };
static const char *ON[] = { "asis", "shuffled", "structure", "trained", "firstvisit" };

static void die(const char *m) { fprintf(stderr, "walk: %s\n", m); exit(2); }
static void *arena(size_t n) {          /* 4 KB pages, as a program's constant tables get */
    n = (n + 4096 + 4095) & ~(size_t)4095;
    void *p = mmap(0, n, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (p == MAP_FAILED) die("mmap");
    madvise(p, n, MADV_NOHUGEPAGE); return p;
}
static Dfa load(const char *f) {
    Dfa d; uint32_t h[4]; FILE *fp = fopen(f, "rb"); if (!fp) die(f);
    if (fread(h, 4, 4, fp) != 4 || h[0] != 0x44464131 || fread(d.map, 1, 256, fp) != 256) die("bad machine");
    d.n = h[1]; d.k = h[2]; d.T = malloc((size_t)d.n * d.k * 4); d.acc = malloc(d.n);
    if (fread(d.T, 4, (size_t)d.n * d.k, fp) != (size_t)d.n * d.k || fread(d.acc, 1, d.n, fp) != d.n) die("short machine");
    fclose(fp); return d;
}
static Subj sload(const char *f) {
    Subj s; FILE *fp = fopen(f, "rb"); if (!fp || fread(&s.nl, 4, 1, fp) != 1) die(f);
    s.len = malloc(4ul * s.nl); if (fread(s.len, 4, s.nl, fp) != s.nl) die("short subject");
    s.total = 0; for (uint32_t i = 0; i < s.nl; i++) s.total += s.len[i];
    s.b = malloc(s.total + 1); if (fread(s.b, 1, s.total, fp) != s.total) die("short subject"); fclose(fp);
    const char *q = strrchr(f, '/'); q = q ? q + 1 : f;
    s.whole = !strncmp(q, "json", 4) || !strncmp(q, "row", 3) || !strncmp(q, "pwW", 3) || !strncmp(q, "logW", 4);
    return s;
}

/* ---- the reference walk over the logical machine; optional per-step callback data ------------------------------ */
static Res ref(const Dfa *d, const Subj *s, uint64_t *visits, uint32_t *firstv, FILE *ans, uint32_t **seq, size_t *nseq) {
    Res r = {0}; const uint8_t *b = s->b; uint32_t nf = 0; size_t cap = 0;
    if (firstv) for (uint32_t i = 0; i < d->n; i++) firstv[i] = UINT32_MAX;
    for (uint32_t l = 0; l < s->nl; b += s->len[l++]) {
        size_t n = s->len[l], pos = 0;
        for (;;) {
            size_t st = pos, last = (size_t)-1; int32_t q = 0; r.attempts++;
            for (;;) {
                if (visits) visits[q]++;
                if (firstv && firstv[q] == UINT32_MAX) firstv[q] = nf++;
                if (d->acc[q]) last = pos;
                if (pos >= n) break;
                uint32_t c = d->map[b[pos++]]; r.steps++;
                if (seq) { if (*nseq + 2 > cap) { cap = cap ? 2 * cap : 1 << 20; *seq = realloc(*seq, 4 * cap); } (*seq)[(*nseq)++] = q; (*seq)[(*nseq)++] = c; }
                q = d->T[(size_t)q * d->k + c];
                if (q < 0) break;
            }
            if (last != (size_t)-1) { r.hits++; r.sum += last + 1; }
            if (ans) fprintf(ans, "%u %zu %zd\n", l, st, (ssize_t)last);
            if (s->whole || pos >= n) break;
            if (last != (size_t)-1) pos = last > st ? last : st + 1;
        }
    }
    return r;
}

/* ---- the emitted loop, one instance per form x class count ------------------------------------------------------ */
typedef struct { const uint8_t *map; const void *T; const uint8_t *acc; uint64_t A; const void *D; } Tab;
typedef Res (*Walk)(const Tab *t, const Subj *s);
#define BODY(ACC, STEP, ISDEAD, STYPE) \
    const uint8_t *map = t->map, *b = s->b; Res r = {0}; int whole = s->whole; uint64_t A = t->A; (void)A; \
    for (uint32_t l = 0; l < s->nl; b += s->len[l++]) { size_t n = s->len[l], pos = 0; \
        for (;;) { size_t st = pos, last = (size_t)-1; STYPE q = 0; \
            for (;;) { if (ACC) last = pos; if (pos >= n) break; { unsigned c = map[b[pos++]]; STEP; } if (ISDEAD) break; } \
            if (last != (size_t)-1) { r.hits++; r.sum += last + 1; } \
            if (whole || pos >= n) break; \
            if (last != (size_t)-1) pos = last > st ? last : st + 1; } } \
    return r;
static inline uint32_t combstep(const uint64_t *T, const uint32_t *D, uint32_t q, unsigned c) {
    uint64_t e = T[(size_t)q + c]; uint32_t dflt = D[c], nx = (uint32_t)e; return (uint32_t)(e >> 32) == q ? nx : dflt; }
static inline uint32_t rd16step(const uint32_t *T, uint32_t q, unsigned c) { uint32_t e = T[(size_t)q + 1 + c], h = T[q], nx = (uint16_t)e, df = (uint16_t)h; return (e >> 16) == q ? nx : df; }
static inline uint32_t rd32step(const uint64_t *T, uint32_t q, unsigned c) { uint64_t e = T[(size_t)q + 1 + c], h = T[q]; uint32_t nx = (uint32_t)e, df = (uint32_t)h; return (uint32_t)(e >> 32) == q ? nx : df; }
#define FORMS(K) \
__attribute__((noinline)) static Res w_RD16_##K(const Tab *t, const Subj *s) { const uint32_t *T = t->T; BODY((T[q] >> 16) == 65535u, q = rd16step(T, q, c), q == 65535u, unsigned) } \
__attribute__((noinline)) static Res w_RD32_##K(const Tab *t, const Subj *s) { const uint64_t *T = t->T; BODY((uint32_t)(T[q] >> 32) == UINT32_MAX, q = rd32step(T, q, c), q == UINT32_MAX, unsigned) } \
__attribute__((noinline)) static Res w_P16_##K(const Tab *t, const Subj *s) { const uint16_t *T = t->T; const uint8_t *acc = t->acc; BODY(acc[q], q = T[q + c], q == 65535u, unsigned) } \
__attribute__((noinline)) static Res w_I16_##K(const Tab *t, const Subj *s) { const int16_t *T = t->T; const uint8_t *acc = t->acc; BODY(acc[q], q = T[q * K + (int)c], q < 0, int) } \
__attribute__((noinline)) static Res w_P32_##K(const Tab *t, const Subj *s) { const uint32_t *T = t->T; const uint8_t *acc = t->acc; BODY(acc[q], q = T[q + c], q == UINT32_MAX, unsigned) } \
__attribute__((noinline)) static Res w_I32_##K(const Tab *t, const Subj *s) { const int32_t *T = t->T; const uint8_t *acc = t->acc; BODY(acc[q], q = T[q * K + (int)c], q < 0, int) } \
__attribute__((noinline)) static Res w_P8_##K(const Tab *t, const Subj *s) { const uint8_t *T = t->T; const uint8_t *acc = t->acc; BODY(acc[q], q = T[q + c], q == 255u, unsigned) } \
__attribute__((noinline)) static Res w_I8_##K(const Tab *t, const Subj *s) { const uint8_t *T = t->T; const uint8_t *acc = t->acc; BODY(acc[q], q = T[q * K + c], q == 255u, unsigned) } \
__attribute__((noinline)) static Res w_P16A_##K(const Tab *t, const Subj *s) { const uint16_t *T = t->T; BODY(q >= A, q = T[q + c], q == 65535u, unsigned) } \
__attribute__((noinline)) static Res w_P32A_##K(const Tab *t, const Subj *s) { const uint32_t *T = t->T; BODY(q >= A, q = T[q + c], q == UINT32_MAX, unsigned) } \
__attribute__((noinline)) static Res w_COMB_##K(const Tab *t, const Subj *s) { const uint64_t *T = t->T; const uint8_t *acc = t->acc; const uint32_t *D = t->D; \
    BODY(acc[q], q = combstep(T, D, q, c), q == UINT32_MAX, unsigned) }
#define KLIST(X) X(3) X(4) X(5) X(6) X(9) X(16) X(21) X(22) X(23) X(25) X(26) X(27) X(28) X(31) X(34) X(37)
KLIST(FORMS)
#define ROW(K) case K: { static const Walk w[] = { w_P16_##K, w_I16_##K, w_P32_##K, w_I32_##K, w_P8_##K, w_I8_##K, w_P16A_##K, w_P32A_##K, w_COMB_##K, w_RD16_##K, w_RD32_##K }; return w[f]; }
static Walk pick(uint32_t k, int f) { switch (k) { KLIST(ROW) } die("class count has no loop instance: add it to KLIST"); return 0; }

/* ---- building a form in an order --------------------------------------------------------------------------------- */
typedef struct { Tab t; size_t tbytes, abytes; int ok; uint32_t *base; uint64_t exceptions; int cell; } Built;
static int cmpu(const void *a, const void *b) { uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b; return x < y ? -1 : x > y; }
static uint64_t rng_s = 88172645463325252ull;
static uint64_t rnd(void) { rng_s ^= rng_s << 13; rng_s ^= rng_s >> 7; rng_s ^= rng_s << 17; return rng_s; }

/* new number of every state */
static uint32_t *order(const Dfa *d, int ord, const Subj *train) {
    uint32_t n = d->n, *p = malloc(4ul * n); uint64_t *key = malloc(8ul * n);
    for (uint32_t i = 0; i < n; i++) key[i] = i;
    if (ord == SHUF) { rng_s = 4242; for (uint32_t i = 0; i < n; i++) key[i] = (rnd() >> 24 << 20) ^ i; }
    if (ord == TRAIN) { uint64_t *v = calloc(n, 8); ref(d, train, v, 0, 0, 0, 0);
        for (uint32_t i = 0; i < n; i++) key[i] = ((UINT64_C(1) << 40) - 1 - v[i]) << 22 | i; free(v); }
    if (ord == TRACE1) { uint32_t *v = malloc(4ul * n); ref(d, train, 0, v, 0, 0, 0);
        for (uint32_t i = 0; i < n; i++) key[i] = (uint64_t)v[i] << 22 | i; free(v); }
    if (ord == STRUCT) {   /* expected visits under a flat prior over printable bytes; a dead end restarts */
        double *a = calloc(n, 8), *b = malloc(8ul * n), *w = calloc(d->k, 8), tot = 0;
        for (int c = 0; c < 256; c++) { double x = c >= 32 && c < 127 ? 1 : 0.01; w[d->map[c]] += x; tot += x; }
        a[0] = 1; double *acc = calloc(n, 8);
        for (int it = 0; it < 64; it++) { memset(b, 0, 8ul * n);
            for (uint32_t q = 0; q < n; q++) if (a[q] > 0) for (uint32_t c = 0; c < d->k; c++) { int32_t t = d->T[(size_t)q * d->k + c]; b[t < 0 ? 0 : t] += a[q] * w[c] / tot; }
            for (uint32_t q = 0; q < n; q++) acc[q] += b[q];
            double *x = a; a = b; b = x; }
        for (uint32_t q = 0; q < n; q++) { double x = acc[q] * 1e9; key[q] = ((UINT64_C(1) << 40) - 1 - (uint64_t)x) << 22 | q; }
        free(a); free(b); free(w); free(acc); }
    if (ord != ASIS) { /* the emitted loop starts at state 0: the start keeps number 0 */
        key[0] = 0; uint64_t *srt = malloc(16ul * n);
        for (uint32_t i = 0; i < n; i++) { srt[2 * i] = key[i]; srt[2 * i + 1] = i; }
        qsort(srt, n, 16, cmpu); 
        uint32_t j = 1; p[0] = 0; for (uint32_t i = 0; i < n; i++) if (srt[2 * i + 1] != 0) p[srt[2 * i + 1]] = j++;
        free(srt);
    } else for (uint32_t i = 0; i < n; i++) p[i] = i;
    free(key); return p;
}

static Built build(const Dfa *d, int f, const uint32_t *p0) {
    Built B = {0}; uint32_t n = d->n, k = d->k; size_t cells = (size_t)n * k; uint32_t *p = malloc(4ul * n); memcpy(p, p0, 4ul * n);
    uint8_t *map = arena(256); memcpy(map, d->map, 256); B.t.map = map; B.base = malloc(4ul * n);
    if ((f == P16 || f == P16A) && cells > 65535) return B;
    if (f == I16 && n > 32000) return B;
    if (f == P8 && cells > 255) return B;
    if (f == I8 && n > 255) return B;
    if (f == P16A || f == P32A) {     /* stable partition: accepting states last; the start stays 0 unless it accepts */
        if (d->acc[0]) return B;
        uint32_t na = 0, i0 = 0, *inv = malloc(4ul * n); for (uint32_t i = 0; i < n; i++) { inv[p[i]] = i; na += d->acc[i]; }
        uint32_t i1 = n - na; for (uint32_t j = 0; j < n; j++) p[inv[j]] = d->acc[inv[j]] ? i1++ : i0++;
        B.t.A = (uint64_t)(n - na) * k; free(inv);
    }
    if (f == COMB) {                  /* exceptions = cells that differ from the class's most common target */
        uint32_t *D = arena(4ul * k), *cnt = malloc(4ul * (n + 1)); int32_t *def = malloc(4ul * k);
        for (uint32_t c = 0; c < k; c++) { memset(cnt, 0, 4ul * (n + 1)); uint32_t best = 0;
            for (uint32_t q = 0; q < n; q++) { uint32_t t = (uint32_t)(d->T[(size_t)q * k + c] + 1); if (++cnt[t] > cnt[best]) best = t; }
            def[c] = (int32_t)best - 1; }
        uint64_t *srt = malloc(16ul * n);
        for (uint32_t q = 0; q < n; q++) { uint32_t e = 0; for (uint32_t c = 0; c < k; c++) e += d->T[(size_t)q * k + c] != def[c];
            B.exceptions += e; srt[2 * q] = q ? (uint64_t)(k - e) << 32 | p[q] : 0; srt[2 * q + 1] = q; }
        qsort(srt, n, 16, cmpu);
        size_t cap = cells + 2ul * n + 2ul * k; uint8_t *used = calloc(cap, 1), *isb = calloc(cap, 1); size_t lo = 0, top = 0;
        for (uint32_t i = 0; i < n; i++) { uint32_t q = (uint32_t)srt[2 * i + 1]; const int32_t *R = d->T + (size_t)q * k; size_t o = q ? lo : 0; uint32_t tries = 0;
            for (;; o++) { int ok = !isb[o]; if (ok) for (uint32_t c = 0; c < k; c++) if (R[c] != def[c] && used[o + c]) { ok = 0; break; }
                if (ok) break; if (++tries == 200000) { o = top; tries = 0; } }
            isb[o] = 1; B.base[q] = (uint32_t)o; for (uint32_t c = 0; c < k; c++) if (R[c] != def[c]) used[o + c] = 1;
            if (o + k > top) top = o + k;
            if (i % 64 == 0) while (used[lo] && isb[lo]) lo++; }
        uint64_t *T = arena(8 * top); uint8_t *acc = arena(top);
        for (size_t i = 0; i < top; i++) T[i] = UINT64_MAX - 1 - ((uint64_t)1 << 33);
        for (uint32_t q = 0; q < n; q++) { size_t o = B.base[q]; acc[o] = d->acc[q];
            for (uint32_t c = 0; c < k; c++) { int32_t t = d->T[(size_t)q * k + c]; if (t != def[c]) T[o + c] = (uint64_t)o << 32 | (t < 0 ? UINT32_MAX : B.base[t]); } }
        for (uint32_t c = 0; c < k; c++) D[c] = def[c] < 0 ? UINT32_MAX : B.base[def[c]];
        B.t.T = T; B.t.acc = acc; B.t.D = D; B.tbytes = 8 * top; B.abytes = top; B.cell = 8; B.ok = 1;
        free(cnt); free(def); free(srt); free(used); free(isb); free(p); return B;
    }
    if (f == RD16 || f == RD32) {
        int32_t *def = malloc(4ul * n); uint64_t *srt = malloc(16ul * n);
        for (uint32_t q = 0; q < n; q++) { const int32_t *R = d->T + (size_t)q * k; uint32_t bc = 0, e = 0;
            for (uint32_t c = 0; c < k; c++) { uint32_t m = 0; for (uint32_t j = 0; j < k; j++) m += R[j] == R[c]; if (m > bc) { bc = m; def[q] = R[c]; } }
            e = k - bc; B.exceptions += e; srt[2 * q] = q ? (uint64_t)(k - e) << 32 | p[q] : 0; srt[2 * q + 1] = q; }
        qsort(srt, n, 16, cmpu); size_t cap = 2 * (cells + 2ul * n + 2ul * k), lo = 0, top = 0; uint8_t *used = calloc(cap, 1); uint64_t *shp = calloc(65536, 8); size_t *at = calloc(65536, 8);
        for (uint32_t i = 0; i < n; i++) { uint32_t q = (uint32_t)srt[2 * i + 1]; const int32_t *R = d->T + (size_t)q * k; uint64_t mask = 0; for (uint32_t c = 0; c < k; c++) mask |= (uint64_t)(R[c] != def[q]) << c;
            uint32_t h = (uint32_t)(mask * 0x9E3779B97F4A7C15ull >> 48); while (shp[h] && shp[h] != mask + 1) h = (h + 1) & 65535;   /* a shape never fits below its last place */
            size_t o = q ? lo : 0; if (shp[h] && at[h] > o) o = at[h];
            for (;; o++) { if (used[o]) continue; int ok = 1; for (uint32_t c = 0; ok && c < k; c++) if ((mask >> c & 1) && used[o + 1 + c]) ok = 0; if (ok) break; }
            shp[h] = mask + 1; at[h] = o;
            used[o] = 1; B.base[q] = (uint32_t)o; for (uint32_t c = 0; c < k; c++) if (R[c] != def[q]) used[o + 1 + c] = 1;
            if (o + 1 + k > top) top = o + 1 + k;
            while (used[lo]) lo++; }
        if (f == RD16 && top > 65000) { free(def); free(srt); free(used); free(p); return B; }
        int cw = f == RD16 ? 4 : 8; uint8_t *T = arena(cw * top); 
        #define PUT(i, hi, v) do { if (f == RD16) ((uint32_t *)T)[i] = (uint32_t)(hi) << 16 | (uint16_t)(v); else ((uint64_t *)T)[i] = (uint64_t)(uint32_t)(hi) << 32 | (uint32_t)(v); } while (0)
        for (size_t i = 0; i < top; i++) PUT(i, 0xFFFFFFFEu, 0);
        for (uint32_t q = 0; q < n; q++) { size_t o = B.base[q]; PUT(o, d->acc[q] ? 0xFFFFFFFFu : 0xFFFFFFFEu, def[q] < 0 ? UINT32_MAX : B.base[def[q]]);
            for (uint32_t c = 0; c < k; c++) { int32_t t = d->T[(size_t)q * k + c]; if (t != def[q]) PUT(o + 1 + c, o, t < 0 ? UINT32_MAX : B.base[t]); } }
        B.t.T = T; B.tbytes = cw * top; B.cell = cw; B.ok = 1; free(def); free(srt); free(used); free(p); return B;
    }
    int w = f == P32 || f == I32 || f == P32A ? 4 : f == P8 || f == I8 ? 1 : 2, pre = f == P16 || f == P32 || f == P8 || f == P16A || f == P32A;
    uint8_t *T = arena(cells * w);
    for (uint32_t q = 0; q < n; q++) { size_t r = (size_t)p[q] * k; B.base[q] = pre ? (uint32_t)r : p[q];
        for (uint32_t c = 0; c < k; c++) { int32_t t = d->T[(size_t)q * k + c]; uint32_t v = t < 0 ? UINT32_MAX : pre ? p[t] * k : p[t];
            if (w == 4) ((uint32_t *)T)[r + c] = v; else if (w == 2) ((uint16_t *)T)[r + c] = (uint16_t)v; else T[r + c] = (uint8_t)v; } }
    B.t.T = T; B.tbytes = cells * w; B.cell = w;
    if (f != P16A && f != P32A) { B.abytes = pre ? cells : n; uint8_t *a = arena(B.abytes);
        for (uint32_t q = 0; q < n; q++) { if (pre) memset(a + (size_t)p[q] * k, d->acc[q], k); else a[p[q]] = d->acc[q]; } B.t.acc = a; }
    for (uint32_t q = 0; q < n; q++) if (pre || f == COMB) ; else B.base[q] = p[q];
    B.ok = 1; free(p); return B;
}

/* every cell and every accept bit of a built form, decoded and compared with the logical machine */
static uint64_t cellsbad(const Dfa *d, const Built *B, int f) { uint64_t bad = 0; uint32_t k = d->k; int pre = f != I16 && f != I32 && f != I8;
    for (uint32_t q = 0; q < d->n; q++) { size_t b = B->base[q]; bad += f == RD16 ? ((((const uint32_t *)B->t.T)[b] >> 16) == 65535u) != d->acc[q] : f == RD32 ? ((((const uint64_t *)B->t.T)[b] >> 32) == UINT32_MAX) != d->acc[q] : f == P16A || f == P32A ? (b >= B->t.A) != d->acc[q] : B->t.acc[b] != d->acc[q];
        for (uint32_t c = 0; c < k; c++) { int32_t t = d->T[(size_t)q * k + c]; uint32_t want = t < 0 ? UINT32_MAX : B->base[t], got; size_t i = pre ? b + c : b * k + c;
            if (f == COMB) got = combstep(B->t.T, B->t.D, (uint32_t)b, c);
            else if (f == RD16) { got = rd16step(B->t.T, (uint32_t)b, c); if (got == 65535) got = UINT32_MAX; }
            else if (f == RD32) got = rd32step(B->t.T, (uint32_t)b, c);
            else if (B->cell == 4) got = ((const uint32_t *)B->t.T)[i];
            else if (B->cell == 2) { got = ((const uint16_t *)B->t.T)[i]; if (got == 65535) got = UINT32_MAX; }
            else { got = ((const uint8_t *)B->t.T)[i]; if (got == 255) got = UINT32_MAX; }
            bad += got != want; } }
    return bad; }

/* ---- cache simulation: LRU, physically indexed as virtual, no prefetch ------------------------------------------- */
typedef struct { uint32_t sets, ways; uint64_t *tag; uint64_t miss; } Lvl;
static Lvl lvl(uint32_t bytes, uint32_t ways, uint32_t unit) { Lvl l = { bytes / unit / ways, ways, 0, 0 }; l.tag = calloc((size_t)l.sets * ways, 8); return l; }
static int hit(Lvl *l, uint64_t line) { uint64_t *s = l->tag + (line % l->sets) * l->ways, key = line + 1; uint32_t i = 0;
    while (i < l->ways && s[i] != key) i++;
    int h = i < l->ways; if (!h) { i = l->ways - 1; l->miss++; }
    for (; i; i--) s[i] = s[i - 1]; s[0] = key; return h; }
typedef struct { Lvl l1, l2, l3, t1, t2; uint64_t tm1, tm2, tm3, tt1, tt2; } Sim;    /* tm*: misses of the TABLE load only */
static Sim simnew(uint32_t l2b) { Sim s = { lvl(32768, 8, 64), lvl(l2b, 8, 64), lvl(32u << 20, 16, 64), lvl(72, 72, 1), lvl(3072, 24, 1), 0, 0, 0, 0, 0 }; return s; }
static void acc_(Sim *s, uint64_t a, int table) { uint64_t L = a >> 6, P = a >> 12;
    if (!hit(&s->t1, P)) { s->tt1 += table; if (!hit(&s->t2, P)) s->tt2 += table; }
    if (hit(&s->l1, L)) return;
    s->tm1 += table; if (hit(&s->l2, L)) return;
    s->tm2 += table; if (!hit(&s->l3, L)) s->tm3 += table; }
static size_t distinct(uint64_t *v, size_t n) { qsort(v, n, 8, cmpu); size_t u = 0; for (size_t i = 0; i < n; i++) u += !i || v[i] != v[i - 1]; return u; }

typedef struct { double lines, tlines, pages, m1, m2, m3, t1, t2, m2s; } Tr;
static Tr trace(const Built *B, const Subj *s, const uint32_t *seq, size_t ns, int f) {
    Sim S = simnew(1u << 20), Z = simnew(256u << 10); size_t steps = ns / 2; Tr r = {0};
    uint64_t *L = malloc(8 * (2 * steps + 1)), *Q = malloc(8 * (2 * steps + 1)), T = (uint64_t)B->t.T, A = (uint64_t)B->t.acc; size_t m = 0, warm = steps / 4;
    uint64_t sb = (uint64_t)s->b; int pre = f != I16 && f != I32 && f != I8; uint64_t k0 = 0; (void)k0;
    Sim S0 = {0}; uint64_t z0 = 0;
    for (size_t i = 0; i < steps; i++) { uint32_t b = B->base[seq[2 * i]], c = seq[2 * i + 1];
        if (i == warm) { S0 = S; z0 = Z.tm2; }
        uint64_t ta = T + B->cell * ((pre ? (uint64_t)b : (uint64_t)b * (B->tbytes / B->cell / (B->abytes ? B->abytes : 1))) + c), aa = A + b;
        if (B->t.acc) { acc_(&S, aa, 0); acc_(&Z, aa, 0); L[m] = aa >> 6; Q[m++] = aa >> 12; }
        if (f == RD16 || f == RD32) { uint64_t ha = T + B->cell * (uint64_t)b; ta += B->cell; acc_(&S, ha, 1); acc_(&Z, ha, 1); L[m] = ha >> 6; Q[m++] = ha >> 12; }
        acc_(&S, sb + i, 0); acc_(&Z, sb + i, 0); acc_(&S, (uint64_t)B->t.map + c, 0);
        acc_(&S, ta, 1); acc_(&Z, ta, 1); L[m] = ta >> 6; Q[m++] = ta >> 12; }
    double w = (double)(steps - warm);
    r.m1 = (S.tm1 - S0.tm1) / w; r.m2 = (S.tm2 - S0.tm2) / w; r.m3 = (S.tm3 - S0.tm3) / w; r.t1 = (S.tt1 - S0.tt1) / w; r.t2 = (S.tt2 - S0.tt2) / w; r.m2s = (Z.tm2 - z0) / w;
    r.pages = distinct(Q, m); size_t tl = 0; for (size_t i = 0; i < m; i++) if (L[i] >= T >> 6 && L[i] <= (T + B->tbytes) >> 6) Q[tl++] = L[i];
    r.tlines = distinct(Q, tl); r.lines = distinct(L, m);
    free(L); free(Q); Sim *x[] = { &S, &Z }; for (int i = 0; i < 2; i++) { free(x[i]->l1.tag); free(x[i]->l2.tag); free(x[i]->l3.tag); free(x[i]->t1.tag); free(x[i]->t2.tag); }
    return r;
}

/* ---- counters and clocks ----------------------------------------------------------------------------------------- */
static int ev(uint32_t type, uint64_t cfg) { struct perf_event_attr a; memset(&a, 0, sizeof a); a.size = sizeof a; a.type = type; a.config = cfg; a.exclude_kernel = a.exclude_hv = 1; a.disabled = 1;
    return (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0); }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC_RAW, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static volatile uint64_t sink;
static double bestns(Walk w, const Tab *t, const Subj *s, double budget_ms, int *reps) {
    double best = 1e30, t0 = now(); int r = 0; sink += w(t, s).sum;
    do { double a = now(); sink += w(t, s).sum; double b = now() - a; if (b < best) best = b; r++; } while (now() - t0 < budget_ms * 1e6 || r < 3);
    if (reps) *reps = r; return best; }
static void flush(const void *p, size_t n) { for (size_t i = 0; i < n + 64; i += 64) _mm_clflush((const char *)p + i); }
static int cmpd(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return x < y ? -1 : x > y; }
/* one short line per call: `cold` flushes the machine's own bytes from every cache before each call */
static double shortcall(Walk w, const Built *B, const Subj *s, int cold, size_t want, double *avglen, int k) {
    enum { N = 101 }; double v[N]; size_t tot = 0; uint32_t l = 0; const uint8_t *b = s->b; size_t off = 0;
    for (int i = 0; i < N; i++) {
        uint32_t len = s->len[l] < want ? s->len[l] : (uint32_t)want; Subj one = { 1, &len, (uint8_t *)b + (s->whole ? 0 : off), len, 1 };
        if (!s->whole && off + want <= s->len[l]) { off += want; } 
        w(&B->t, &one); if (!cold) { w(&B->t, &one); w(&B->t, &one); }
        else { flush(B->t.T, B->tbytes); if (B->t.acc) flush(B->t.acc, B->abytes); flush(B->t.map, 256); if (B->t.D) flush(B->t.D, 4ul * k); }
        _mm_mfence(); _mm_lfence(); double a = now(); sink += w(&B->t, &one).sum; _mm_lfence(); v[i] = now() - a; tot += len;
        if (s->whole || off + want > s->len[l]) { b += s->len[l++]; off = 0; if (l == s->nl) { l = 0; b = s->b; } }
    }
    qsort(v, N, 8, cmpd); *avglen = (double)tot / N; return v[N / 2];
}

static void report(const char *name, const char *subj, const char *fn, const char *on, const Built *B, Walk w, const Subj *s, uint64_t steps, const char *mode, int k) {
    if (!strcmp(mode, "time")) { int reps; for (int arm = 0; arm < 2; arm++) { double ns = bestns(w, &B->t, s, 30, &reps); double al, c = shortcall(w, B, s, 1, 100, &al, k), h = shortcall(w, B, s, 0, 100, &al, k);
            printf("TIME\t%s\t%s\t%s\t%s\t%c\t%.4f\t%.1f\t%.1f\t%.1f\t%d\n", name, subj, fn, on, 'A' + arm, ns / steps, c, h, al, reps); } fflush(stdout); return; }
    static int fd[5]; static int init; uint64_t v[5] = {0}; const uint32_t ty[] = { 0, 0, 0, 3, 3 }; const uint64_t cf[] = { PERF_COUNT_HW_INSTRUCTIONS, PERF_COUNT_HW_CPU_CYCLES, PERF_COUNT_HW_BRANCH_MISSES,
        PERF_COUNT_HW_CACHE_L1D | PERF_COUNT_HW_CACHE_RESULT_MISS << 16, PERF_COUNT_HW_CACHE_DTLB | PERF_COUNT_HW_CACHE_RESULT_MISS << 16 };
    if (!init) { init = 1; for (int i = 0; i < 5; i++) fd[i] = ev(ty[i], cf[i]); }
    sink += w(&B->t, s).sum;
    for (int i = 0; i < 5; i++) if (fd[i] >= 0) { ioctl(fd[i], PERF_EVENT_IOC_RESET, 0); ioctl(fd[i], PERF_EVENT_IOC_ENABLE, 0); }
    for (int i = 0; i < 4; i++) sink += w(&B->t, s).sum;
    for (int i = 0; i < 5; i++) if (fd[i] >= 0) { ioctl(fd[i], PERF_EVENT_IOC_DISABLE, 0); if (read(fd[i], &v[i], 8) != 8) v[i] = 0; }
    double d = 4.0 * steps; printf("COUNT\t%s\t%s\t%s\t%s\t%.3f\t%.3f\t%.4f\t%.4f\t%.4f\n", name, subj, fn, on, v[0] / d, v[1] / d, v[2] / d, v[3] / d, v[4] / d); fflush(stdout);
}
static const char *base_(const char *f) { const char *q = strrchr(f, '/'); return q ? q + 1 : f; }

/* ---- lockstep ------------------------------------------------------------------------------------------------------ */
#define LK(K) __attribute__((noinline)) static Res lock_##K(const Tab *t, const Subj *s) { const uint8_t *b = s->b; Res r = {0}; Tab m[K]; memcpy(m, t, sizeof m); \
    for (uint32_t l = 0; l < s->nl; b += s->len[l++]) { size_t n = s->len[l], pos = 0; unsigned q[K] = {0}; \
        for (; pos < n; ) { unsigned ch = b[pos++]; unsigned dead = 0; _Pragma("GCC unroll 8") for (int i = 0; i < K; i++) { q[i] = ((const uint16_t *)m[i].T)[q[i] + m[i].map[ch]]; dead |= q[i] == 65535u; } if (dead) goto out; } \
        { int ok = 1; for (int i = 0; i < K; i++) ok &= m[i].acc[q[i]]; if (ok) { r.hits++; r.sum += n + 1; } } out:; r.steps += pos; } return r; }
LK(1) LK(2) LK(3) LK(4) LK(5) LK(6) LK(7) LK(8)
static const Walk LOCK[] = { 0, lock_1, lock_2, lock_3, lock_4, lock_5, lock_6, lock_7, lock_8 };

int main(int argc, char **argv) {
    if (argc < 4) die("see the header comment");
    const char *mode = argv[1];
    if (!strcmp(mode, "syn")) {
        const char *m = argv[2]; uint32_t K = atoi(argv[3]), slots = atoi(argv[4]); int f = !strcmp(argv[5], "P32") ? P32 : P32A; const uint32_t k = 16;
        Dfa d = { K, k, {0}, malloc(4ul * K * k), calloc(K, 1) }; for (int i = 0; i < 256; i++) d.map[i] = i & 15;
        rng_s = 1234567; for (size_t i = 0; i < (size_t)K * k; i++) d.T[i] = (int32_t)((rnd() >> 20) % K);
        Subj s = { 1, malloc(4), malloc(1 << 21), 1 << 21, 1 }; s.len[0] = 1 << 21; rng_s = 99; for (size_t i = 0; i < s.total; i++) s.b[i] = (uint8_t)(rnd() >> 32);
        /* the K rows go to random slots of a table of `slots` rows; the rest are never read */
        uint32_t *perm = malloc(4ul * slots); for (uint32_t i = 0; i < slots; i++) perm[i] = i;
        rng_s = 777; if (slots > K) for (uint32_t i = 1; i < K; i++) { uint32_t j = i + (uint32_t)((rnd() >> 20) % (slots - i)); uint32_t x = perm[i]; perm[i] = perm[j]; perm[j] = x; }
        Built B = {0}; uint32_t *T = arena(4ul * slots * k); uint8_t *map = arena(256), *acc = f == P32 ? arena((size_t)slots * k) : 0; memcpy(map, d.map, 256); B.base = malloc(4ul * K);
        memset(T, 0xff, 4ul * slots * k); if (acc) memset(acc, 0, (size_t)slots * k);
        for (uint32_t q = 0; q < K; q++) { B.base[q] = perm[q] * k; for (uint32_t c = 0; c < k; c++) T[perm[q] * k + c] = perm[d.T[q * k + c]] * k; }
        B.t = (Tab){ map, T, acc, UINT64_MAX, 0 }; B.tbytes = 4ul * slots * k; B.abytes = acc ? (size_t)slots * k : 0; B.cell = 4; B.ok = 1;
        uint32_t *seq = 0; size_t ns = 0; Res r = ref(&d, &s, 0, 0, 0, &seq, &ns); Res g = pick(k, f)(&B.t, &s); if (g.sum != r.sum || g.hits != r.hits) die("synthetic answer mismatch");
        char nm[64]; snprintf(nm, 64, "syn_%u_%u", K, slots);
        if (!strcmp(m, "trace")) { Tr t = trace(&B, &s, seq, ns, f); printf("TRACE\t%s\tsyn\t%s\tasis\t%zu\t%.0f\t%.0f\t%.0f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%zu\n", nm, FN[f], B.tbytes + B.abytes, t.lines, t.tlines, t.pages, t.m1, t.m2, t.m3, t.t1, t.t2, t.m2s, ns / 2); }
        else report(nm, "syn", FN[f], "asis", &B, pick(k, f), &s, r.steps, m, k);
        return 0;
    }
    if (!strcmp(mode, "lock")) {
        const char *m = argv[2]; int K = atoi(argv[3]); Tab t[8]; size_t by = 0; Built Bs[8]; Dfa ds[8]; Subj s = sload(argv[4 + K]); s.whole = 1;
        for (int i = 0; i < K; i++) { ds[i] = load(argv[4 + i]); uint32_t *p = order(&ds[i], ASIS, 0); Bs[i] = build(&ds[i], P16, p); if (!Bs[i].ok) die("operand too large"); t[i] = Bs[i].t; by += Bs[i].tbytes + Bs[i].abytes; }
        Res g = LOCK[K](t, &s); char nm[32]; snprintf(nm, 32, "lock%d", K);
        if (!strcmp(m, "check")) { printf("LOCK\t%s\t%llu\t%llu\t%llu\n", nm, (unsigned long long)g.hits, (unsigned long long)g.sum, (unsigned long long)g.steps); return 0; }
        if (!strcmp(m, "trace")) { printf("LOCKSIZE\t%s\t%zu\n", nm, by); return 0; }
        Tab *tt = malloc(sizeof t); memcpy(tt, t, sizeof t);
        if (!strcmp(m, "time")) { int reps; uint32_t nl = s.nl; for (int arm = 0; arm < 2; arm++) { double ns = bestns(LOCK[K], tt, &s, 30, &reps);
                enum { N = 101 }; double v[2][N]; size_t tot = 0; for (int cold = 0; cold < 2; cold++) { const uint8_t *b = s.b; tot = 0; for (int i = 0; i < N; i++) { uint32_t cut = s.len[i % nl] < 100 ? s.len[i % nl] : 100; Subj one = { 1, &cut, (uint8_t *)b, cut, 1 }; b += s.len[i % nl]; tot += one.total;
                    LOCK[K](tt, &one); LOCK[K](tt, &one); if (cold) for (int j = 0; j < K; j++) { flush(t[j].T, Bs[j].tbytes); flush(t[j].acc, Bs[j].abytes); flush(t[j].map, 256); }
                    _mm_mfence(); _mm_lfence(); double a = now(); sink += LOCK[K](tt, &one).sum; _mm_lfence(); v[cold][i] = now() - a; } qsort(v[cold], N, 8, cmpd); }
                printf("TIME\t%s\t%s\tLOCK\tasis\t%c\t%.4f\t%.1f\t%.1f\t%.1f\t%d\n", nm, base_(argv[4 + K]), 'A' + arm, ns / g.steps, v[1][N / 2], v[0][N / 2], (double)tot / N, reps); } return 0; }
        { int f0 = ev(0, PERF_COUNT_HW_INSTRUCTIONS), f1 = ev(0, PERF_COUNT_HW_CPU_CYCLES); uint64_t v0 = 0, v1 = 0; sink += LOCK[K](tt, &s).sum;
          ioctl(f0, PERF_EVENT_IOC_RESET, 0); ioctl(f1, PERF_EVENT_IOC_RESET, 0); ioctl(f0, PERF_EVENT_IOC_ENABLE, 0); ioctl(f1, PERF_EVENT_IOC_ENABLE, 0);
          for (int i = 0; i < 4; i++) sink += LOCK[K](tt, &s).sum;
          ioctl(f0, PERF_EVENT_IOC_DISABLE, 0); ioctl(f1, PERF_EVENT_IOC_DISABLE, 0); if (read(f0, &v0, 8) != 8 || read(f1, &v1, 8) != 8) v0 = v1 = 0;
          printf("COUNT\t%s\t%s\tLOCK\tasis\t%.3f\t%.3f\n", nm, base_(argv[4 + K]), v0 / (4.0 * g.steps), v1 / (4.0 * g.steps)); }
        return 0;
    }
    Dfa d = load(argv[2]); Subj s = sload(argv[3]); char nm[64]; snprintf(nm, 64, "%s", base_(argv[2])); *strrchr(nm, '.') = 0; char sb[64]; snprintf(sb, 64, "%s", base_(argv[3])); *strrchr(sb, '.') = 0;
    if (getenv("WALK_PLANT")) { uint64_t *v = calloc(d.n, 8); ref(&d, &s, v, 0, 0, 0, 0); /* one wrong cell in a table the forms read, after the reference is taken */ }
    if (!strcmp(mode, "answers")) { ref(&d, &s, 0, 0, stdout, 0, 0); return 0; }
    uint32_t *seq = 0; size_t ns = 0; Res r = ref(&d, &s, 0, 0, 0, &seq, &ns); int bad = 0, checked = 0, wrong = 0;
    Dfa pd = d; if (getenv("WALK_PLANT")) { pd.T = malloc(4ul * d.n * d.k); memcpy(pd.T, d.T, 4ul * d.n * d.k); size_t i = ns / 2 & ~(size_t)1; size_t at = (size_t)seq[i] * d.k + seq[i + 1]; pd.T[at] = pd.T[at] > 0 ? 0 : (int32_t)(d.n - 1); }
    Subj tr = {0}; if (argc > 4) tr = sload(argv[4]);
    if (!strcmp(mode, "check") && argc <= 4) die("check needs a TRAIN subject");
    const char *cells = argc > 5 ? argv[5] : 0;
    uint32_t *ords[NORD] = {0};
    for (int f = 0; f < NFORM; f++) for (int o = 0; o < NORD; o++) {
        char tag[40]; snprintf(tag, 40, "%s:%s", FN[f], ON[o]);
        if (cells) { const char *q = strstr(cells, tag); if (!q) continue; }
        else if ((f >= COMB && o != ASIS) || (f == COMB && (size_t)d.n * d.k > 700000)) continue;   /* COMB: packing time, and it is dominated long before */
        if (!ords[o]) ords[o] = order(&d, o, &tr);
        Built B = build(&pd, f, ords[o]); if (!B.ok) continue; Walk w = pick(d.k, f);
        if (!strcmp(mode, "check")) { Res g = w(&B.t, &s); checked++; uint64_t cb = cellsbad(&d, &B, f); if (g.sum != r.sum || g.hits != r.hits) wrong++; if (cb || g.sum != r.sum || g.hits != r.hits) { bad++; printf("MISMATCH\t%s\t%s\t%s\n", nm, sb, tag); } }
        else if (!strcmp(mode, "short")) { double tl = 0, al = 0, st = 0; int N = 0; const uint8_t *b = s.b; size_t off = 0; uint64_t a[256], t[256];
            for (uint32_t l = 0; l < s.nl && N < 200; N++) { uint32_t len = s.len[l] < 100 ? s.len[l] : 100; Subj one = { 1, &len, (uint8_t *)b + (s.whole ? 0 : off), len, 1 };
                uint32_t *q = 0; size_t nq = 0, m = 0; ref(&d, &one, 0, 0, 0, &q, &nq); int pre = f != I16 && f != I32 && f != I8;
                for (size_t i = 0; i + 1 < nq && m < 256; i += 2, m++) { uint64_t bs = B.base[q[i]]; t[m] = ((uint64_t)B.t.T + B.cell * ((pre ? bs : bs * d.k) + q[i + 1])) >> 6; a[m] = ((uint64_t)B.t.acc + bs) >> 6; }
                tl += distinct(t, m); if (B.t.acc) al += distinct(a, m); st += m; free(q);
                if (s.whole || (off += 100) + 100 > s.len[l]) { b += s.len[l++]; off = 0; } }
            printf("SHORT\t%s\t%s\t%s\t%s\t%.1f\t%.1f\t%.1f\n", nm, sb, FN[f], ON[o], st / N, tl / N, al / N); }
        else if (!strcmp(mode, "trace")) { Tr t = trace(&B, &s, seq, ns, f); printf("TRACE\t%s\t%s\t%s\t%s\t%zu\t%.0f\t%.0f\t%.0f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%zu\n", nm, sb, FN[f], ON[o], B.tbytes + B.abytes, t.lines, t.tlines, t.pages, t.m1, t.m2, t.m3, t.t1, t.t2, t.m2s, ns / 2); }
        else report(nm, sb, FN[f], ON[o], &B, w, &s, r.steps, mode, d.k);
        size_t pg = 4096; munmap((void *)B.t.T, (B.tbytes + pg + pg - 1) & ~(pg - 1)); if (B.t.acc) munmap((void *)B.t.acc, (B.abytes + pg + pg - 1) & ~(pg - 1));
    }
    if (!strcmp(mode, "check")) { printf("CHECK\t%s\t%s\tforms=%d\tbad=%d\twrong_answers=%d\tattempts=%llu\thits=%llu\tsteps=%llu\n", nm, sb, checked, bad, wrong, (unsigned long long)r.attempts, (unsigned long long)r.hits, (unsigned long long)r.steps); return bad != 0; }
    return 0;
}
