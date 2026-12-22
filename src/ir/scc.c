/* The one strongly-connected-components primitive: the condensation of a
 * directed graph, components in REVERSE topological order (successors first),
 * so one pass over them settles any value a node reads from its successors.
 *
 * Tarjan's algorithm, ITERATIVE on an explicit stack: its callers' graphs
 * have paths as long as the pattern, which nothing bounds. Callers: the
 * subroutine columns' evaluation order (src/opt/callgraph.c, where it was
 * written; subroutines_design.md) and the byte-width walk's longest path
 * (src/facts/kset.c `width_max`). */

#include "core/internal.h"

/* Fills `comp[]` (`n` cells) with the nodes 0..n-1 component by component and
 * `coff[0..ncomp]` (`n + 1` cells) with each component's start, over the CSR
 * edges `eoff[0..n]`/`edst`. Returns the component count. O(nodes + edges);
 * scratch from `cx`'s arena. */
int pcrec_scc(Ctx *cx, int n, const int *eoff, const int *edst, int *comp, int *coff)
{
    const size_t nz = (size_t)n + 1;
    int *index = pcrec_arena_alloc(&cx->arena, nz * sizeof *index);
    int *low   = pcrec_arena_alloc(&cx->arena, nz * sizeof *low);
    unsigned char *on = pcrec_arena_alloc(&cx->arena, nz);
    int *stk   = pcrec_arena_alloc(&cx->arena, nz * sizeof *stk);   /* Tarjan's S */
    int *fv    = pcrec_arena_alloc(&cx->arena, nz * sizeof *fv);    /* DFS frames: node */
    int *fe    = pcrec_arena_alloc(&cx->arena, nz * sizeof *fe);    /*   next edge */
    for (int v = 0; v < n; v++) index[v] = -1;
    int next = 0, sp = 0, ncomp = 0, out = 0;
    coff[0] = 0;
    for (int s0 = 0; s0 < n; s0++) {
        if (index[s0] >= 0) continue;
        int fp = 0;
        fv[fp] = s0; fe[fp] = eoff[s0]; fp++;
        index[s0] = low[s0] = next++;
        stk[sp++] = s0; on[s0] = 1;
        while (fp > 0) {
            const int v = fv[fp - 1];
            if (fe[fp - 1] < eoff[v + 1]) {
                const int w = edst[fe[fp - 1]++];
                if (index[w] < 0) {
                    index[w] = low[w] = next++;
                    stk[sp++] = w; on[w] = 1;
                    fv[fp] = w; fe[fp] = eoff[w]; fp++;
                } else if (on[w] && index[w] < low[v]) {
                    low[v] = index[w];
                }
                continue;
            }
            fp--;
            if (low[v] == index[v]) {
                int w;
                do {
                    w = stk[--sp];
                    on[w] = 0;
                    comp[out++] = w;
                } while (w != v);
                coff[++ncomp] = out;
            }
            if (fp > 0) {
                const int u = fv[fp - 1];
                if (low[v] < low[u]) low[u] = low[v];
            }
        }
    }
    return ncomp;
}
