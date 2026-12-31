/* loopstep cnt: jumps taken, instructions, cycles of one find-all.  cnt A.so TEXT..   -> TEXT matches jumps instructions wrong-guesses (user, exact; the least of 3 runs) */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <linux/perf_event.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>
typedef ptrdiff_t sp[2]; typedef int S(const unsigned char *, size_t, size_t, sp *);
static int ev(unsigned t, unsigned long c, int g) { struct perf_event_attr a = { 0 }; a.size = sizeof a; a.type = t; a.config = c; a.exclude_kernel = a.exclude_hv = 1; a.read_format = PERF_FORMAT_GROUP; a.disabled = g < 0; int f = (int)syscall(SYS_perf_event_open, &a, 0, -1, g, 0); if (f < 0) { perror("perf"); exit(7); } return f; }
int main(int n, char **v)
{
    void *h = dlopen(v[1], RTLD_NOW); if (!h) { puts(dlerror()); return 2; } S *f = (S *)dlsym(h, "rx_search"); if (!f) return 3; static sp o[70000]; static unsigned char b[1 << 20];
    int g = ev(PERF_TYPE_RAW, 0xc4, -1); ev(PERF_TYPE_HARDWARE, PERF_COUNT_HW_INSTRUCTIONS, g); ev(PERF_TYPE_HARDWARE, PERF_COUNT_HW_BRANCH_MISSES, g);
    for (int i = 2; i < n; i++) { FILE *q = fopen(v[i], "rb"); size_t z = fread(b, 1, sizeof b, q); fclose(q); long long m = 0, x[4], best[3] = { 1LL << 60, 1LL << 60, 1LL << 60 };
        for (int k = 0; k < 4; k++) { m = 0; ioctl(g, PERF_EVENT_IOC_RESET, PERF_IOC_FLAG_GROUP); ioctl(g, PERF_EVENT_IOC_ENABLE, PERF_IOC_FLAG_GROUP);
            for (size_t p = 0; p <= z && f(b, z, p, o) > 0; m++) p = o[0][1] > o[0][0] ? (size_t)o[0][1] : (size_t)o[0][0] + 1;
            ioctl(g, PERF_EVENT_IOC_DISABLE, PERF_IOC_FLAG_GROUP); if (read(g, x, 32) != 32) return 4; for (int j = 0; j < 3 && k; j++) if (x[j + 1] < best[j]) best[j] = x[j + 1]; }
        printf("%s\t%zu\t%lld\t%lld\t%lld\t%lld\n", strrchr(v[i], '/') + 1, z, m, best[0], best[1], best[2]); }
    return 0;
}
