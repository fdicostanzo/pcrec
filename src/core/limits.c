/* src/core/limits.c — the ONE accessor of a limits.def row's value by ID
 * ([GRAPH-FORM] r147 CAP-NARROWED's general form; graph_form.md's carried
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
 * The reader table below declares each row read by ID: its built-in value
 * (the row's own symbol, so a build-time `-D` on a BUILD_D/FLAG_D row moves
 * it exactly as at every other reader) and, where the row is raise-only per
 * compile, the `pcrec_options` field that raises it. Whether a row HAS such
 * a field is limits.def's own `override` column (`raisable` below, derived
 * from it), checked against the declaration at every read, so the two
 * cannot drift: a row declared raisable that limits.def says is not (or the
 * reverse) is an internal error, as is reading an undeclared row. */
#include "core/internal.h"

#include <stddef.h>

/* limits.def's `override` column as "a caller lever moves it per compile". */
#define PCREC_LIMOVR_NONE    false
#define PCREC_LIMOVR_BUILD_D false
#define PCREC_LIMOVR_FLAG    true
#define PCREC_LIMOVR_FLAG_D  true
#define PCREC_LIMIT(name, value, unit, kind, override, anchor, desc, home) \
    [PCREC_LIMID_##name] = PCREC_LIMOVR_##override,
static const bool raisable[PCREC_LIMID_N_] = {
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

#define READ(name, field) [PCREC_LIMID_##name] = { true, (uint64_t)(name), field }
static const LimitRead limit_reads[PCREC_LIMID_N_] = {
    READ(PCREC_MAX_DFA_STATES_TABLE, NO_RAISE),
    READ(PCREC_ANCHORED_MAX_STATES,  NO_RAISE),
    READ(PCREC_MAX_DFA_STATES_GOTO,  offsetof(pcrec_options, max_dfa_states_goto)),
    READ(PCREC_MAX_TABLE_ENTRIES,    NO_RAISE),
    READ(PCREC_MAX_SUBSET_ELEMS,     offsetof(pcrec_options, max_subset_elems)),
    READ(PCREC_MAX_AUTO_DFA_ELEMS,   offsetof(pcrec_options, max_auto_dfa_elems)),
};
#undef READ

/* `pcrec_limit_value` (internal.h): row `id`'s value for this compile. */
uint64_t pcrec_limit_value(Ctx *cx, PcrecLimitId id)
{
    const LimitRead *r = &limit_reads[id];
    if (!r->declared || (r->raise != NO_RAISE) != raisable[id])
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
