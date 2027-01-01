/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text; no third-party source
 *   (memfn/PROVENANCE.md).
 *
 * memfn/src/levels.c — the accessor over levels.def, the kit's ISA levels
 * (R4e' batch 1; integration.md §R4.9.2.2): mf_levels() for the tests,
 * kit_level() for the seam and the rows, and kit_target_levels(), THE
 * ADMISSION of a level by a target (unit U2, R-37; target_seam.md §3). All
 * read the one table built here. And the levels' C-spelling half
 * (levels_c.def, ARV-11; neon_v.md §4.3), read only here, through
 * kit_level_c(); and THE ONE (form, level) TABLE (formlevels.def,
 * walk_vector.md §3.2 H2), `mf_formlv[]`, with the shared level-block and
 * token writers every member with level bodies calls (H6).
 */
#include <stddef.h>
#include <string.h>

#include "kit.h"

static const mf_level level_table[] = {
#define MF_LEVEL(token, family, needs, inc, vw, test_march, forbid, stamp) \
    { #token, family, needs, inc, vw, test_march, forbid, stamp },
#include "levels.def"
#undef MF_LEVEL
};

_Static_assert(sizeof level_table / sizeof level_table[0] == MF_NLEVEL,
               "one mf_level per levels.def token");

/* THE ONE (form, level) TABLE (formlevels.def; kit.h's mf_formdecl): row
 * FLV_<ID> at index FLV_<ID>. An MF_NAMES cell is a NULL-terminated name
 * list with static storage. */
#define MF_NAMES(...) ((const char *const[]){ __VA_ARGS__, NULL })
const mf_formdecl mf_formlv[MF_NFORMLV] = {
#define MF_FORMLV(id, name, form, level, opt, over, rungs, insn, reach, gmax, ct, applies, \
                  render, npos, mtype, ctz, ones, shift) \
    [FLV_##id] = { name, form, level, opt, over, rungs, insn, reach, gmax, ct, applies, \
                   render, npos, mtype, ctz, ones, shift },
#include "formlevels.def"
#undef MF_FORMLV
};
#undef MF_NAMES

const mf_level *mf_levels(size_t *n)
{
    if (n) *n = MF_NLEVEL;
    return level_table;
}

const mf_level *kit_level(unsigned lv)
{
    return lv < MF_NLEVEL ? &level_table[lv] : NULL;
}

/* 1 iff the comma-separated token list `list` holds the `len` bytes at `tok`
 * as one whole member. */
static int list_has(const char *list, const char *tok, size_t len)
{
    for (const char *p = list; *p;) {
        size_t n = strcspn(p, ",");
        if (n == len && !memcmp(p, tok, len)) return 1;
        p += n;
        if (*p) p++;
    }
    return 0;
}

/* THE ADMISSION (target_seam.md §3): level `l` is admitted for target `t`
 * iff `t` has a family, it is the level's, and every need of the level is
 * among t's features. The portable target (no family) admits none. */
static int admits(const mf_target *t, const mf_level *l)
{
    if (!t->family || strcmp(t->family->name, l->family)) return 0;
    for (const char *p = l->needs; *p;) {
        size_t n = strcspn(p, ",");
        if (!list_has(t->features, p, n)) return 0;
        p += n;
        if (*p) p++;
    }
    return 1;
}

unsigned kit_target_levels(const mf_target *t)
{
    unsigned m = 0;
    for (unsigned lv = 0; t && lv < MF_NLEVEL; lv++)
        if (admits(t, &level_table[lv])) m |= 1u << lv;
    return m;
}

/* THE LEVELS' C SPELLINGS (levels_c.def): one cell per (level, op), NULL
 * where the level spells no such op. Its layout is read here alone
 * (D204 add. 1). */
static const char *const level_c[MF_NLEVEL][LC_NOP] = {
#define MF_LEVEL_OP(op)
#define MF_LEVEL_C(level, op, text) [level][op] = text,
#include "levels_c.def"
#undef MF_LEVEL_C
#undef MF_LEVEL_OP
};

/* 1 iff level `lv` IMPLIES level `l2`: every target of the table admitting
 * lv admits l2 too (the fact the table check holds for a family's levels,
 * levels.def's ORDER), and some target admits lv. */
static int implies(unsigned lv, unsigned l2)
{
    size_t n;
    const mf_target *t = mf_targets(&n);
    int some = 0;
    for (size_t i = 0; i < n; i++) {
        if (!admits(&t[i], &level_table[lv])) continue;
        if (!admits(&t[i], &level_table[l2])) return 0;
        some = 1;
    }
    return some;
}

const char *kit_level_c(mf_art *art, unsigned lv, unsigned b, unsigned op)
{
    if (lv >= MF_NLEVEL || op >= LC_NOP) {
        kit_fail(art, "levels: no level %u or op %u", lv, op);
        return NULL;
    }
    unsigned rung = lv, found = 0;
    if (level_table[lv].vw != b) {
        for (unsigned l2 = 0; l2 < MF_NLEVEL; l2++)
            if (l2 != lv && level_table[l2].vw == b &&
                !strcmp(level_table[l2].family, level_table[lv].family) && implies(lv, l2)) {
                rung = l2;
                found++;
            }
        if (found != 1) {
            kit_fail(art, "levels: level %s has %s %u-byte rung", level_table[lv].stamp,
                     found ? "more than one" : "no", b);
            return NULL;
        }
    }
    const char *c = level_c[rung][op];
    if (!c) kit_fail(art, "levels: level %s spells no op %u", level_table[rung].stamp, op);
    return c;
}

/* kit.h: LEVEL lv's CELLS for an op list. */
int kit_level_cells(mf_art *art, unsigned lv, unsigned b, const unsigned *ops, size_t n,
                    const char *c[LC_NOP])
{
    for (size_t i = 0; i < n; i++)
        if (!(c[ops[i]] = kit_level_c(art, lv, b, ops[i]))) return -1;
    return 0;
}

/* kit.h: level lv's cells for one published op list. */
int kit_level_ops(mf_art *art, unsigned lv, unsigned b, const kit_ops *l, const char *c[LC_NOP])
{
    return kit_level_cells(art, lv, b, l->op, l->n, c);
}

/* kit.h: THE LEVEL BLOCK. */
int kit_level_block(mf_sink *o, uint32_t *includes, unsigned lv, kit_lvl_text text,
                    void *ctx)
{
    o->simd_open(o->u, (int)lv);
    *includes |= kit_level(lv)->includes;
    const int failed = text(ctx, o) != 0;
    if (!failed) o->puts(o->u, "\n");
    o->simd_close(o->u);
    return failed ? -1 : 0;
}

/* kit.h: THE TOKEN. */
void kit_note_form(kb *forms, const char *form, const unsigned *lv, unsigned n)
{
    kb_printf(forms, "%s%s@", forms->len ? "," : "", form);
    for (unsigned j = 0; j < n; j++)
        kb_printf(forms, "%s%s", j ? "+" : "", kit_level(lv[j])->stamp);
}
