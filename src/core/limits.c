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
 * lever) or a raise_only.def row (the raise-only field, whose `uint64_t` type is
 * checked at compile time, so a lever of another shape cannot be declared).
 * Each read checks the declaration against limits.def's column: a lever
 * row declared FIXED (its lever would be silently ignored), a RAISE row
 * limits.def says has no lever, and an undeclared row are internal errors.
 * Which field a row's lever is, is declared ONCE, in src/core/raise_only.def
 * (RAISE-ONLY-FAMILY, r197 F1b): its rows expand into the raise rows
 * below, the library's refusal of a lowered field (compile.c) and the CLI's
 * argv table, so the three cannot disagree. */
#include "core/internal.h"

#include <limits.h>
#include <stddef.h>
#include <stdio.h>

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

/* A row with no lever. A raise row's field must be `uint64_t` (any other
 * field type is a compile error: `_Generic` below has no arm for it). */
#define READ_FIXED(name) [PCREC_LIMID_##name] = { true, (uint64_t)(name), NO_RAISE }
static const LimitRead limit_reads[PCREC_LIMID_N_] = {
    READ_FIXED(PCREC_MAX_DFA_STATES_TABLE),
    READ_FIXED(PCREC_ANCHORED_MAX_STATES),
    READ_FIXED(PCREC_MAX_TABLE_ENTRIES),
    READ_FIXED(PCREC_MAX_ONE_PASS_WORK),
/* one raise row per raise_only.def row, pasted HERE (not through a helper
 * macro): a FLAG_D row's name is itself a macro, which a second expansion
 * level would replace before the paste */
#define PCREC_RAISE_ONLY(row, field, flag) [PCREC_LIMID_##row] = { true, \
    (uint64_t)(row), \
    _Generic(((pcrec_options *)0)->field, uint64_t: offsetof(pcrec_options, field)) },
#include "core/raise_only.def"
#undef PCREC_RAISE_ONLY
};
#undef READ_FIXED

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

/* `pcrec_raise_only_check` (internal.h): the first raise-only field of `o`
 * set below its row's built-in, written as a malformed-option message. */
bool pcrec_raise_only_check(const pcrec_options *o, char *msg, size_t n)
{
#define PCREC_RAISE_ONLY(row, field, flag)                                    \
    if (o->field != 0 && o->field < (uint64_t)(row)) {                        \
        snprintf(msg, n, "pcrec_options." #field " is RAISE-ONLY: %llu is "   \
                 "below the built-in limit of %llu (0 means the built-in)",   \
                 (unsigned long long)o->field, (unsigned long long)(row));    \
        return true;                                                          \
    }
#include "core/raise_only.def"
#undef PCREC_RAISE_ONLY
    return false;
}

/* `pcrec_limit_count` (internal.h): row `id`'s value as a signed count,
 * saturated at LLONG_MAX. */
long long pcrec_limit_count(Ctx *cx, PcrecLimitId id)
{
    uint64_t v = pcrec_limit_value(cx, id);
    return v > (uint64_t)LLONG_MAX ? LLONG_MAX : (long long)v;
}
