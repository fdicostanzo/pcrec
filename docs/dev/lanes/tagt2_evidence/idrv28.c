/* User instructions of one find-all pass over FILE by <p>_search, by arm; the groups of every match are compared with the first
 * arm's. Arms: today = the default artifact, dfa = --engine=dfa, plain = --no-captures. COPIES: the dfa arm counts the register
 * copies its walk runs, and nothing is measured. */
#define _GNU_SOURCE
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>
#ifndef ARM
typedef ptrdiff_t Pair[2];
int today_go(const unsigned char *, size_t, size_t, Pair *);
int dfa_go(const unsigned char *, size_t, size_t, Pair *);
int plain_go(const unsigned char *, size_t, size_t, Pair *);
unsigned long copies;
static long pass(int (*f)(const unsigned char *, size_t, size_t, Pair *), const unsigned char *b, size_t n, Pair *o, int hash, unsigned long *h, int *rc)
{
    long m = 0;
    *h = 1;
    for (size_t p = 0; p <= n; m++) {
        *rc = f(b, n, p, o);
        if (*rc <= 0) break;
        for (int g = 0; g < hash; g++) *h = (*h * 1000003 + (unsigned long)o[g][0]) * 1000003 + (unsigned long)o[g][1];
        p = (size_t)o[0][1] + (o[0][1] == o[0][0]);
    }
    return m;
}
int main(int c, char **v)
{
    static unsigned char b[1 << 21];
    static Pair o[NG];
    FILE *f = fopen(v[1], "rb");
    const size_t n = f ? fread(b, 1, sizeof b, f) : 0;
    struct perf_event_attr a = { .type = PERF_TYPE_HARDWARE, .size = sizeof a, .config = PERF_COUNT_HW_INSTRUCTIONS, .disabled = 1, .exclude_kernel = 1, .exclude_hv = 1 };
    const int fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    int (*arm[3])(const unsigned char *, size_t, size_t, Pair *) = { today_go, dfa_go, plain_go };
    unsigned long h0 = 0, h;
    long m0 = 0;
    (void)c;
    if (fd < 0) return 7;
    for (int j = 0; j < 3; j++) {
        int rc = 0;
        uint64_t x = 0;
        const long m = pass(arm[j], b, n, o, j == 2 ? 1 : NG, &h, &rc);
        const unsigned long k = copies;
        const unsigned long mine = h;
        ioctl(fd, PERF_EVENT_IOC_RESET, 0);
        ioctl(fd, PERF_EVENT_IOC_ENABLE, 0);
        pass(arm[j], b, n, o, 0, &h, &rc);
        ioctl(fd, PERF_EVENT_IOC_DISABLE, 0);
        if (read(fd, &x, 8) != 8) return 6;
        if (!j) m0 = m, h0 = mine;
        printf("%ld %d %s %llu %lu\n", m, rc, j == 2 ? (m == m0 ? "ok" : "DIFFERS") : m == m0 && mine == h0 ? "ok" : "DIFFERS", (unsigned long long)x, k);
        copies = 0;
    }
    return 0;
}
#endif
