/* cj_comp.h -- R-6's three compositions of arm 4 (class_jump.md §2.6), width-generic, over a per-ISA
 * block test the includer defines:
 *   CJ_W            the block width (16 NEON, 32 AVX2)
 *   cj_t            the block test's table state; CJ_TINIT() returns one
 *   CJ_FAIL(p, T)   a uint64_t mask, nonzero iff a byte of [p, p+CJ_W) is NOT in the class
 *   CJ_HI(m), CJ_LO(m)   the highest / lowest failing lane of a nonzero mask
 *   CJ_ABOVE(m, k)  m with lanes below k cleared (0 <= k < CJ_W)
 * and CS_K, CS_IN, cs_B (classscan.h / cs_scalar.h). CJ_BLK() (default: nothing) is called once per
 * block test, the counting driver's hook (cjcount.c).
 *
 * After B's probe at e = p+K-1 HITS, every composition first runs B's scalar head (at most CJ_HEAD
 * bytes back from e, never below lo; a miss there resumes as B). Then:
 *   cs_C4a BACK-FIRST (today's arm 4): the rightmost miss x in [lo, q) by blocks DOWN (the LAST
 *          failing lane); none: p matches. Else r = x+1, and V's forward confirm of [e+1, r+K).
 *   cs_C4b FORWARD-FIRST (the owner's first): the run's END z = the FIRST miss in [e+1, e+1+K)
 *          (capped at K bytes past the probe; the FIRST failing lane). Found: block-test the K
 *          window ending at z, [z-K, z), below the known [q, z): a miss there fails EVERY start in
 *          [p, z] (each covers the miss or s[z]), so p = z+1; a pass needs the leftmost start: the
 *          rightmost miss y in [lo, z-K), the match y+1 (p if none). Not found (the cap: the run
 *          reaches past e+K): as 4a's back step, and [r, e+1+K) is then known, so r matches with no
 *          forward confirm.
 *   cs_C4av, cs_C4cv (class_jump.md rev 2, [r216 F10]): 4a and 4c with the forward confirm's F-v resume
 *          (V's block test read as a BOOL: a failure resumes at r + 1 with the known floor g = e + 1,
 *          never past the failing lane); the F-lane rows (cs_C4a, cs_C4c) resume past m + 1.
 *   cs_C4c JUMP-BACK-FULL-WIDTH (the owner's second): [lo, q) by blocks UP, keeping the LAST miss x
 *          (the gap bookkeeping: a later block's miss replaces an earlier one). Ascending loads only;
 *          it always reads all of [lo, q). None: p matches. Else as 4a: r = x+1, V's forward confirm.
 *
 * Proofs (class_jump.md §2.6): (G) [p, lo) members; the head leaves [q, e] members. Block reads:
 * DOWN blocks start at max(hi-W, p) and end at or below e+1 = p+K (K >= W); UP blocks lie in [lo, q)
 * or are the tail [max(q-W, p), +W) inside [p, e+1); 4b's forward blocks lie in [e+1, fend) or are
 * the tail [fend-W, fend) with lanes below e+1 cleared (fend >= e+1 >= p+W). Every read is in
 * [p, n). 4b's resume: t in [p, z-K] covers the miss x (t <= z-K <= x, t+K-1 >= e > x); t in
 * (z-K, z] covers z.
 */
#ifndef CJ_COMP_H
#define CJ_COMP_H
#ifndef CJ_BLK
#define CJ_BLK() ((void)0)
#endif
#ifndef CJ_HEAD
#define CJ_HEAD 2
#endif
#define CJ_NONE ((size_t)-1)

/* the rightmost miss in [lo, e) by blocks down ([p, lo) members), or CJ_NONE; with lo above the
 * known-member floor the caller reads a result below lo as "none in [lo, e)" */
CS_INL size_t cjc_back(const unsigned char *s, size_t p, size_t lo, size_t e, const cj_t *T)
{
    size_t hi = e;
    while (hi > lo) {
        const size_t bs = hi >= p + CJ_W ? hi - CJ_W : p;
        CJ_BLK();
        const uint64_t m = CJ_FAIL(s + bs, T);
        if (m) return bs + CJ_HI(m);
        hi = bs;
    }
    return CJ_NONE;
}
/* V's forward confirm of [f, end) ([r, f) members, end - W >= r): the highest failing lane of the
 * first failing block, or CJ_NONE (cj.h's cj_fwd at width W) */
CS_INL size_t cjc_fwd(const unsigned char *s, size_t f, size_t end, const cj_t *T)
{
    while (f + CJ_W <= end) {
        CJ_BLK();
        const uint64_t m = CJ_FAIL(s + f, T);
        if (m) return f + CJ_HI(m);
        f += CJ_W;
    }
    if (f < end) {
        const size_t bs = end - CJ_W;
        CJ_BLK();
        const uint64_t m = CJ_FAIL(s + bs, T);
        if (m) return bs + CJ_HI(m);
    }
    return CJ_NONE;
}
/* the FIRST miss in [f, end) (end >= W; lanes of the tail block below f cleared), or CJ_NONE */
CS_INL size_t cjc_first(const unsigned char *s, size_t f, size_t end, const cj_t *T)
{
    while (f + CJ_W <= end) {
        CJ_BLK();
        const uint64_t m = CJ_FAIL(s + f, T);
        if (m) return f + CJ_LO(m);
        f += CJ_W;
    }
    if (f < end) {
        const size_t bs = end - CJ_W;
        CJ_BLK();
        const uint64_t m = CJ_ABOVE(CJ_FAIL(s + bs, T), f - bs);
        if (m) return bs + CJ_LO(m);
    }
    return CJ_NONE;
}
/* the LAST miss in [lo, q) by blocks UP, every block read (q <= p + K - 1, [p, lo) and [q, p+K)
 * members), or CJ_NONE */
CS_INL size_t cjc_lastup(const unsigned char *s, size_t p, size_t lo, size_t q, const cj_t *T)
{
    size_t x = CJ_NONE, bs = lo;
    for (; bs + CJ_W <= q; bs += CJ_W) {
        CJ_BLK();
        const uint64_t m = CJ_FAIL(s + bs, T);
        if (m) x = bs + CJ_HI(m);
    }
    if (bs < q) {
        const size_t ts = q >= p + CJ_W ? q - CJ_W : p;   /* lanes >= q are members */
        CJ_BLK();
        const uint64_t m = CJ_FAIL(s + ts, T);
        if (m) { const size_t y = ts + CJ_HI(m); if (x == CJ_NONE || y > x) x = y; }
    }
    return x;
}

/* B's probe and scalar head, shared: on return 1 the caller continues its loop (p, g moved);
 * on 0, [q, e] are members and q > lo */
#define CJ_PROBE_HEAD()                                                                     \
        const size_t e = p + K - 1;                                                         \
        if (!CS_IN(s[e])) { p = e + 1; g = p; continue; }                                   \
        const size_t lo = g > p ? g : p;                                                    \
        size_t q = e;                                                                       \
        {   const size_t hl = e - lo > (size_t)(CJ_HEAD) ? e - (size_t)(CJ_HEAD) : lo;      \
            while (q > hl && CS_IN(s[q - 1])) q--;                                          \
            if (q > hl) { g = e + 1; p = q; continue; }                                     \
            if (q == lo) return p; }

#define CJ_PROLOGUE()                                                                       \
    const size_t K = (size_t)(CS_K);                                                        \
    if (K < CJ_W) return cs_B(s, n, pos);                                                   \
    if (n < K) return n;                                                                    \
    const size_t last = n - K;                                                              \
    const cj_t T = CJ_TINIT();                                                              \
    size_t p = pos, g = pos;

CS_INL size_t cs_C4a(const unsigned char *s, size_t n, size_t pos)
{
    CJ_PROLOGUE()
    while (p <= last) {
        CJ_PROBE_HEAD()
        const size_t x = cjc_back(s, p, lo, q, &T);
        if (x == CJ_NONE) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        const size_t m = cjc_fwd(s, e + 1, r + K, &T);
        if (m == CJ_NONE) return r;
        p = m + 1;
        g = p;
    }
    return n;
}

CS_INL size_t cs_C4b(const unsigned char *s, size_t n, size_t pos)
{
    CJ_PROLOGUE()
    while (p <= last) {
        CJ_PROBE_HEAD()
        const size_t fend = e + 1 + K < n ? e + 1 + K : n;   /* the cap: K bytes past the probe */
        const size_t z = e + 1 < fend ? cjc_first(s, e + 1, fend, &T) : CJ_NONE;
        if (z != CJ_NONE) {
            const size_t wlo = z - K > lo ? z - K : lo;      /* z - K >= p: z >= e + 1 = p + K */
            size_t x = wlo < q ? cjc_back(s, p, wlo, q, &T) : CJ_NONE;
            if (x != CJ_NONE && x >= wlo) { p = z + 1; g = p; continue; }
            /* [wlo, z) members: the leftmost start is past the rightmost miss in [lo, wlo) */
            if (x == CJ_NONE) x = cjc_back(s, p, lo, wlo, &T);
            return x == CJ_NONE ? p : x + 1;                 /* x + 1 + K <= z <= n */
        }
        const size_t x = cjc_back(s, p, lo, q, &T);
        if (x == CJ_NONE) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        return r;                                            /* [r, fend) members, r + K <= fend */
    }
    return n;
}

/* F-v (rev 2, [r216 F10]): the forward confirm as a bool; [r + 1, e] members, so g = e + 1 */
CS_INL size_t cs_C4av(const unsigned char *s, size_t n, size_t pos)
{
    CJ_PROLOGUE()
    while (p <= last) {
        CJ_PROBE_HEAD()
        const size_t x = cjc_back(s, p, lo, q, &T);
        if (x == CJ_NONE) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        if (cjc_fwd(s, e + 1, r + K, &T) == CJ_NONE) return r;
        p = r + 1;
        g = e + 1;
    }
    return n;
}

CS_INL size_t cs_C4c(const unsigned char *s, size_t n, size_t pos)
{
    CJ_PROLOGUE()
    while (p <= last) {
        CJ_PROBE_HEAD()
        const size_t x = cjc_lastup(s, p, lo, q, &T);
        if (x == CJ_NONE) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        const size_t m = cjc_fwd(s, e + 1, r + K, &T);
        if (m == CJ_NONE) return r;
        p = m + 1;
        g = p;
    }
    return n;
}
/* F-v (rev 2, [r216 F10]): as cs_C4av over 4c's up-walk */
CS_INL size_t cs_C4cv(const unsigned char *s, size_t n, size_t pos)
{
    CJ_PROLOGUE()
    while (p <= last) {
        CJ_PROBE_HEAD()
        const size_t x = cjc_lastup(s, p, lo, q, &T);
        if (x == CJ_NONE) return p;
        const size_t r = x + 1;
        if (r > last) return n;
        if (cjc_fwd(s, e + 1, r + K, &T) == CJ_NONE) return r;
        p = r + 1;
        g = e + 1;
    }
    return n;
}
#endif
