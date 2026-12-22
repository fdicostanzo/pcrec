/* tests/core/product_sim.h -- [CHECKERS] the built machines run over a
 * subject as the emitted scans run them: the position views, the scan edges,
 * the priming table, the forward and the reverse walk. Shared by the two
 * checks that build checker machines in process and compare them with an
 * oracle: tests/core/product_check.c (lookarounds) and
 * tests/bool_ops/span_check.c (`A & B`). */
#ifndef PCREC_TEST_PRODUCT_SIM_H
#define PCREC_TEST_PRODUCT_SIM_H
#include "core/internal.h"

/* The POSITION view of state `s` at subject position `pos` (the emitter's
 * three-way rule, both directions): the END view at `pos == n` (`endvar`,
 * relative to the EOL view), the EOL view before a final newline, else the
 * state itself. */
static inline int view_at(const Dfa *d, int s, int pos, const uint8_t *subj, int n)
{
    int v = d->st[s].eolvar >= 0 ? d->st[s].eolvar : s;
    if (pos == n) return d->st[s].endvar >= 0 ? d->st[s].endvar : v;
    if (pos == n - 1 && subj[pos] == '\n') return v;
    return s;
}

/* The context atom of the byte at `i`, or atom 0 (the empty vector) where
 * there is none. */
static inline int atom_at(const Dfa *d, const uint8_t *s, int n, int i)
{
    return i >= 0 && i < n ? d->catom[d->clsmap[s[i]]] : 0;
}

/* Reads the accept of view `v` under atom `u` at `pos` into `*last`
 * (`pos - adist`), counting a read whose `adist` is nonzero in `*hits`
 * (r161 CHECKS-2: the behavioural control of `dist_accepts`). */
static inline void read_accept(const Dfa *d, int v, int u, int pos, int *last,
                        long *hits)
{
    if (!pcrec_dfa_view_accept(d, v, u)) return;
    const int ad = pcrec_dfa_view_adist(d, v, u);
    *last = pos - ad;
    if (ad != 0) (*hits)++;
}

/* The forward scan from `start` over s[0..n): the last recorded end, each
 * position's accept read in its view, under the atom of the byte AFTER it,
 * and the step taken FROM that view (r154 EOL-VIEW-UNCHECKED: the emitter
 * steps a final newline through the EOL view's row). A SCAN EDGE (r161
 * CHECKS-1; src/opt/scanedge.c's header) is taken as the emitter takes it:
 * from a head whose set holds the byte, the bytes of the set are consumed
 * up to its bound, each position passed reading the head's accept (the
 * chain's constant bit, preconditions (2)/(3)); at the bound the state is
 * `scan_next`, an early stop leaves it at the head (its exit door is every
 * member's). Machines without the pass have no edge and step as before. */
static inline int fwd_end_from(const Dfa *d, int start, const uint8_t *s, int n,
                        int from, long *hits)
{
    int last = -1, S = start;
    for (int pos = from; S >= 0; pos++) {
        int v = view_at(d, S, pos, s, n), u = atom_at(d, s, n, pos);
        read_accept(d, v, u, pos, &last, hits);
        if (pos == n) break;
        const DState *h = &d->st[v];
        if (pcrec_scan_has(h, d->clsmap[s[pos]])) {
            int k = 0;
            while (pos < n && pcrec_scan_has(h, d->clsmap[s[pos]]) &&
                   (h->scan_span < 0 || k < h->scan_span)) {
                pos++;
                k++;
                if (h->scan_span > 0 && k == h->scan_span) break;
                read_accept(d, view_at(d, S, pos, s, n), atom_at(d, s, n, pos),
                            pos, &last, hits);
            }
            if (h->scan_span > 0 && k == h->scan_span) S = h->scan_next;
            pos--;   /* the loop's step reads `pos` itself next */
            continue;
        }
        S = h->tr[d->clsmap[s[pos]]];
    }
    return last;
}

/* ... from offset 0, `start` the machine's `s0`. */
static inline int fwd_end(const Dfa *d, int start, const uint8_t *s, int n, long *hits)
{
    return fwd_end_from(d, start, s, n, 0, hits);
}

/* [CHECKERS] U2c-3 THE RUN-TIME PRIMING, as checkers.md §3.6 states the
 * emitted scan does it: the NFA's priming table stepped from row 0 over the
 * `before` bytes the direction reads (forward s[max(0, from - before) ..
 * from) left to right; reverse s[e .. min(n, e + before)) right to left;
 * `before` -1 = the whole side), giving the row the start-index column is
 * read at. Row 0 when the NFA has no priming table. */
static inline int prime_row(const PcrecPrime *pt, const uint8_t *s, int n, int at,
                     bool reverse)
{
    if (!pt) return 0;
    int r = 0;
    if (!reverse) {
        int lo = pt->before < 0 || pt->before > at ? 0 : at - pt->before;
        for (int i = lo; i < at; i++) r = pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[s[i]]];
    } else {
        int hi = pt->before < 0 || pt->before > n - at ? n : at + pt->before;
        for (int i = hi - 1; i >= at; i--) r = pt->tr[(size_t)r * (size_t)pt->ncls + pt->clsmap[s[i]]];
    }
    return r;
}

/* The forward start state at `from` (`s0` at the subject's start, else the
 * start-index column at row `row` and the previous byte's atom; a `\G`
 * host's start is its `\G` family `s1g[]`, which has no column (r161
 * SIMULATE-3: such a host with a consumed checker is not driven at all). */
static inline int fwd_seed(Ctx *cx, const Dfa *d, const uint8_t *s, int from,
                    int row, bool gst)
{
    if (from == 0) return d->s0;
    const int u = d->catom[d->clsmap[s[from - 1]]];
    return gst ? d->s1g[u] : pcrec_dfa_seed_of(cx, d, row, u);
}

/* The reverse scan from `e` down to 0: the least `pos + adist`. It starts in
 * the start state at `e` (the END state when e == n: the reverse INIT
 * boundary, where `\z`/`$` pass and no lookbehind obligation resolves), and
 * at EVERY position, as the emitter's reverse loop does (r154
 * EOL-VIEW-UNCHECKED), reads and steps from the state's POSITION view,
 * each accept under the atom of the byte BEFORE it; at subject position 0,
 * the termination, it reads the EDGE ACCEPT (checkers.md §3.4, r153
 * REV-EDGE). */
/* The reverse scan from `e` for a search from `from`: the least
 * `pos + adist`. ADMIT from `e` down to `from` (recording there too), then
 * [CHECKERS] U2d the switch `SW` once (`pcrec_dfa_twin`, -1 = STOP) and
 * the RESOLVE phase, recording at every position, until the twin DIES or
 * the walk reaches subject position 0 (the EDGE ACCEPT is read only there).
 * Since lane u2e2b5 the emitted walk has NO resolve floor (the twin's own
 * bounded checker dies at most one byte below `search_from - before`, r173b
 * NETS-1), so this simulator walks the same way: down to 0 unless the twin
 * dies (r174 GENERAL-2: it used to model the deleted floor
 * `max(0, from - before)` and so ASSUMED NETS-1's argument instead of
 * controlling it). `from` 0 has no RESOLVE phase. */
/* One reverse READ at `pos` from the (viewed) state `V`: its accept under
 * the atom of the byte before `pos`, or at subject position 0 the EDGE
 * accept; the least `pos + adist` kept in `*best`. */
static inline void rev_read(const Dfa *d, int V, int pos, const uint8_t *s, int n,
                     int *best, long *hits)
{
    int u = atom_at(d, s, n, pos - 1);
    int c = -1;
    if (pos == 0) {
        int ed = pcrec_dfa_view_edge(d, V, u);
        if (ed >= 0) c = ed;
    } else if (pcrec_dfa_view_accept(d, V, u)) {
        c = pcrec_dfa_view_adist(d, V, u);
    }
    if (c > 0) (*hits)++;
    if (c >= 0 && (*best < 0 || pos + c < *best)) *best = pos + c;
}

static inline int rev_start_from(Ctx *cx, const Dfa *d, const uint8_t *s, int n, int e,
                          int row, int from, long *hits)
{
    /* [CHECKERS] U2c-3 the reverse start is PRIMED over [e, e + before)
     * (checkers.md §3.6, §3.9's priming row) through the column, at row
     * `row` (the caller's prime_row; row 0 for the r161 primed control) */
    int S = e == n ? d->s0 : pcrec_dfa_seed_of(cx, d, row, atom_at(d, s, n, e));
    if (S < 0) return -1;
    const int lo = 0;   /* no resolve floor: the twin's death or position 0 stops the walk */
    int best = -1;
    for (int pos = e; S >= 0; pos--) {
        S = view_at(d, S, pos, s, n);
        rev_read(d, S, pos, s, n, &best, hits);
        if (pos == lo) break;
        if (pos == from && (S = pcrec_dfa_twin(d, S)) < 0) break;
        /* [CHECKERS] U2e-2 R8 (checkers.md (b), r168 B1) THE SCAN-EDGE ARM,
         * the mirror of fwd_end_from's: from a head whose set holds the class
         * of s[pos-1], consume the set's bytes DOWNWARD while above the PHASE
         * FLOOR (`from` in ADMIT, `lo` after the switch) and under the span,
         * reading the HEAD's accept at every position passed; at the span
         * the state is `scan_next`; an EARLY stop leaves the HEAD, so the
         * switch at `from` reads the head's twin (the U1 fault's mechanism) */
        const DState *h = &d->st[S];
        const int floor = pos > from ? from : lo;
        if (pos > floor && pcrec_scan_has(h, d->clsmap[s[pos - 1]])) {
            int k = 0;
            while (pos > floor && pcrec_scan_has(h, d->clsmap[s[pos - 1]]) &&
                   (h->scan_span < 0 || k < h->scan_span)) {
                pos--;
                k++;
                if (h->scan_span > 0 && k == h->scan_span) break;
                rev_read(d, view_at(d, S, pos, s, n), pos, s, n, &best, hits);
            }
            if (h->scan_span > 0 && k == h->scan_span) S = h->scan_next;
            pos++;   /* the loop's step reads `pos` itself next */
            continue;
        }
        S = d->st[S].tr[d->clsmap[s[pos - 1]]];
    }
    return best;
}

#endif
