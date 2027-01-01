/* instructions (user mode, never cycles) of one pattern's texts.   x KIND FILE ..   each FILE (4-byte length, bytes)*; KIND T: find-all on each subject, else one call from 0.
 * prints KIND, arm, instructions a round over FILE (the lowest of 5), the sum of the answers */
#define _GNU_SOURCE
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>
typedef ptrdiff_t sp[2]; typedef int F(const unsigned char *, size_t, size_t, sp *);
#define X(a) extern F a##_search;
#include "arms.h"
#undef X
#define X(a) { #a, a##_search },
static const struct { const char *n; F *f; } A[] = {
#include "arms.h"
};
static unsigned char *S[4096]; static size_t N[4096]; static int ns;
static long run(F *f, int all)
{
    sp o[300]; long h = 0;
    for (int i = 0; i < ns; i++)
        if (!all) h += f(S[i], N[i], 0, o) > 0 ? o[0][1] + 1 : 0;
        else for (size_t p = 0; p <= N[i] && f(S[i], N[i], p, o) > 0; p = (size_t)o[0][1] + (o[0][1] == o[0][0])) h = h * 31 + o[0][1] + 1;
    return h;
}
int main(int ac, char **v)
{
    struct perf_event_attr a = { .size = sizeof a, .type = PERF_TYPE_HARDWARE, .config = PERF_COUNT_HW_INSTRUCTIONS, .exclude_kernel = 1, .exclude_hv = 1 };
    int fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0); if (fd < 0) { perror("perf_event_open"); return 7; }
    for (int i = 1; i + 1 < ac; i += 2) {
        FILE *f = fopen(v[i + 1], "rb"); uint32_t k; ns = 0; if (!f) return 8;
        while (ns < 4096 && fread(&k, 4, 1, f) == 1) { S[ns] = malloc(k + 1); N[ns] = k; if (k && fread(S[ns], 1, k, f) != k) return 8; ns++; }
        fclose(f);
        for (size_t j = 0; j < sizeof A / sizeof *A; j++) {
            uint64_t best = UINT64_MAX, x, y; long h = 0;
            for (int r = 0; r < 5; r++) { if (read(fd, &x, 8) != 8) return 6; h = run(A[j].f, v[i][0] == 'T'); if (read(fd, &y, 8) != 8) return 6; if (y - x < best) best = y - x; }
            printf("%s\t%s\t%llu\t%ld\n", v[i], A[j].n, (unsigned long long)best, h);
        }
    }
    return 0;
}
