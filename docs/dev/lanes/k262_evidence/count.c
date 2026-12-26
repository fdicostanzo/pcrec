/* count.c -- user-space instructions of ONE call of an artifact's rx_search (perf_event_open), smallest of five.
 * Build: gcc -O2 -shared -fPIC -o count.so count.c */
#include <linux/perf_event.h>
#include <stddef.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>
typedef int fn(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
long long count_call(fn *f, const unsigned char *s, size_t n, ptrdiff_t (*sp)[2], int *rc)
{
    struct perf_event_attr a;
    memset(&a, 0, sizeof a);
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS;
    a.disabled = 1; a.exclude_kernel = 1; a.exclude_hv = 1;
    int fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    long long best = -1, v;
    if (fd < 0) return -1;
    for (int i = 0; i < 5; i++) {
        ioctl(fd, PERF_EVENT_IOC_RESET, 0); ioctl(fd, PERF_EVENT_IOC_ENABLE, 0);
        *rc = f(s, n, 0, sp);
        ioctl(fd, PERF_EVENT_IOC_DISABLE, 0);
        if (read(fd, &v, sizeof v) == sizeof v && (best < 0 || v < best)) best = v;
    }
    close(fd);
    return best;
}
