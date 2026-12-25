/* price2.c -- instructions (perf, user mode) of one find-all by the artifact's iterator over each text file named
 * in argv; one line a text: matches, bytes, instructions. price2.py builds and reads it. */
#include "rx.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <linux/perf_event.h>
int main(int ac, char **av)
{
    struct perf_event_attr a;
    memset(&a, 0, sizeof a);
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS;
    a.disabled = 1; a.exclude_kernel = 1; a.exclude_hv = 1;
    int fd = syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    if (fd < 0) { perror("perf"); return 1; }
    for (int i = 1; i < ac; i++) {
        FILE *f = fopen(av[i], "rb");
        fseek(f, 0, 2);
        size_t n = ftell(f);
        rewind(f);
        unsigned char *s = malloc(n + 1);
        n = fread(s, 1, n, f);
        fclose(f);
        ptrdiff_t c[RX_NCAPS + 1][2];
        long k = 0;
        long long v;
        for (int pass = 0; pass < 2; pass++) {      /* the first pass warms the libc resolver */
            rx_iter it = RX_ITER_INIT(s, n);
            k = 0;
            ioctl(fd, PERF_EVENT_IOC_RESET, 0);
            ioctl(fd, PERF_EVENT_IOC_ENABLE, 0);
            while (rx_next(&it, c) > 0) k++;
            ioctl(fd, PERF_EVENT_IOC_DISABLE, 0);
            if (read(fd, &v, 8) != 8) return 1;
        }
        printf("%ld %zu %lld\n", k, n, v);
    }
    return 0;
}
