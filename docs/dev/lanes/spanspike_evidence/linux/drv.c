/* spanspike find-all driver: the bench's find-all advance rule (pcrec-bench timed.c, as lossread's drv.c).
 *
 * usage: drv SUBJECT [-r REPS] [-t MIN_MS] [-n PASSES]
 *   default: calibrate passes so one repetition takes >= MIN_MS (default 50), run REPS (default 7)
 *   repetitions, print one line:
 *     matches <m> hash <h> bytes <n> passes <k> med_ns <x> min_ns <y> max_ns <z>   (ns per pass)
 *   -n PASSES: no calibration, exactly PASSES passes once (for perf stat); prints the same line.
 * The answer (match count + an FNV-1a hash over every reported span) comes from the first pass and every
 * later pass must agree (exit 3 if not). */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include <stdint.h>
#include <time.h>

int rx_search(const unsigned char *subject, size_t subject_length, size_t search_from,
              ptrdiff_t (*capture_spans)[2]);

#ifdef SS_CENSUS
/* run-length census: exact lengths 0..63, then log2 buckets 64.. (bucket b covers [2^b, 2^(b+1))) */
#define SS_MAXSITE 64
static unsigned long long ss_exact[SS_MAXSITE][64], ss_log[SS_MAXSITE][40], ss_calls[SS_MAXSITE], ss_bytes[SS_MAXSITE];
void ss_census_rec(int site, size_t len)
{
    if (site < 0 || site >= SS_MAXSITE) return;
    ss_calls[site]++; ss_bytes[site] += len;
    if (len < 64) ss_exact[site][len]++;
    else { int b = 63 - __builtin_clzll((unsigned long long)len); ss_log[site][b]++; }
}
static void ss_census_dump(void)
{
    for (int s = 0; s < SS_MAXSITE; s++) {
        if (!ss_calls[s]) continue;
        printf("census site %d calls %llu bytes %llu", s, ss_calls[s], ss_bytes[s]);
        for (int i = 0; i < 64; i++) if (ss_exact[s][i]) printf(" =%d:%llu", i, ss_exact[s][i]);
        for (int b = 6; b < 40; b++) if (ss_log[s][b]) printf(" >=%llu:%llu", 1ULL << b, ss_log[s][b]);
        printf("\n");
    }
}
#endif

static ptrdiff_t caps[4096][2];

static double now_ns(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec * 1e9 + (double)ts.tv_nsec;
}

static long one_pass(const unsigned char *b, size_t n, uint64_t *hash)
{
    size_t pos = 0;
    long cnt = 0;
    uint64_t h = 1469598103934665603ULL;
    for (;;) {
        int r = rx_search(b, n, pos, caps);
        if (r == 0) break;
        if (r < 0) { printf("giveup %d\n", r); exit(4); }
        cnt++;
        size_t s = (size_t)caps[0][0], e = (size_t)caps[0][1];
        h = (h ^ (uint64_t)s) * 1099511628211ULL;
        h = (h ^ (uint64_t)e) * 1099511628211ULL;
        pos = e > s ? e : s + 1;
        if (pos > n) break;
    }
    *hash = h;
    return cnt;
}

static int cmpd(const void *a, const void *b)
{
    double x = *(const double *)a, y = *(const double *)b;
    return x < y ? -1 : x > y;
}

int main(int argc, char **argv)
{
    if (argc < 2) { fprintf(stderr, "usage: drv SUBJECT [-r REPS] [-t MIN_MS] [-n PASSES]\n"); return 2; }
    int reps = 7; double min_ms = 50; long fixed = 0;
    for (int i = 2; i + 1 < argc; i += 2) {
        if (!strcmp(argv[i], "-r")) reps = atoi(argv[i + 1]);
        else if (!strcmp(argv[i], "-t")) min_ms = atof(argv[i + 1]);
        else if (!strcmp(argv[i], "-n")) fixed = atol(argv[i + 1]);
    }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror(argv[1]); return 2; }
    fseek(f, 0, SEEK_END); long n = ftell(f); rewind(f);
    unsigned char *b = malloc((size_t)n + 64);
    if (fread(b, 1, (size_t)n, f) != (size_t)n) return 2;
    fclose(f);
    uint64_t h0, h;
    long m0 = one_pass(b, (size_t)n, &h0);
#ifdef SS_CENSUS
    printf("matches %ld hash %016llx bytes %ld\n", m0, (unsigned long long)h0, n);
    ss_census_dump();
    return 0;
#endif
    long passes = fixed;
    if (!passes) {
        passes = 1;
        for (;;) {
            double t0 = now_ns();
            for (long k = 0; k < passes; k++) one_pass(b, (size_t)n, &h);
            double dt = now_ns() - t0;
            if (dt >= min_ms * 1e6) break;
            long want = dt > 0 ? (long)(passes * (min_ms * 1e6 * 1.1) / dt) + 1 : passes * 10;
            passes = want > passes * 10 ? passes * 10 : want;
        }
    } else {
        reps = 1;
    }
    double *t = malloc(sizeof(double) * (size_t)reps);
    for (int r = 0; r < reps; r++) {
        double t0 = now_ns();
        for (long k = 0; k < passes; k++) {
            long m = one_pass(b, (size_t)n, &h);
            if (m != m0 || h != h0) { printf("UNSTABLE answer\n"); return 3; }
        }
        t[r] = (now_ns() - t0) / (double)passes;
    }
    qsort(t, (size_t)reps, sizeof(double), cmpd);
    printf("matches %ld hash %016llx bytes %ld passes %ld med_ns %.1f min_ns %.1f max_ns %.1f\n",
           m0, (unsigned long long)h0, n, passes, t[reps / 2], t[0], t[reps - 1]);
    return 0;
}
