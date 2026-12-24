/* lane capdesign2 (capdesign's drv.c with a third artifact): instructions per call (user space, perf_event) of three
 * artifacts of one pattern, `va` (today), `ta` (the full move to the DFA) and `sa` (the split), over cells read from stdin: NAME KIND POS HEXTEXT; KIND s = search from 0,
 * f = find-all by _next to the end, m = _match_caps at POS. Prints NAME KIND LEN MATCHES IA IB IC SAME. Answers of all three
 * are compared, every slot. Counting only: nothing is timed. */
#define _GNU_SOURCE
#include <linux/perf_event.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>
#include "va.h"
#include "ta.h"
#include "sa.h"
static int fd;
static void on(void) { ioctl(fd, PERF_EVENT_IOC_RESET, 0); ioctl(fd, PERF_EVENT_IOC_ENABLE, 0); }
static long long off(void) { long long v = 0; ioctl(fd, PERF_EVENT_IOC_DISABLE, 0); if (read(fd, &v, 8) != 8) v = -1; return v; }
#define NC VA_NCAPS
#define CAPACITY 20000
typedef struct { long n; long rc; ptrdiff_t c[CAPACITY][NC][2]; } Ans;
static Ans A, B, C;
#define DEF(P) \
static void __attribute__((noinline)) P##_run(char k, const unsigned char *s, size_t n, size_t pos, Ans *o) { \
    if (k == 's') { o->rc = P##_search(s, n, 0, o->c[0]); o->n = o->rc > 0; } \
    else if (k == 'm') { rx_ctx x = { 0 }; x.subject = s; x.len = n; x.pos = pos; \
        o->rc = P##_match_caps(&x, o->c[0]); o->n = o->rc >= 0; } \
    else { rx_iter it = rx_iter_init(s, n); long i = 0; while (i < CAPACITY && P##_next(&it, o->c[i]) > 0) i++; \
        o->n = i; o->rc = it.rc; } }
DEF(va) DEF(ta) DEF(sa)
static int hx(int c) { return c <= '9' ? c - '0' : c - 'a' + 10; }
int main(void)
{
    struct perf_event_attr a = { 0 };
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS;
    a.disabled = 1; a.exclude_kernel = 1; a.exclude_hv = 1;
    fd = (int)syscall(SYS_perf_event_open, &a, 0, -1, -1, 0);
    if (fd < 0) { perror("perf"); return 3; }
    static char line[300000]; static unsigned char s[140000];
    long long nul = 1LL << 60;
    for (int i = 0; i < 20; i++) { on(); long long v = off(); if (v < nul) nul = v; }
    while (fgets(line, sizeof line, stdin)) {
        char name[64], k; size_t pos; int at = 0;
        if (sscanf(line, "%63s %c %zu %n", name, &k, &pos, &at) < 3) continue;
        size_t n = 0; for (char *p = line + at; p[0] > ' ' && p[1] > ' '; p += 2) s[n++] = (unsigned char)(hx(p[0]) * 16 + hx(p[1]));
        unsigned char *h = malloc(n + 1); memcpy(h, s, n);
        long long ia = 1LL << 60, ib = ia, ic = ia;
        for (int i = 0; i < 7; i++) {
            memset(A.c[0], 0x55, sizeof A.c[0]); memset(B.c[0], 0x55, sizeof B.c[0]); memset(C.c[0], 0x55, sizeof C.c[0]);
            on(); va_run(k, h, n, pos, &A); long long v = off() - nul; if (v < ia) ia = v;
            on(); ta_run(k, h, n, pos, &B); v = off() - nul; if (v < ib) ib = v;
            on(); sa_run(k, h, n, pos, &C); v = off() - nul; if (v < ic) ic = v;
        }
        int same = A.n == B.n && A.rc == B.rc && A.n == C.n && A.rc == C.rc &&
            (A.n == 0 || (!memcmp(A.c, B.c, (size_t)A.n * sizeof A.c[0]) && !memcmp(A.c, C.c, (size_t)A.n * sizeof A.c[0])));
        printf("%s\t%c\t%zu\t%ld\t%lld\t%lld\t%lld\t%s\n", name, k, n, A.n, ia, ib, ic, same ? "same" : "DIFF");
        free(h);
    }
    return 0;
}
