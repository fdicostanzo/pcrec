/* One find-all pass of an artifact over FILE: matches, user instructions, a hash of every group of every match (NG groups). */
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>
int rx_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static long pass(const unsigned char *b, size_t n, unsigned long *h)
{
    static ptrdiff_t o[NG][2];
    long m = 0;
    for (size_t p = 0; p <= n; m++) {
        if (rx_search(b, n, p, o) != 1) break;
        for (int g = 0; h && g < NG; g++) *h = (*h * 1000003 + (unsigned long)o[g][0]) * 1000003 + (unsigned long)o[g][1];
        p = (size_t)o[0][1] + (o[0][1] == o[0][0]);
    }
    return m;
}
int main(int c, char **v)
{
    static unsigned char b[1 << 21];
    FILE *f = fopen(v[c - 1], "rb");
    const size_t n = f ? fread(b, 1, sizeof b, f) : 0;
    struct perf_event_attr a = { .type = PERF_TYPE_HARDWARE, .size = sizeof a, .config = PERF_COUNT_HW_INSTRUCTIONS, .disabled = 1, .exclude_kernel = 1, .exclude_hv = 1 };
    const int fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    unsigned long h = 1;
    uint64_t x = 0;
    const long m = pass(b, n, &h);
    if (fd < 0) return 7;
    ioctl(fd, PERF_EVENT_IOC_ENABLE, 0);
    pass(b, n, NULL);
    ioctl(fd, PERF_EVENT_IOC_DISABLE, 0);
    if (read(fd, &x, 8) != 8) return 6;
    printf("%ld %llu %lx\n", m, (unsigned long long)x, h);
    return 0;
}
