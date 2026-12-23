/* keymap.c — the map from a 64-bit key to a pointer that a pass keeps what it
 * already knows in (K206's class: work repeated for what was already known).
 *
 * The key is a node's or a list's address, or a hash; the caller decides what
 * one key stands for and settles a collision of a hash itself. The string
 * keyed index is `PcrecNames` (src/parse/rxt_source.c). */
#include "core/internal.h"

/* The cell `key` has in `m`, or the empty one it would take. */
static PcrecKeyCell *cell_of(PcrecKeyMap *m, uint64_t key)
{
    uint64_t h = key * UINT64_C(0x9E3779B97F4A7C15);
    for (h ^= h >> 32;; h++) {
        PcrecKeyCell *c = &m->t[h & (m->cap - 1)];
        m->probes++;
        if (!c->v || c->key == key) return c;
    }
}

void **pcrec_keymap_at(Arena *ar, PcrecKeyMap *m, uint64_t key)
{
    if (2 * (m->n + 1) > m->cap) {
        const PcrecKeyMap old = *m;
        m->cap = old.cap ? 2 * old.cap : 32;
        m->n   = 0;
        m->t   = pcrec_arena_alloc(ar, m->cap * sizeof *m->t);
        for (size_t i = 0; i < old.cap; i++)
            if (old.t[i].v) *pcrec_keymap_at(ar, m, old.t[i].key) = old.t[i].v;
    }
    PcrecKeyCell *c = cell_of(m, key);
    if (!c->v) { c->key = key; m->n++; }
    return &c->v;
}

void *pcrec_keymap_get(PcrecKeyMap *m, uint64_t key)
{
    return m->n ? cell_of(m, key)->v : NULL;
}
