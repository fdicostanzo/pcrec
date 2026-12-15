/* spanspike crossover bench: each arm's skip kernel (xover_kern.h, from xform.body) walked over a 1 MiB
 * buffer of runs: L stay bytes then one exit byte, repeated. Two run-length laws:
 *   fix  every run exactly L (periodic: the exit branch predicts)
 *   geo  geometric run lengths with mean L (non-periodic: the [OPT-3-RUNEND] hazard)
 * Prints TSV: set arm form law L ns_per_byte ns_per_run (median of REPS, each >= MIN_MS).
 * usage: xover [REPS [MIN_MS]] */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "xover_kern.h"

static double now_ns(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e9 + t.tv_nsec; }
static unsigned long long xs = 88172645463325252ULL;
static unsigned long long rnd(void) { xs ^= xs << 13; xs ^= xs >> 7; xs ^= xs << 17; return xs; }
static int cmpd(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return x < y ? -1 : x > y; }

int main(int argc, char **argv)
{
    if (argc > 1 && !strcmp(argv[1], "check")) {
        /* every kernel against the plain definition: first q in [p, e) with s[q] in EXIT, else e */
        static unsigned char s[600];
        long bad = 0, n = 0;
        for (int it = 0; it < 200000; it++) {
            int dens = (int)(rnd() % 6);
            for (int i = 0; i < 600; i++) {
                unsigned r = (unsigned)rnd();
                s[i] = (r % 64) < (unsigned)dens ? (unsigned char)"\n\"' \t@\r"[r % 7] : (unsigned char)(r >> 8);
            }
            size_t p = rnd() % 600, e = p + rnd() % (600 - p + 1);
            for (size_t k = 0; k < sizeof KERN / sizeof KERN[0]; k++) {
                const char *ex = !strcmp(KERN[k].set, "nl") ? "\n" : !strcmp(KERN[k].set, "q2") ? "\"'" : "\t\n\v\f\r @";
                /* s[q] == 0 is never an exit byte (strchr would find the terminator) */
                size_t ref = p; while (ref < e && !(s[ref] && strchr(ex, s[ref]))) ref++;
                n++;
                if (KERN[k].ss(s, p, e) != ref) { if (bad++ < 5) printf("MISMATCH %s %s p=%zu e=%zu\n", KERN[k].set, KERN[k].arm, p, e); }
            }
        }
        printf("kernel check: %ld cases, %ld mismatches\n", n, bad);
        return bad != 0;
    }
    int reps = argc > 1 ? atoi(argv[1]) : 5;
    double min_ms = argc > 2 ? atof(argv[2]) : 20;
    enum { N = 1 << 20 };
    static unsigned char b[N + 64];
    static const int Ls[] = {1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 128, 256, 1024, 8192};
    printf("set\tarm\tform\tlaw\tL\tns_per_byte\tns_per_run\truns\n");
    for (int law = 0; law < 2; law++)
    for (size_t li = 0; li < sizeof Ls / sizeof Ls[0]; li++) {
        int Lr = Ls[li];
        const char *cur = "";
        for (size_t k = 0; k < sizeof KERN / sizeof KERN[0]; k++) {
            if (strcmp(cur, KERN[k].set)) {
                cur = KERN[k].set;
                unsigned char stayb = 'e', exitb = !strcmp(cur, "nl") ? '\n' : !strcmp(cur, "q2") ? '"' : ' ';
                xs = 88172645463325252ULL + (unsigned long long)Lr;
                size_t p = 0;
                while (p < N) {
                    size_t run = Lr;
                    if (law == 1) { run = 0; while (rnd() % (unsigned long long)(Lr + 1)) run++; }  /* geometric, mean Lr */
                    for (size_t i = 0; i < run && p < N; i++) b[p++] = stayb;
                    if (p < N) b[p++] = exitb;
                }
            }
            size_t runs = KERN[k].f(b, N);
            long passes = 1;
            for (;;) { double t0 = now_ns(); for (long i = 0; i < passes; i++) runs = KERN[k].f(b, N);
                       double dt = now_ns() - t0; if (dt >= min_ms * 1e6) break; passes *= 2; }
            double t[32];
            for (int r = 0; r < reps && r < 32; r++) {
                double t0 = now_ns();
                for (long i = 0; i < passes; i++) runs = KERN[k].f(b, N);
                t[r] = (now_ns() - t0) / passes;
            }
            qsort(t, (size_t)reps, sizeof(double), cmpd);
            printf("%s\t%s\t%s\t%s\t%d\t%.4f\t%.3f\t%zu\n", KERN[k].set, KERN[k].arm, KERN[k].form,
                   law ? "geo" : "fix", Lr, t[reps / 2] / N, t[reps / 2] / (double)runs, runs);
            fflush(stdout);
        }
    }
    return 0;
}
