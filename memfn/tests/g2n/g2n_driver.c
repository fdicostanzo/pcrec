/* g2n_driver.c -- G2-N's guard-page driver (D27-blinded author).
 *
 * Built once per pattern, linking two artifacts of ONE pattern:
 *   von  -- compiled at -fmemfn-simd=armv8-a   (the arm under test)
 *   voff -- compiled at -fno-memfn-simd        (the control arm)
 *
 *   cc -O2 -I DIR g2n_driver.c DIR/von.c DIR/voff.c -o drv
 *   drv CASES          (CASES: "S idx startpos hex" lines, gen_g2n.py)
 *
 * The guard-page method of neon_v_d27_extract.md §4:
 *   LOW : the subject's first byte is the first byte of a readable page; the
 *         page below it is PROT_NONE (mapped, then mprotect'ed).
 *   HIGH: the subject's last byte is the last byte of a readable page; the
 *         page above it is PROT_NONE.
 * Every subject runs at BOTH placements, through three calls per arm:
 * <p>_search from 0, <p>_search from the case's startpos, and the find-all
 * iterator <p>_next to its end.  A SIGSEGV/SIGBUS during a call is caught
 * (sigsetjmp), named (pattern dir, subject, placement, arm, entry, fault
 * address relative to the guard) and counted; a call that does not return
 * within ALARM_S seconds is named and the driver exits 3.
 *
 * Self-witness: at start-up the driver reads one byte below the LOW arena's
 * data and one byte past the HIGH arena's data, each under sigsetjmp, and
 * prints "WITNESS LOW faulted" / "WITNESS HIGH faulted" only when each read
 * faulted inside its own guard page.  The checker fails a run without both.
 *
 * Counting by address: every entry call whose subject pointer is flush
 * against the LOW guard (s == low_data) or the HIGH guard (s + n ==
 * high_guard) is counted per placement.  The trailer prints those counts
 * and the counts of calls DRIVEN; the checker compares them with what was
 * generated.
 *
 * Output (stdout, deterministic): per (subject, placement, arm)
 *   R idx LOW|HIGH on|off s0=<ans> sp=<ans> all=<ans>
 * answers as gen_g2n.py writes them; then
 *   FAULT ... / HANG ... lines, and the trailer
 *   T subjects=N driven_low=A flush_low=B driven_high=C flush_high=D faults=F
 * Exit 0 when no fault and the counts agree, 1 otherwise.
 *
 * Sabotage (G2N_SABOTAGE env, for the runner's self-test only):
 *   fault   : pattern 00000, subject 0 at HIGH reads s[n] inside the
 *             guarded call (after the entry returned)
 *   noguard : the guard pages are left readable (the witnesses must vanish)
 *   hang    : pattern 00000, subject 0 at LOW spins inside the guarded call
 *             (the alarm must fire)
 */
#define _DARWIN_C_SOURCE 1
#define _GNU_SOURCE 1
#include <errno.h>
#include <setjmp.h>
#include <signal.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

#include "von.h"
#include "voff.h"

#define ALARM_S 20
#define MAXN (1u << 16)          /* the largest subject the driver accepts */
#define MAXMATCH (MAXN + 2)

static size_t pg;
static unsigned char *low_guard, *low_data;    /* [guard][data ...]        */
static unsigned char *high_data, *high_guard;  /* [... data][guard]        */
static size_t data_len;

static sigjmp_buf jb;
static volatile sig_atomic_t in_call;
static volatile void *fault_addr;
static volatile int fault_sig;

/* the context of the call in flight, for FAULT/HANG lines */
static const char *ctx_dir = "?";
static volatile long ctx_idx = -1;
static const char *volatile ctx_place = "?";
static const char *volatile ctx_arm = "?";
static const char *volatile ctx_entry = "?";

static void on_fault(int sig, siginfo_t *si, void *uc)
{
    (void)uc;
    if (!in_call) {
        signal(sig, SIG_DFL);
        raise(sig);
        return;
    }
    fault_sig = sig;
    fault_addr = si->si_addr;
    in_call = 0;
    siglongjmp(jb, 1);
}

static void on_alarm(int sig)
{
    (void)sig;
    char buf[512];
    int k = snprintf(buf, sizeof buf,
                     "HANG dir=%s subject=%ld placement=%s arm=%s entry=%s (no return in %ds)\n",
                     ctx_dir, (long)ctx_idx, ctx_place, ctx_arm, ctx_entry, ALARM_S);
    if (k > 0)
        (void)!write(1, buf, (size_t)k);
    _exit(3);
}

static int sab_fault, sab_noguard, sab_hang;

static void setup_arenas(void)
{
    pg = (size_t)sysconf(_SC_PAGESIZE);
    data_len = ((MAXN + pg - 1) / pg) * pg;
    unsigned char *a = mmap(NULL, pg + data_len, PROT_READ | PROT_WRITE,
                            MAP_PRIVATE | MAP_ANON, -1, 0);
    unsigned char *b = mmap(NULL, data_len + pg, PROT_READ | PROT_WRITE,
                            MAP_PRIVATE | MAP_ANON, -1, 0);
    if (a == MAP_FAILED || b == MAP_FAILED) {
        perror("mmap");
        exit(2);
    }
    low_guard = a;
    low_data = a + pg;
    high_data = b;
    high_guard = b + data_len;
    if (!sab_noguard) {
        if (mprotect(low_guard, pg, PROT_NONE) || mprotect(high_guard, pg, PROT_NONE)) {
            perror("mprotect");
            exit(2);
        }
    }
}

/* read one byte at p under sigsetjmp; 1 when it faulted inside [g, g+pg) */
static int witness(const unsigned char *p, const unsigned char *g)
{
    in_call = 1;
    fault_addr = 0;
    if (sigsetjmp(jb, 1) == 0) {
        volatile unsigned char c = *(volatile const unsigned char *)p;
        (void)c;
        in_call = 0;
        return 0;
    }
    const unsigned char *fa = (const unsigned char *)fault_addr;
    return fa >= g && fa < g + pg;
}

/* --------------------------------------------------------------------- */
static char *out_buf;      /* one answer string */
static size_t out_cap;

static void ab_reset(size_t *len) { *len = 0; out_buf[0] = 0; }

static void ab_put(size_t *len, const char *fmt, long a, long b)
{
    if (*len + 64 > out_cap) {
        out_cap = out_cap * 2 + 4096;
        out_buf = realloc(out_buf, out_cap);
        if (!out_buf) exit(2);
    }
    *len += (size_t)snprintf(out_buf + *len, out_cap - *len, fmt, a, b);
}

static void put_caps(size_t *len, ptrdiff_t (*caps)[2], int ncaps)
{
    for (int g = 0; g < ncaps; g++)
        ab_put(len, g ? ":%ld,%ld" : "%ld,%ld", (long)caps[g][0], (long)caps[g][1]);
}

typedef int (*searchfn)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
typedef int (*nextfn)(rx_iter *, ptrdiff_t (*)[2]);

struct arm {
    const char *name;
    searchfn search;
    nextfn next;
    int ncaps;
};

static long driven_low, flush_low, driven_high, flush_high, faults;

static void count_call(int high, const unsigned char *s, size_t n)
{
    if (high) {
        driven_high++;
        if (s + n == high_guard) flush_high++;
    } else {
        driven_low++;
        if (s == low_data) flush_low++;
    }
}

static void report_fault(void)
{
    const unsigned char *fa = (const unsigned char *)fault_addr;
    const char *where = "elsewhere";
    long off = 0;
    if (fa >= low_guard && fa < low_guard + pg) {
        where = "LOW-guard";
        off = (long)(fa - low_data);
    } else if (fa >= high_guard && fa < high_guard + pg) {
        where = "HIGH-guard";
        off = (long)(fa - high_guard);
    }
    printf("FAULT dir=%s subject=%ld placement=%s arm=%s entry=%s sig=%s addr=%s%+ld\n",
           ctx_dir, (long)ctx_idx, ctx_place, ctx_arm, ctx_entry,
           fault_sig == SIGBUS ? "SIGBUS" : "SIGSEGV", where, off);
    faults++;
}

/* one guarded call of _search; returns the formatted answer into *len */
static int guarded_search(const struct arm *A, const unsigned char *s, size_t n,
                          size_t from, ptrdiff_t (*caps)[2], int *rc)
{
    in_call = 1;
    if (sigsetjmp(jb, 1) == 0) {
        alarm(ALARM_S);
        *rc = A->search(s, n, from, caps);
        if (sab_fault && ctx_idx == 0 && ctx_place[0] == 'H')
            (void)*(volatile const unsigned char *)(s + n);
        if (sab_hang && ctx_idx == 0 && ctx_place[0] == 'L')
            for (;;) __asm__ volatile("");
        alarm(0);
        in_call = 0;
        return 0;
    }
    alarm(0);
    report_fault();
    return -1;
}

static void run_arm(const struct arm *A, const unsigned char *s, size_t n, size_t sp,
                    int high, long idx, const char *place)
{
    ptrdiff_t caps[64][2];
    size_t len;
    char a0[8192], asp[8192];
    int rc;

    ctx_idx = idx;
    ctx_place = place;
    ctx_arm = A->name;

    /* search from 0 */
    ctx_entry = "search@0";
    count_call(high, s, n);
    ab_reset(&len);
    if (guarded_search(A, s, n, 0, caps, &rc) < 0)
        ab_put(&len, "FAULT", 0, 0);
    else if (rc == 1)
        put_caps(&len, caps, A->ncaps);
    else if (rc == 0)
        ab_put(&len, "-", 0, 0);
    else
        ab_put(&len, "rc%ld", (long)rc, 0);
    snprintf(a0, sizeof a0, "%s", out_buf);

    /* search from startpos */
    ctx_entry = "search@sp";
    count_call(high, s, n);
    ab_reset(&len);
    if (guarded_search(A, s, n, sp, caps, &rc) < 0)
        ab_put(&len, "FAULT", 0, 0);
    else if (rc == 1)
        put_caps(&len, caps, A->ncaps);
    else if (rc == 0)
        ab_put(&len, "-", 0, 0);
    else
        ab_put(&len, "rc%ld", (long)rc, 0);
    snprintf(asp, sizeof asp, "%s", out_buf);

    /* find-all through the iterator */
    ctx_entry = "next";
    count_call(high, s, n);
    ab_reset(&len);
    {
        /* matches are buffered, then formatted: count first */
        static ptrdiff_t (*all)[2];
        static size_t allcap;
        size_t nm = 0;
        int bad = 0;
        rx_iter it = RX_ITER_INIT(s, n);
        in_call = 1;
        if (sigsetjmp(jb, 1) == 0) {
            alarm(ALARM_S);
            for (;;) {
                if ((nm + 1) * (size_t)A->ncaps > allcap) {
                    allcap = allcap * 2 + 1024;
                    all = realloc(all, allcap * sizeof *all);
                    if (!all) exit(2);
                }
                if (!A->next(&it, all + nm * (size_t)A->ncaps))
                    break;
                nm++;
                if (nm > MAXMATCH) { bad = 1; break; }
            }
            alarm(0);
            in_call = 0;
        } else {
            alarm(0);
            report_fault();
            bad = 2;
        }
        if (bad == 2)
            ab_put(&len, "FAULT", 0, 0);
        else if (bad == 1)
            ab_put(&len, "RUNAWAY", 0, 0);
        else if (it.rc != 0)
            ab_put(&len, "rc%ld", (long)it.rc, 0);
        else {
            ab_put(&len, "%ld", (long)nm, 0);
            for (size_t m = 0; m < nm; m++) {
                ab_put(&len, "/", 0, 0);
                put_caps(&len, all + m * (size_t)A->ncaps, A->ncaps);
            }
        }
    }
    printf("R %ld %s %s s0=%s sp=%s all=%s\n", idx, place, A->name, a0, asp, out_buf);
}

static int hexval(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return -1;
}

int main(int argc, char **argv)
{
    if (argc != 3) {
        fprintf(stderr, "usage: %s DIRNAME CASES\n", argv[0]);
        return 2;
    }
    ctx_dir = argv[1];
    const char *sab = getenv("G2N_SABOTAGE");
    if (sab) {
        int first = !strcmp(argv[1], "00000");   /* fault/hang: pattern 0 only */
        sab_fault = first && !strcmp(sab, "fault");
        sab_noguard = !strcmp(sab, "noguard");
        sab_hang = first && !strcmp(sab, "hang");
    }
    setvbuf(stdout, NULL, _IOFBF, 1 << 16);
    out_cap = 1 << 16;
    out_buf = malloc(out_cap);

    struct sigaction sa;
    memset(&sa, 0, sizeof sa);
    sa.sa_sigaction = on_fault;
    sa.sa_flags = SA_SIGINFO | SA_NODEFER;
    sigemptyset(&sa.sa_mask);
    sigaction(SIGSEGV, &sa, NULL);
    sigaction(SIGBUS, &sa, NULL);
    signal(SIGALRM, on_alarm);

    setup_arenas();
    if (witness(low_data - 1, low_guard))
        printf("WITNESS LOW faulted\n");
    if (witness(high_guard, high_guard))
        printf("WITNESS HIGH faulted\n");
    fflush(stdout);   /* a HANG exits by _exit: what was printed must be out */

    struct arm arms[2] = {
        { "on", von_search, von_next, VON_NCAPS },
        { "off", voff_search, voff_next, VOFF_NCAPS },
    };

    FILE *f = fopen(argv[2], "r");
    if (!f) {
        perror(argv[2]);
        return 2;
    }
    static char line[2 * MAXN + 128];
    static unsigned char subj[MAXN];
    long nsub = 0;
    while (fgets(line, sizeof line, f)) {
        long idx;
        size_t sp;
        int off = 0;
        if (sscanf(line, "S %ld %zu %n", &idx, &sp, &off) != 2 || off == 0) {
            fprintf(stderr, "bad case line\n");
            return 2;
        }
        const char *h = line + off;
        size_t n = 0;
        if (h[0] != '-') {
            while (hexval(h[0]) >= 0 && hexval(h[1]) >= 0) {
                if (n >= MAXN) { fprintf(stderr, "subject too long\n"); return 2; }
                subj[n++] = (unsigned char)(hexval(h[0]) * 16 + hexval(h[1]));
                h += 2;
            }
        }
        nsub++;
        /* LOW: first byte at the first byte of the page above the guard */
        memcpy(low_data, subj, n);
        for (int a = 0; a < 2; a++)
            run_arm(&arms[a], low_data, n, sp, 0, idx, "LOW");
        /* HIGH: last byte at the last byte below the guard */
        unsigned char *hs = high_guard - n;
        memcpy(hs, subj, n);
        for (int a = 0; a < 2; a++)
            run_arm(&arms[a], hs, n, sp, 1, idx, "HIGH");
        fflush(stdout);
    }
    fclose(f);
    printf("T subjects=%ld driven_low=%ld flush_low=%ld driven_high=%ld flush_high=%ld faults=%ld\n",
           nsub, driven_low, flush_low, driven_high, flush_high, faults);
    fflush(stdout);
    int ok = faults == 0 && flush_low == driven_low && flush_high == driven_high &&
             driven_low == nsub * 6 && driven_high == nsub * 6;
    return ok ? 0 : 1;
}
