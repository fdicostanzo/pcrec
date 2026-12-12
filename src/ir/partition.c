/* The one partition-refinement primitive ([DFA-MIN-FAST] PR-1,
 * docs/design/dfa_engine/min_fast.md §"The primitive"): a refinable partition of the
 * elements 0..n-1, and the coarsest partition stable under a labelled partial
 * function, computed in O(n + m log m) for m transitions.
 *
 * Approach after [VL08] (the two refinable partitions, blocks of states and
 * cords of transitions, each split by the other, only the smaller half of a
 * split processed) in the short program form of [Val12], with three contract
 * clauses the published program leaves implicit (min_fast.md "The contract",
 * review r128 SIMULATE-1..3):
 *   (a) a touched block whose every element is marked does not split, so no
 *       block is ever empty and nb <= n;
 *   (b) a cord is a NONEMPTY label class, so the cord partition has nb <= m;
 *   (c) `mark` is idempotent until the next split, so a member list with
 *       duplicates (or an input that is not a function) is memory-safe.
 * (d) on a split the SMALLER part takes the new index, the MARKED part on a
 * tie; (e) `pcrec_partition_canon` ranks blocks by their LOWEST element, the
 * one numbering rule every caller reads.
 *
 * Storage is the caller's: a partition lives in `pcrec_partition_words(n)`
 * ints the caller hands in, and `pcrec_refine_coarsest` allocates from the
 * caller's open Scope (it opens none). Each scope result goes into a plain
 * local first (scratch_builder_check.py's L4 rule). */

#include "core/internal.h"

size_t pcrec_partition_words(int n)
{
    size_t k = (size_t)(n > 0 ? n : 1);
    return 7 * k;   /* elem, loc, blk, first, past, nmark, touched */
}

void pcrec_partition_init(PcrecPartition *p, int n, int *storage)
{
    size_t k = (size_t)(n > 0 ? n : 1);
    p->n = n;
    p->nb = n > 0 ? 1 : 0;
    p->elem = storage;
    p->loc = storage + k;
    p->blk = storage + 2 * k;
    p->first = storage + 3 * k;
    p->past = storage + 4 * k;
    p->nmark = storage + 5 * k;
    p->touched = storage + 6 * k;
    p->ntouched = 0;
    for (int e = 0; e < n; e++) {
        p->elem[e] = e;
        p->loc[e] = e;
        p->blk[e] = 0;
    }
    p->first[0] = 0;
    p->past[0] = n;
    p->nmark[0] = 0;
}

/* Moves `e` into its block's marked prefix; a no-op when it is already
 * there (clause (c): the prefix test is the one compare). */
void pcrec_partition_mark(PcrecPartition *p, int e)
{
    int s = p->blk[e], i = p->loc[e], j = p->first[s] + p->nmark[s];
    if (i < j) return;
    int o = p->elem[j];
    p->elem[i] = o;
    p->loc[o] = i;
    p->elem[j] = e;
    p->loc[e] = j;
    if (p->nmark[s]++ == 0) p->touched[p->ntouched++] = s;
}

/* Splits every touched block into its marked and unmarked parts and clears
 * the marks. An all-marked block keeps its index (clause (a)); otherwise the
 * smaller part, the marked one on a tie, becomes block `nb` (clause (d)). */
void pcrec_partition_split(PcrecPartition *p)
{
    while (p->ntouched) {
        int s = p->touched[--p->ntouched];
        int j = p->first[s] + p->nmark[s];
        if (j == p->past[s]) {
            p->nmark[s] = 0;
            continue;
        }
        int z = p->nb++;
        if (p->nmark[s] <= p->past[s] - j) {
            p->first[z] = p->first[s];
            p->past[z] = j;
            p->first[s] = j;
        } else {
            p->past[z] = p->past[s];
            p->first[z] = j;
            p->past[s] = j;
        }
        for (int i = p->first[z]; i < p->past[z]; i++) p->blk[p->elem[i]] = z;
        p->nmark[s] = 0;
        p->nmark[z] = 0;
    }
}

/* Splits every block by membership in `members` (duplicates allowed). */
void pcrec_partition_refine_by(PcrecPartition *p, const int *members, int k)
{
    for (int i = 0; i < k; i++) pcrec_partition_mark(p, members[i]);
    pcrec_partition_split(p);
}

/* Writes each element's block ranked by the block's LOWEST element (clause
 * (e)) and returns the block count. No scratch: a block's lowest element is
 * first tagged `-2 - block`, everything else -1, and an ascending sweep ranks
 * a block when it reaches that tag. */
int pcrec_partition_canon(const PcrecPartition *p, int *out)
{
    for (int e = 0; e < p->n; e++) out[e] = -1;
    for (int b = 0; b < p->nb; b++) {
        int lo = p->elem[p->first[b]];
        for (int i = p->first[b] + 1; i < p->past[b]; i++)
            if (p->elem[i] < lo) lo = p->elem[i];
        out[lo] = -2 - b;
    }
    int r = 0;
    for (int e = 0; e < p->n; e++) {
        if (out[e] > -2) continue;   /* ranked already, by a lower member */
        int b = -2 - out[e];
        for (int i = p->first[b]; i < p->past[b]; i++) out[p->elem[i]] = r;
        r++;
    }
    return r;
}

/* Regroups a freshly initialised `p` into one block per NONEMPTY key value,
 * numbered in key order, each block's elements in ascending order (a counting
 * sort). `start` is nkey+1 zeroed ints of scratch. */
static void group_by_key(PcrecPartition *p, const int *key, int nkey, int *start)
{
    for (int e = 0; e < p->n; e++) start[key[e] + 1]++;
    for (int k = 0; k < nkey; k++) start[k + 1] += start[k];
    p->nb = 0;
    for (int k = 0; k < nkey; k++) {
        /* start[k + 1] is still class k+1's position: k is rewritten first */
        if (start[k] == start[k + 1]) { start[k] = -1; continue; }
        p->first[p->nb] = start[k];
        p->past[p->nb] = start[k + 1];
        p->nmark[p->nb] = 0;
        start[k] = p->nb++;   /* from here on: class k's block */
    }
    for (int e = 0; e < p->n; e++) {
        int b = start[key[e]];
        int i = p->first[b] + p->nmark[b]++;   /* nmark as the fill cursor */
        p->elem[i] = e;
        p->loc[e] = i;
        p->blk[e] = b;
    }
    for (int b = 0; b < p->nb; b++) p->nmark[b] = 0;
}

/* The coarsest partition of 0..n-1 that refines `in->init` and is stable
 * under the labelled partial function `in` lists: p ~ q implies, for every
 * label, both undefined or both defined with equivalent targets. Writes the
 * canonical (lowest-element) numbering to `block_of` and returns the count.
 *
 * Reads only `in`; every array it allocates is an entry of `sc`, the
 * caller's innermost open scope, freed at the caller's close. Precondition
 * for the RESULT (not for memory safety, clause (c)): at most one transition
 * per (tail, label). No trimming of unreachable or dead states, unlike
 * [Val12]: every state is a row the caller numbers (min_fast.md reading T2).
 * Processing starts at block 1 with all `init` blocks present: every block
 * but one is a splitter (reading T3). */
int pcrec_refine_coarsest(Scope *sc, const PcrecRefineIn *in, int *block_of)
{
    int n = in->n, m = in->m;
    if (n <= 0) return 0;

    /* B, the blocks of states, one per nonempty `init` id; C, the cords of
     * transitions, one per NONEMPTY label (clause (b)). */
    int *bst = pcrec_scope_malloc(sc, pcrec_partition_words(n) * sizeof(int));
    int *bkey = pcrec_scope_calloc(sc, (size_t)in->ninit + 1, sizeof(int));
    PcrecPartition B;
    pcrec_partition_init(&B, n, bst);
    group_by_key(&B, in->init, in->ninit, bkey);
    int *cst = pcrec_scope_malloc(sc, pcrec_partition_words(m) * sizeof(int));
    int *ckey = pcrec_scope_calloc(sc, (size_t)in->nlabel + 1, sizeof(int));
    PcrecPartition C;
    pcrec_partition_init(&C, m, cst);
    group_by_key(&C, in->label, in->nlabel, ckey);

    /* Incoming transitions by head: `adj[a0[q] .. a0[q+1])`. */
    int *a0 = pcrec_scope_calloc(sc, (size_t)n + 1, sizeof(int));
    int *adj = pcrec_scope_malloc(sc, (size_t)(m ? m : 1) * sizeof(int));
    for (int t = 0; t < m; t++) a0[in->head[t] + 1]++;
    for (int q = 0; q < n; q++) a0[q + 1] += a0[q];
    {
        int *fill = pcrec_scope_malloc(sc, (size_t)n * sizeof(int));
        for (int q = 0; q < n; q++) fill[q] = a0[q];
        for (int t = 0; t < m; t++) adj[fill[in->head[t]]++] = t;
    }

    /* [Val12]'s main loop: each cord splits the blocks by its tails; each
     * block not yet used as a splitter splits the cords by its incoming
     * transitions. A split block's new part has index >= b, so it is used. */
    int b = 1, c = 0;
    while (c < C.nb) {
        for (int i = C.first[c]; i < C.past[c]; i++)
            pcrec_partition_mark(&B, in->tail[C.elem[i]]);
        pcrec_partition_split(&B);
        c++;
        while (b < B.nb) {
            for (int i = B.first[b]; i < B.past[b]; i++) {
                int q = B.elem[i];
                for (int j = a0[q]; j < a0[q + 1]; j++)
                    pcrec_partition_mark(&C, adj[j]);
            }
            pcrec_partition_split(&C);
            b++;
        }
    }
    return pcrec_partition_canon(&B, block_of);
}
