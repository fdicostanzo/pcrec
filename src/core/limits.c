/* src/core/limits.c — the ONE accessor of a limits.def row's value by ID
 * ([CHECKERS] r147 CAP-NARROWED's general form; checkers.md's carried
 * row LATER-ROWS-FIT (iii)).
 *
 * A table that bounds something by a limits.def row names the row
 * (`PcrecLimitId`, internal.h, generated from every row) and reads its value
 * here, the row's built-in value or this compile's raise-only override:
 * the build sites' `cap`/`cells` columns (src/opt/dfamemo.c) and the subset
 * budget's two thresholds (`subset_charge`, src/ir/dfa.c). Before this, the
 * effective-cap question was asked by hand at three sites and the build
 * sites carried a narrowed three-member copy of the rows.
 *
 * THE DOMAIN (r158 LIMIT-READER-DOMAIN): a row with NO caller lever, or a
 * row whose lever is a RAISE-ONLY `uint64_t` `pcrec_options` field where 0
 * means "the built-in". limits.def's `override` column says only whether
 * SOME caller lever exists (`has_lever` below); FLAG rows of other shapes
 * exist (`int unroll_k`, the `int64_t` VM budgets, `window_search_width`'s
 * range) and are OUTSIDE this domain: a reader of one of them needs its own
 * accessor shape, never this 8-byte, nonzero-wins read.
 *
 * The reader table below declares each row read by ID: its built-in value
 * (the row's own symbol, so a build-time `-D` on a BUILD_D/FLAG_D row moves
 * it exactly as at every other reader) and its shape, `READ_FIXED` (no
 * lever) or `READ_RAISE` (the raise-only field, whose `uint64_t` type is
 * checked at compile time, so a lever of another shape cannot be declared).
 * Each read checks the declaration against limits.def's column: a lever
 * row declared FIXED (its lever would be silently ignored), a RAISE row
 * limits.def says has no lever, and an undeclared row are internal errors.
 * Which field a row's lever is stays a hand fact here and in cli/main.c's
 * `raise_only_limits[]` (RAISE-ONLY-FAMILY, a PLAN row in checkers.md). */
#include "core/internal.h"

#include <limits.h>
#include <stddef.h>

/* limits.def's `override` column as "some caller lever moves it per compile"
 * (of any shape: see THE DOMAIN above). */
#define PCREC_LIMOVR_NONE    false
#define PCREC_LIMOVR_BUILD_D false
#define PCREC_LIMOVR_FLAG    true
#define PCREC_LIMOVR_FLAG_D  true
#define PCREC_LIMIT(name, value, unit, kind, override, anchor, desc, home) \
    [PCREC_LIMID_##name] = PCREC_LIMOVR_##override,
static const bool has_lever[PCREC_LIMID_N_] = {
#include "core/limits.def"
};
#undef PCREC_LIMIT

/* Each row's name, for the diagnostic. */
#define PCREC_LIMIT(name, value, unit, kind, override, anchor, desc, home) \
    [PCREC_LIMID_##name] = #name,
static const char *const limit_name[PCREC_LIMID_N_] = {
#include "core/limits.def"
};
#undef PCREC_LIMIT

enum { NO_RAISE = -1 };

/* One row read by ID: declared, its built-in value, and the offset of the
 * `pcrec_options` field raising it (NO_RAISE: none). */
typedef struct {
    bool      declared;
    uint64_t  builtin;
    ptrdiff_t raise;
} LimitRead;

/* A row with no lever; a row raised by the `uint64_t` field `f` (any other
 * field type is a compile error: `_Generic` has no arm for it). */
#define READ_FIXED(name) [PCREC_LIMID_##name] = { true, (uint64_t)(name), NO_RAISE }
#define READ_RAISE(name, f) [PCREC_LIMID_##name] = { true, (uint64_t)(name), \
    _Generic(((pcrec_options *)0)->f, uint64_t: offsetof(pcrec_options, f)) }
static const LimitRead limit_reads[PCREC_LIMID_N_] = {
    READ_RAISE(PCREC_MAX_NFA_STATES,      max_nfa_states),
    READ_FIXED(PCREC_MAX_DFA_STATES_TABLE),
    READ_FIXED(PCREC_ANCHORED_MAX_STATES),
    READ_RAISE(PCREC_MAX_DFA_STATES_GOTO, max_dfa_states_goto),
    READ_FIXED(PCREC_MAX_TABLE_ENTRIES),
    READ_RAISE(PCREC_MAX_SUBSET_ELEMS,    max_subset_elems),
    READ_RAISE(PCREC_MAX_AUTO_DFA_ELEMS,  max_auto_dfa_elems),
    READ_RAISE(PCREC_MAX_LOOKAROUND_DFA_CELLS, max_lookaround_dfa_cells),
};
#undef READ_FIXED
#undef READ_RAISE

/* `pcrec_limit_value` (internal.h): row `id`'s value for this compile. */
uint64_t pcrec_limit_value(Ctx *cx, PcrecLimitId id)
{
    const LimitRead *r = &limit_reads[id];
    if (!r->declared || (r->raise != NO_RAISE) != has_lever[id])
        pcrec_ctx_fail(cx, 0, "internal error: limits.def row %s is read by ID "
                       "without a reader declaration that agrees with its "
                       "override column (src/core/limits.c)", limit_name[id]);
    if (r->raise != NO_RAISE) {
        uint64_t v = *(const uint64_t *)(const void *)
                     ((const char *)cx->opt + r->raise);
        if (v) return v;
    }
    return r->builtin;
}

/* `pcrec_limit_count` (internal.h): row `id`'s value as a signed count,
 * saturated at LLONG_MAX. */
long long pcrec_limit_count(Ctx *cx, PcrecLimitId id)
{
    uint64_t v = pcrec_limit_value(cx, id);
    return v > (uint64_t)LLONG_MAX ? LLONG_MAX : (long long)v;
}
