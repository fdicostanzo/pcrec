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

/* [CHECKERS] r154 ACCEPT-TWO-HOMES one state's view under one atom, for
 * the sort below. */
typedef struct {
    const DView *v;
    int          i;
    int          reading;   /* `readkey_cmp`'s key; `v` is unread there */
} AccKey;

/* Orders keys by reading, then by state. */
static int readkey_cmp(const void *a, const void *b)
{
    const AccKey *x = a, *y = b;
    if (x->reading != y->reading) return x->reading < y->reading ? -1 : 1;
    return (x->i > y->i) - (x->i < y->i);
}

/* Orders keys by the one accept order (pcrec_dview_accept_cmp), then by
 * state, so a group of equal outputs is one run. */
static int acckey_cmp(const void *a, const void *b)
{
    const AccKey *x = a, *y = b;
    int c = pcrec_dview_accept_cmp(x->v, y->v);
    return c ? c : (x->i > y->i) - (x->i < y->i);
}

/* [ENG-TDFA] refines `p` by a finish's final readings (`DState.read`), one
 * place a walk can end at a time: a state's readings are its accept output. */
static void refine_by_reading(PcrecPartition *p, const Dfa *d, AccKey *key, int *members)
{
    for (int c = 0; d->org && c < d->ncls + 2; c++) {
        int k = 0;
        for (int i = 0; i < d->n; i++)
            if (d->st[i].read[c] >= 0)
                key[k++] = (AccKey){ .i = i, .reading = d->st[i].read[c] };
        qsort(key, (size_t)k, sizeof *key, readkey_cmp);
        for (int lo = 0; lo < k;) {
            int hi = lo, m = 0;
            while (hi < k && key[hi].reading == key[lo].reading)
                members[m++] = key[hi++].i;
            pcrec_partition_refine_by(p, members, m);
            lo = hi;
        }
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
 * [CHECKERS] THE VALUE IS THE WHOLE ACCEPT OUTPUT, keyed by the one
 * order the intern table keys on (pcrec_dview_accept_cmp, r154
 * ACCEPT-TWO-HOMES): `accept`, then a checker product's `adist` (the bytes
 * since the match end; M2-2's witness `a+?(?=a?b)`), then the reverse
 * product's EDGE ACCEPT (checkers.md §3.2 item 5, §3.4). No member is
 * keyed by hand here.
 *
 * Per atom, the states with any accept output are sorted by it and each run
 * of equal outputs refines the partition; the rest (no output) are what is
 * left. Two states end in one block iff their outputs are equal on every
 * atom, the key-equality partition. Only accepting states are sorted. */
static int accept_partition(Scope *sc, const Dfa *d, int *init)
{
    int n = d->n;
    int *st = pcrec_scope_malloc(sc, pcrec_partition_words(n) * sizeof(int));
    /* ONE scope allocation for both scratch arrays (the keys, then
     * `members`): the allocation shape of a minimize call stays main's, so
     * the allocation-failure injector's compound-walk pin
     * (tests/core/alloc_check.c W6) does not move [r153 gfu2bfix R-1: a
     * second scope allocation here was the whole of W6's 1080 -> 1088
     * move, measured by folding it back] */
    AccKey *key = pcrec_scope_malloc(sc, (size_t)n * (sizeof(AccKey) + sizeof(int)));
    int *members = (int *)(key + n);
    PcrecPartition p;
    pcrec_partition_init(&p, n, st);
    for (int u = 0; u < d->natoms; u++) {
        int k = 0;
        for (int i = 0; i < n; i++) {
            const DView *v = &d->st[i].up[u];
            if (pcrec_dview_accepts(v))
                key[k++] = (AccKey){ v, i, 0 };
        }
        qsort(key, (size_t)k, sizeof *key, acckey_cmp);
        for (int lo = 0; lo < k;) {
            int hi = lo, m = 0;
            while (hi < k && pcrec_dview_accept_cmp(key[hi].v, key[lo].v) == 0)
                members[m++] = key[hi++].i;
            pcrec_partition_refine_by(&p, members, m);
            lo = hi;
        }
    }
    refine_by_reading(&p, d, key, members);
    /* [CHECKERS] U2d the PHASE is a partition input (checkers.md §3.2 item
     * 5, §3.9): a RESOLVE state never merges with an ADMIT one. Nothing to
     * refine on a machine without the phase (every state ADMIT). */
    int k = 0;
    for (int i = 0; i < n; i++)
        if (d->st[i].phase == PCREC_PHASE_RESOLVE) members[k++] = i;
    if (k) pcrec_partition_refine_by(&p, members, k);
    return pcrec_partition_canon(&p, init);
}

/* [ENG-TDFA] THE OPERATION LIST IS PART OF A STEP'S LABEL: two states whose
 * steps on one byte write different things are two states. Gives each pair
 * (cell, list) of finish `d` a label of its own, by state and cell, in `lab`;
 * returns how many. */
static int op_labels(Scope *sc, const Dfa *d, int *lab)
{
    const int ncell = pcrec_dfa_ncell(d);
    int nlist = 1, n = 0;
    for (int i = 0; i < d->n; i++)
        for (int c = 0; c < ncell; c++) {
            const int l = pcrec_dfa_step_op(&d->st[i], c);
            if (l >= nlist) nlist = l + 1;
        }
    int *of = pcrec_scope_malloc(sc, (size_t)nlist * sizeof(int));
    int *at = pcrec_scope_calloc(sc, (size_t)nlist, sizeof(int));
    for (int c = 0; c < ncell; c++)
        for (int i = 0; i < d->n; i++) {
            const int l = pcrec_dfa_step_op(&d->st[i], c);
            if (at[l] != c + 1) {
                at[l] = c + 1;
                of[l] = n++;
            }
            lab[(size_t)i * (size_t)ncell + (size_t)c] = of[l];
        }
    return n;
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
     * ncls the EOL view, ncls+1 the END view, both resolved; [CHECKERS] U2d
     * ncls+2 the reverse machine's switch `SW` (checkers.md §3.9: refined
     * like a byte class, PARTIAL, so two ADMIT states merge only if their
     * RESOLVE twins are equivalent, and a STOP never merges with a live
     * twin), present only where some state has one. */
    const int ncell = pcrec_dfa_ncell(d);
    int nlab = ncell, *oplab = NULL;   /* the byte cells' labels: the cell, unless
                                        * a step has operations (`op_labels`) */
    if (pcrec_dfa_has_ops(d)) {
        oplab = pcrec_scope_malloc(&sc, (size_t)n * (size_t)ncell * sizeof(int));
        nlab = op_labels(&sc, d, oplab);
    }
    size_t mcap = 2 * (size_t)n;
    int nsw = 0;
    for (int i = 0; i < n; i++) {
        for (int cl = 0; cl < ncell; cl++) mcap += d->st[i].tr[cl] >= 0;
        nsw += d->st[i].twin > 0;
    }
    mcap += (size_t)nsw;
    int *tail = pcrec_scope_malloc(&sc, mcap * sizeof(int));
    int *label = pcrec_scope_malloc(&sc, mcap * sizeof(int));
    int *head = pcrec_scope_malloc(&sc, mcap * sizeof(int));
    int nt = 0;
    for (int i = 0; i < n; i++) {
        const DState *s = &d->st[i];
        for (int cl = 0; cl < ncell; cl++)
            if (s->tr[cl] >= 0) {
                tail[nt] = i;
                label[nt] = oplab ? oplab[(size_t)i * (size_t)ncell + (size_t)cl] : cl;
                head[nt] = s->tr[cl]; nt++;
            }
        int v = (s->eolvar < 0) ? i : s->eolvar;
        int e = (s->endvar < 0) ? v : s->endvar;
        tail[nt] = i; label[nt] = nlab;     head[nt] = v; nt++;
        tail[nt] = i; label[nt] = nlab + 1; head[nt] = e; nt++;
        if (s->twin > 0) { tail[nt] = i; label[nt] = nlab + 2; head[nt] = s->twin - 1; nt++; }
    }
    PcrecRefineIn in = { .n = n, .init = init, .ninit = ninit,
                         .m = nt, .tail = tail, .label = label, .head = head,
                         .nlabel = nlab + (nsw ? 3 : 2) };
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
            /* [CHECKERS] U2d the phase is kept (its blocks are pure), the
             * switch remapped like a transition */
            ns[c].phase = o->phase;
            ns[c].twin = o->twin > 0 ? seq[part[o->twin - 1]] + 1 : 0;
            ns[c].tr = pcrec_arena_alloc(&cx->arena, (size_t)ncell * sizeof(int));
            for (int cl = 0; cl < ncell; cl++) {
                int t = o->tr[cl];
                ns[c].tr[cl] = (t < 0) ? -1 : seq[part[t]];
            }
            ns[c].op = o->op;   /* the lists' ids do not move */
            ns[c].read = o->read;   /* nor the readings' */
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
        for (int f = 0; d->org && f < 2; f++)   /* [ENG-TDFA] a finish's starts */
            for (int u = 0; u <= d->natoms; u++) {
                int *s = &d->org->start[f][u];
                if (*s >= 0) *s = seq[part[*s]];
            }
        /* [CHECKERS] U2c-3 the start-index column is a ROOT too (checkers.md
         * §3.2 item 5): every cell remaps from its own pre-merge id. */
        for (int i = 0; d->seedcol && i < d->nprime * d->natoms; i++)
            if (d->seedcol[i] >= 0) d->seedcol[i] = seq[part[d->seedcol[i]]];
    }
    pcrec_scope_close(&sc);
}
