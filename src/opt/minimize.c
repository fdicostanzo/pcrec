/* DFA minimization (plan M2.2): the coarsest partition of the states that
 * is stable under every transition, computed by the shared partition-
 * refinement primitive (src/ir/partition.c, [DFA-MIN-FAST] PR-1:
 * O(n·ncls + m log m) where Moore's rounds were O(n^2) on chains, K25).
 * Two states merge iff they have the same accept values and equivalent
 * transitions — including the EOL-view edge, which is one extra LABEL
 * (eolvar == -1 means "self", so states whose EOL view is themselves refine
 * correctly against states with a distinct view) — and, since [M6.2] wave
 * A, the END-view edge (`endvar`, `\z`'s view) as a SECOND extra label. The
 * two are not symmetric and the asymmetry is the thing to hold on to:
 * `eolvar == -1` means "self", `endvar == -1` means "SAME AS THE EOL VIEW"
 * (src/ir/dfa.c's make_state), so both edges are RESOLVED through that
 * chain before they become transitions, and both are re-canonicalized
 * against the resolved target when the states are rebuilt. Resolve them
 * wrongly and minimization would either merge states that differ only at
 * `pos == n` or refuse to merge states that do not differ at all.
 *
 * The END label is ALWAYS present: with no `\z` in the pattern every
 * `endvar` is -1, so each state's END transition has the same target as its
 * EOL transition, and a duplicate label cannot split anything — the same
 * states merge, at the cost of n more transitions.
 *
 * A dead edge (`tr[c] == -1`) is NO transition: the function is PARTIAL and
 * the primitive keeps it so, so a state with a dead edge never merges with
 * one whose edge leads to a non-accepting sink.
 *
 * Priority (leftmost-first) semantics are fully baked into the transition
 * structure by the time this runs, so behavior-preserving merging cannot
 * change any match result. Runs on every machine (attempt, forward,
 * reverse); shrinks emitted tables / label counts, which is both a code-size
 * and a cache win (compare case f motivated this).
 *
 * Pure computation. Its heap tables are SCOPE entries ([ARENA-SCOPES] F1): a
 * scope on the compile's arena owns them (the primitive allocates from it
 * too), so its close frees them on the one return and the arena's teardown
 * frees them on a refusal's longjmp (an allocation failure here or in the
 * arena allocations below). */

#include <stdlib.h>
#include <string.h>

#include "core/internal.h"

/* [GRAPH-FORM] U2b orders (value, state) pairs by value, then state. */
static int value_cmp(const void *a, const void *b)
{
    const int *x = a, *y = b;
    if (x[0] != y[0]) return x[0] < y[0] ? -1 : 1;
    return (x[1] > y[1]) - (x[1] < y[1]);
}

/* [GRAPH-FORM] U2b refines `p` by `k` (value, state) pairs in `byv`: one
 * refining set per distinct value, so states the pairs give different
 * values end in different blocks. `members` is scratch of n ints. The one
 * loop for every integer accept OUTPUT (`adist`, the EDGE ACCEPT). */
static void refine_by_values(PcrecPartition *p, int *byv, int k, int *members)
{
    qsort(byv, (size_t)k, 2 * sizeof(int), value_cmp);
    for (int lo = 0; lo < k;) {
        int hi = lo, m = 0;
        while (hi < k && byv[2 * hi] == byv[2 * lo]) members[m++] = byv[2 * hi++ + 1];
        pcrec_partition_refine_by(p, members, m);
        lo = hi;
    }
}

/* The initial partition: states keyed by their accept VALUE over every atom,
 * written to `init` in lowest-member order; returns the block count.
 *
 * [M6.2 wave B, all three views since wave C] it SPLITS ON EVERY ACCEPT
 * BIT. A state's accept is one bit per class-axis context — what it answers
 * when the next byte is a word character, a newline, or neither
 * (src/ir/dfa.c) — and they are independent outputs of the same state:
 * merging states that agree on one and differ on another would silently
 * answer a `\b` or a `(?m)$` with the wrong bit at every position of the
 * right kind. The transition axis needs nothing added: whichever closure a
 * class consumes from is already reflected in that class's transition
 * column. [UCP] U2: the key ranges over the machine's ATOMS. D164 B3
 * (endmark.md §R.3): on a tagged machine a value is a distance set and two
 * different sets are two outputs; on every untagged machine it is 0/1.
 *
 * Two states have equal value vectors iff they agree on every bit of every
 * atom, so refining one block by {states with bit b of atom u set} for every
 * (u, b) gives exactly the key-equality partition, with no key list. */
static int accept_partition(Scope *sc, const Dfa *d, int *init)
{
    int n = d->n;
    int *st = pcrec_scope_malloc(sc, pcrec_partition_words(n) * sizeof(int));
    /* ONE scope allocation for both scratch arrays (`members`, n ints, and
     * the value pairs `byv` below, 2n): the allocation shape of a checker-
     * free minimize call stays main's, so the allocation-failure injector's
     * compound-walk pin (tests/core/alloc_check.c W6) does not move [r153
     * gfu2bfix R-1: a second scope allocation here was the whole of W6's
     * 1080 -> 1088 move, measured by folding it back] */
    int *members = pcrec_scope_malloc(sc, (size_t)n * 3 * sizeof(int));
    PcrecPartition p;
    pcrec_partition_init(&p, n, st);
    for (int u = 0; u < d->natoms; u++)
        for (int b = 0; b < 8; b++) {
            int k = 0;
            for (int i = 0; i < n; i++)
                if (d->st[i].up[u].accept >> b & 1) members[k++] = i;
            if (k) pcrec_partition_refine_by(&p, members, k);
        }
    /* [GRAPH-FORM] U2b THE DISTANCE IS AN OUTPUT TOO (graph_form.md §3.2
     * item 5, the minimization input contract): a checker product's accept
     * reports `adist`, the bytes since its end, and two states equal in
     * `accept` but not in `adist` answer different match ends (M2-2's
     * witness `a+?(?=a?b)`). One refining set per distinct nonzero value
     * per atom; none on a checker-free machine, where every `adist` is 0,
     * so its partition is the one above. */
    int *byv = members + n;   /* 2n ints, the allocation above */
    for (int u = 0; u < d->natoms; u++) {
        int k = 0;
        for (int i = 0; i < n; i++) {
            int v = pcrec_dfa_view_adist(d, i, u);
            if (v) { byv[2 * k] = v; byv[2 * k + 1] = i; k++; }
        }
        refine_by_values(&p, byv, k, members);
    }
    /* [GRAPH-FORM] r153 REV-EDGE the reverse product's EDGE ACCEPT is an
     * output too (graph_form.md §3.4): the states whose edge read differs
     * from their own (`accept`, `adist`), keyed by it. The blocks above
     * already separate (`accept`, `adist`), so these sets are exactly what
     * splits two states with different edge reads; none on a machine
     * without the column, whose partition is the one above. */
    for (int u = 0; u < d->natoms; u++) {
        int k = 0;
        for (int i = 0; i < n; i++) {
            int e = pcrec_dfa_view_edge(d, i, u);
            int a = pcrec_dfa_view_accept(d, i, u) ? pcrec_dfa_view_adist(d, i, u) : -1;
            if (e != a) { byv[2 * k] = e; byv[2 * k + 1] = i; k++; }
        }
        refine_by_values(&p, byv, k, members);
    }
    return pcrec_partition_canon(&p, init);
}

/* Merges `d`'s equivalent states in place: identical accept values, and
 * equivalent transitions and `eolvar`/`endvar` views, remapping
 * `d->s0`/`s1u`/`s1g` to the merged numbering. Behavior-preserving by
 * construction — priority/leftmost-first semantics are already baked into
 * the transition structure before this runs — and a no-op below two states.
 * Its local tables are scope-owned: freed at the close, or by the teardown
 * when a refusal longjmps out mid-pass. The results (`ns[c].up`,
 * `ns[c].tr`) are attempt-arena allocations made while the scope is open,
 * which is legal (L3): the scope owns only its entries. */
void pcrec_minimize_dfa(Ctx *cx, Dfa *d)
{
    int n = d->n;
    if (n <= 1) return;

    Scope sc = pcrec_scope_open(&cx->arena);
    int *init = pcrec_scope_malloc(&sc, (size_t)n * sizeof(int));
    int ninit = accept_partition(&sc, d, init);

    /* The transitions, labelled by column: 0..ncls-1 the byte classes,
     * ncls the EOL view, ncls+1 the END view, both resolved. */
    size_t mcap = 2 * (size_t)n;
    for (int i = 0; i < n; i++)
        for (int cl = 0; cl < d->ncls; cl++) mcap += d->st[i].tr[cl] >= 0;
    int *tail = pcrec_scope_malloc(&sc, mcap * sizeof(int));
    int *label = pcrec_scope_malloc(&sc, mcap * sizeof(int));
    int *head = pcrec_scope_malloc(&sc, mcap * sizeof(int));
    int nt = 0;
    for (int i = 0; i < n; i++) {
        const DState *s = &d->st[i];
        for (int cl = 0; cl < d->ncls; cl++)
            if (s->tr[cl] >= 0) { tail[nt] = i; label[nt] = cl; head[nt] = s->tr[cl]; nt++; }
        int v = (s->eolvar < 0) ? i : s->eolvar;
        int e = (s->endvar < 0) ? v : s->endvar;
        tail[nt] = i; label[nt] = d->ncls;     head[nt] = v; nt++;
        tail[nt] = i; label[nt] = d->ncls + 1; head[nt] = e; nt++;
    }
    PcrecRefineIn in = { .n = n, .init = init, .ninit = ninit,
                         .m = nt, .tail = tail, .label = label, .head = head,
                         .nlabel = d->ncls + 2 };
    int *part = pcrec_scope_malloc(&sc, (size_t)n * sizeof(int));
    int nparts = pcrec_refine_coarsest(&sc, &in, part);

    if (nparts < n) {
        /* renumber classes by first occurrence, rebuild states compactly.
         * Under clause (e) (canon ranks blocks by LOWEST element) an
         * ascending scan meets each block first at its lowest member, in rank
         * order, so seq[k] == k: this renumbering is the IDENTITY. It is kept
         * so the rebuild below stays BASE-verbatim (r139 COMPLEXITY-4). */
        int m = nparts;
        int *seq = pcrec_scope_malloc(&sc, (size_t)m * sizeof(int));
        DState *ns = pcrec_scope_calloc(&sc, (size_t)m, sizeof(DState));
        memset(seq, -1, (size_t)m * sizeof(int));
        int next = 0;
        for (int i = 0; i < n; i++)
            if (seq[part[i]] < 0) seq[part[i]] = next++;

        for (int i = 0; i < n; i++) {
            int c = seq[part[i]];
            if (ns[c].tr) continue;   /* class already built from its rep */
            const DState *o = &d->st[i];
            /* The NFA-state lists are dead after minimization (nothing
             * downstream reads them), so every view keeps its accept bit and
             * drops its list rather than being left dangling into a freed
             * partition's storage. */
            ns[c].up = pcrec_arena_alloc(&cx->arena,
                                         (size_t)d->natoms * sizeof(DView));
            for (int u = 0; u < d->natoms; u++) {
                /* every accept OUTPUT member is kept by the copy (`accept`,
                 * `adist`, the EDGE ACCEPT); the thread columns are not */
                ns[c].up[u] = o->up[u];
                ns[c].up[u].nlist  = 0;
                ns[c].up[u].list   = NULL;
                ns[c].up[u].pay    = NULL;
            }
            ns[c].tr = pcrec_arena_alloc(&cx->arena, (size_t)d->ncls * sizeof(int));
            for (int cl = 0; cl < d->ncls; cl++) {
                int t = o->tr[cl];
                ns[c].tr[cl] = (t < 0) ? -1 : seq[part[t]];
            }
            int v = (o->eolvar < 0) ? i : o->eolvar;
            int e = (o->endvar < 0) ? v : o->endvar;
            ns[c].eolvar = (part[v] == part[i]) ? -1 : seq[part[v]];
            /* against the EOL view, matching make_state's convention */
            ns[c].endvar = (part[e] == part[v]) ? -1 : seq[part[e]];
        }

        memcpy(d->st, ns, (size_t)m * sizeof(DState));
        d->n = m;
        if (d->s0 >= 0) d->s0 = seq[part[d->s0]];
        /* [M6.2 wave B] mechanism 4's seeded start states remap with `s0`.
         * Forgetting one would leave it pointing into the PRE-merge numbering
         * — a wrong start state rather than a missing one, and only on
         * patterns that minimize, which is most of them. */
        /* [M6.2 wave D] `\G`'s own start family remaps for the identical
         * reason. It is a SEPARATE array and each slot holds its own
         * pre-merge id, so each is translated exactly once even on a
         * `\G`-free machine, where every `s1g[u]` happens to equal the
         * `s1u[u]` translated just above. */
        for (int u = 0; u < d->natoms; u++)
            if (d->s1u[u] >= 0) d->s1u[u] = seq[part[d->s1u[u]]];
        for (int u = 0; u < d->natoms; u++)
            if (d->s1g[u] >= 0) d->s1g[u] = seq[part[d->s1g[u]]];
    }
    pcrec_scope_close(&sc);
}
