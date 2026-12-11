/* tests/core/partition_check.c — [DFA-MIN-FAST] B1: the partition-refinement
 * primitive (src/ir/partition.c) against its CONTRACT and its DEFINITION,
 * below any compile (docs/design/dfa_engine/min_fast.md §"The primitive", §B1).
 *
 * The independent control (min_fast.md standing question 2(b)): drill (ii)'s
 * reference is written from the definition of the coarsest stable partition
 * of a labelled PARTIAL function: a pair table, every pair whose initial
 * blocks differ marked distinguishable, then marked to fixpoint wherever some
 * label is defined on one state and not the other, or leads both to a marked
 * pair. O(n^2 k) per round on n <= 64. It shares no code with Moore's loop or
 * with [Val12]'s, and it numbers its classes by lowest member on its own.
 *
 * Drills:
 *   (i)   literal mark/split/canon: the tie rule (d), the canonical numbering
 *         (e, sabotage S3665's red), an all-marked block (a), mark
 *         idempotency (c); `nb <= n` after every split;
 *   (ii)  pcrec_refine_coarsest vs the pair table: every partial machine over
 *         n <= 4 states and 2 labels (exhaustive, two initial partitions),
 *         then seeded random machines up to n = 64 with several initial
 *         blocks, self-loop (view) labels, unused labels in the middle and at
 *         the end (b), and shuffled transition order (sabotage S3663's red);
 *   (iii) a duplicate-(tail, label) input runs to completion with a block
 *         count <= n (memory safety only: `make asan` is the net);
 *   (iv)  one 20,000-state chain answered in under 0.1 s CPU.
 *
 * What it cannot see: the cord partition's own count (clause (b)'s nb <= m) is
 * internal; drill (ii)'s unused-label machines (nlabel up to 4x the labels
 * used) would overrun the cord storage without (b), which `make asan` sees and
 * a plain build may not. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "core/internal.h"

static int pass_n, fail_n;

static void ok(const char *what) { printf("PASS: %s\n", what); pass_n++; }
static void bad(const char *what) { fprintf(stderr, "FAIL: %s\n", what); fail_n++; }
static void expect(int cond, const char *what) { if (cond) ok(what); else bad(what); }

static int same(const int *a, const int *b, int n)
{
    return memcmp(a, b, (size_t)n * sizeof(int)) == 0;
}

/* ---- (i) the refinable partition on literals ---------------------------- */

#define LN 8
static int lst[7 * LN];

static void lit_init(PcrecPartition *p, int n)
{
    if (pcrec_partition_words(n) > sizeof lst / sizeof lst[0]) abort();
    pcrec_partition_init(p, n, lst);
}

static void drill_literals(void)
{
    PcrecPartition p;
    int out[LN], nb_ok = 1;

    /* (d) the smaller part takes the new index; on a tie, the marked part. */
    lit_init(&p, 6);
    int m1[] = { 4, 5 };          /* marked 2 of 6: the marked part is smaller */
    pcrec_partition_refine_by(&p, m1, 2);
    nb_ok &= p.nb <= p.n;
    expect(p.nb == 2 && p.blk[4] == 1 && p.blk[5] == 1 && p.blk[0] == 0,
           "(d) smaller marked part takes the new index");
    int m2[] = { 0, 1, 2 };       /* in block 0 = {0,1,2,3}: marked is larger */
    pcrec_partition_refine_by(&p, m2, 3);
    nb_ok &= p.nb <= p.n;
    expect(p.nb == 3 && p.blk[3] == 2 && p.blk[0] == 0 && p.blk[2] == 0,
           "(d) smaller UNMARKED part takes the new index");
    int m3[] = { 1 };             /* block 0 = {0,1,2}... */
    pcrec_partition_refine_by(&p, m3, 1);
    int m4[] = { 0 };             /* ...now {0,2}: a 1:1 tie */
    pcrec_partition_refine_by(&p, m4, 1);
    nb_ok &= p.nb <= p.n;
    expect(p.nb == 5 && p.blk[1] == 3 && p.blk[0] == 4 && p.blk[2] == 0,
           "(d) on a tie the MARKED part takes the new index");

    /* (e) canonical numbering: blocks ranked by LOWEST element. Here the
     * block of elements 0..5 is 4, 3, 0, 2, 1, 1, so ranks by lowest member
     * are 0 -> 0, 1 -> 1, 2 -> 2, 3 -> 3, {4,5} -> 4. */
    int nc = pcrec_partition_canon(&p, out);
    int want_c[] = { 0, 1, 2, 3, 4, 4 };
    expect(nc == 5 && same(out, want_c, 6), "(e) canon ranks blocks by lowest element");
    lit_init(&p, 5);
    int m5[] = { 0, 4 };
    pcrec_partition_refine_by(&p, m5, 2);   /* {0,4} new block 1, {1,2,3} stays 0 */
    nc = pcrec_partition_canon(&p, out);
    int want_e[] = { 0, 1, 1, 1, 0 };
    expect(nc == 2 && p.blk[0] == 1 && same(out, want_e, 5),
           "(e) canon renumbers a block whose index is not its rank");
    /* A tie split gives the MARKED part the new index: blk = 1,0,0,1. Lowest-
     * element ranking gives 0,1,1,0; ranking by each block's FIRST STORED
     * element or by its HIGHEST gives 1,0,0,1 (r139 CHECKS-4). */
    lit_init(&p, 4);
    int m6[] = { 3, 0 };
    pcrec_partition_refine_by(&p, m6, 2);
    nc = pcrec_partition_canon(&p, out);
    int want_f[] = { 0, 1, 1, 0 };
    expect(nc == 2 && same(out, want_f, 4),
           "(e) canon ranks by lowest element, not first stored or highest");

    /* (a) an all-marked block does not split, keeps its index, clears marks. */
    lit_init(&p, 6);
    pcrec_partition_refine_by(&p, (int[]){ 1, 3 }, 2);
    int before[LN];
    memcpy(before, p.blk, 6 * sizeof(int));
    int whole[] = { 1, 3 };
    pcrec_partition_refine_by(&p, whole, 2);
    nb_ok &= p.nb <= p.n;
    expect(p.nb == 2 && same(p.blk, before, 6) && p.nmark[0] == 0 && p.nmark[1] == 0,
           "(a) refine_by a block's whole membership changes nothing");
    pcrec_partition_refine_by(&p, (int[]){ 0, 1, 2, 3, 4, 5 }, 6);
    nb_ok &= p.nb <= p.n;
    expect(p.nb == 2 && same(p.blk, before, 6), "(a) marking every element splits nothing");

    /* (c) mark is idempotent until the next split. */
    PcrecPartition q;
    int qst[7 * LN], outq[LN];
    lit_init(&p, 4);
    pcrec_partition_init(&q, 4, qst);
    pcrec_partition_mark(&p, 2);
    pcrec_partition_mark(&p, 2);
    pcrec_partition_split(&p);
    pcrec_partition_mark(&q, 2);
    pcrec_partition_split(&q);
    nb_ok &= p.nb <= p.n;
    int np = pcrec_partition_canon(&p, out), nq = pcrec_partition_canon(&q, outq);
    expect(np == nq && np == 2 && same(out, outq, 4) && p.blk[1] == q.blk[1],
           "(c) mark(e); mark(e); split() equals mark(e); split()");
    lit_init(&p, 5);
    pcrec_partition_init(&q, 5, qst);
    pcrec_partition_refine_by(&p, (int[]){ 3, 1, 3, 3, 1 }, 5);
    pcrec_partition_refine_by(&q, (int[]){ 3, 1 }, 2);
    nb_ok &= p.nb <= p.n;
    np = pcrec_partition_canon(&p, out);
    nq = pcrec_partition_canon(&q, outq);
    expect(np == nq && same(out, outq, 5) && same(p.blk, q.blk, 5),
           "(c) refine_by with duplicated members equals it without");

    expect(nb_ok, "(a) nb <= n after every split of drill (i)");
}

/* ---- (ii) pcrec_refine_coarsest vs the pair table ---------------------- */

#define MAXN 64
#define MAXL 8

/* The definition's answer, canonical by lowest member: `tr[s*nl + a]` is the
 * target or -1. */
static int reference(int n, int nl, const int *tr, const int *init, int *cls)
{
    static unsigned char dist[MAXN][MAXN];
    for (int p = 0; p < n; p++)
        for (int q = 0; q < n; q++) dist[p][q] = init[p] != init[q];
    for (int changed = 1; changed;) {
        changed = 0;
        for (int p = 0; p < n; p++)
            for (int q = p + 1; q < n; q++) {
                if (dist[p][q]) continue;
                for (int a = 0; a < nl; a++) {
                    int tp = tr[p * nl + a], tq = tr[q * nl + a];
                    if ((tp < 0) != (tq < 0) || (tp >= 0 && dist[tp][tq])) {
                        dist[p][q] = dist[q][p] = 1;
                        changed = 1;
                        break;
                    }
                }
            }
    }
    int k = 0;
    for (int p = 0; p < n; p++) {
        cls[p] = -1;
        for (int q = 0; q < p; q++)
            if (!dist[p][q]) { cls[p] = cls[q]; break; }
        if (cls[p] < 0) cls[p] = k++;
    }
    return k;
}

static unsigned long long rng = 0x9e3779b97f4a7c15ULL;
static unsigned rnd(unsigned k)
{
    rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17;
    return (unsigned)(rng % k);
}

/* Runs the primitive on `tr` with labels renamed by `lmap` into 0..nlabel-1
 * (unused labels where lmap skips) and transitions in shuffled order when
 * `shuffle`; returns nonzero when it equals the reference. */
static int run_one(Arena *a, int n, int nl, const int *tr, const int *init,
                   int ninit, const int *lmap, int nlabel, int shuffle)
{
    static int tail[MAXN * MAXL], lab[MAXN * MAXL], head[MAXN * MAXL];
    static int got[MAXN], want[MAXN];
    int m = 0;
    for (int s = 0; s < n; s++)
        for (int c = 0; c < nl; c++)
            if (tr[s * nl + c] >= 0) {
                tail[m] = s; lab[m] = lmap[c]; head[m] = tr[s * nl + c]; m++;
            }
    for (int i = m - 1; shuffle && i > 0; i--) {
        int j = (int)rnd((unsigned)i + 1), t;
        t = tail[i]; tail[i] = tail[j]; tail[j] = t;
        t = lab[i]; lab[i] = lab[j]; lab[j] = t;
        t = head[i]; head[i] = head[j]; head[j] = t;
    }
    PcrecRefineIn in = { .n = n, .init = init, .ninit = ninit,
                         .m = m, .tail = tail, .label = lab, .head = head,
                         .nlabel = nlabel };
    Scope sc = pcrec_scope_open(a);
    int k = pcrec_refine_coarsest(&sc, &in, got);
    pcrec_scope_close(&sc);
    int kw = reference(n, nl, tr, init, want);
    return k == kw && same(got, want, n);
}

static void drill_exhaustive(Arena *a)
{
    static const int ident[MAXL] = { 0, 1, 2, 3, 4, 5, 6, 7 };
    int tr[8], init[4];
    long runs = 0, bad_n = 0;
    for (int n = 1; n <= 4; n++) {
        int cells = 2 * n;
        long total = 1;
        for (int i = 0; i < cells; i++) total *= n + 1;
        for (long code = 0; code < total; code++) {
            long c = code;
            for (int i = 0; i < cells; i++) { tr[i] = (int)(c % (n + 1)) - 1; c /= n + 1; }
            for (int part = 0; part < 2; part++) {
                for (int s = 0; s < n; s++) init[s] = part ? (s == 0) : 0;
                runs++;
                if (!run_one(a, n, 2, tr, init, part ? 2 : 1, ident, 2, 0)) bad_n++;
            }
        }
    }
    char msg[160];
    snprintf(msg, sizeof msg, "(ii) exhaustive n<=4, 2 labels, 2 initial partitions: %ld runs, %ld mismatches", runs, bad_n);
    expect(runs == 2 * (4 + 81 + 4096 + 390625) && bad_n == 0, msg);
}

static void drill_random(Arena *a)
{
    static int tr[MAXN * MAXL], init[MAXN];
    int lmap[MAXL];
    long runs = 0, bad_n = 0, merging = 0;
    for (int it = 0; it < 20000; it++) {
        int n = 1 + (int)rnd(MAXN);
        int nl = 1 + (int)rnd(MAXL - 2);     /* plus two view labels below */
        int ntgt = 1 + (int)rnd((unsigned)n);   /* small target sets merge more */
        int ninit = 1 + (int)rnd(4);
        for (int s = 0; s < n; s++) {
            init[s] = (int)rnd((unsigned)ninit);
            for (int c = 0; c < nl; c++)
                tr[s * (nl + 2) + c] = rnd(3) ? (int)rnd((unsigned)ntgt) : -1;
            /* the EOL/END view shape: total, mostly self, sometimes another */
            int v = rnd(4) ? s : (int)rnd((unsigned)n);
            tr[s * (nl + 2) + nl] = v;
            tr[s * (nl + 2) + nl + 1] = rnd(4) ? v : (int)rnd((unsigned)n);
        }
        int L = nl + 2;
        /* unused labels in the middle and at the end (clause (b)) */
        int nlabel = 0;
        for (int c = 0; c < L; c++) { nlabel += (int)rnd(3); lmap[c] = nlabel++; }
        nlabel += (int)rnd(3 * (unsigned)L);
        runs++;
        int cls[MAXN];
        if (reference(n, L, tr, init, cls) < n) merging++;
        if (!run_one(a, n, L, tr, init, ninit, lmap, nlabel, 1)) bad_n++;
    }
    char msg[200];
    snprintf(msg, sizeof msg, "(ii) random n<=64 (views, unused labels, shuffled): %ld runs, %ld merging, %ld mismatches", runs, merging, bad_n);
    /* population floor (K35): a generator that stopped producing merging
     * machines would make the comparison vacuous */
    expect(bad_n == 0 && merging >= runs / 4, msg);
}

/* ---- (iii) memory safety on a non-function input ----------------------- */

static void drill_duplicates(Arena *a)
{
    int init[5] = { 0, 0, 1, 0, 0 };
    int tail[] = { 0, 0, 0, 1, 1, 2, 3, 3, 4, 0 };
    int lab[]  = { 0, 0, 0, 0, 1, 1, 0, 0, 1, 1 };
    int head[] = { 1, 2, 3, 2, 4, 4, 0, 1, 2, 3 };
    int got[5];
    PcrecRefineIn in = { .n = 5, .init = init, .ninit = 2, .m = 10, .tail = tail,
                         .label = lab, .head = head, .nlabel = 2 };
    Scope sc = pcrec_scope_open(a);
    int k = pcrec_refine_coarsest(&sc, &in, got);
    pcrec_scope_close(&sc);
    int inrange = 1;
    for (int i = 0; i < 5; i++) inrange &= got[i] >= 0 && got[i] < k;
    expect(k >= 2 && k <= 5 && inrange, "(iii) duplicate (tail, label) pairs run to completion, nb <= n");
}

/* ---- (iv) the chain that made Moore quadratic -------------------------- */

static void drill_chain(Arena *a)
{
    enum { N = 20000 };
    static int init[N], tail[2 * N], lab[2 * N], head[2 * N], got[N];
    int m = 0;
    for (int s = 0; s < N; s++) {
        init[s] = s == N - 1;
        if (s + 1 < N) { tail[m] = s; lab[m] = 0; head[m] = s + 1; m++; }
        tail[m] = s; lab[m] = 1; head[m] = s; m++;   /* the EOL view: self */
    }
    PcrecRefineIn in = { .n = N, .init = init, .ninit = 2, .m = m, .tail = tail,
                         .label = lab, .head = head, .nlabel = 2 };
    clock_t t0 = clock();
    Scope sc = pcrec_scope_open(a);
    int k = pcrec_refine_coarsest(&sc, &in, got);
    pcrec_scope_close(&sc);
    double cpu = (double)(clock() - t0) / CLOCKS_PER_SEC;
    char msg[120];
    snprintf(msg, sizeof msg, "(iv) 20000-state chain: %d blocks in %.4f s CPU (bound 0.1 s)", k, cpu);
    expect(k == N && got[N - 1] == N - 1 && cpu < 0.1, msg);
}

int main(void)
{
    Arena a = { 0 };   /* detached: a failure aborts */
    drill_literals();
    drill_exhaustive(&a);
    drill_random(&a);
    drill_duplicates(&a);
    drill_chain(&a);
    pcrec_arena_free(&a);
    printf("partition_check: %d passed, %d failed\n", pass_n, fail_n);
    return fail_n ? 1 : 0;
}
