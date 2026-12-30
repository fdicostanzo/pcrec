/* pcrec_compile(): the pipeline driver — parse -> NFA -> DFA -> emit.
 * Error handling is longjmp-based (pcrec_ctx_fail); all allocations are owned by
 * the Job/arena so the error path can clean up wholesale. */

#include <errno.h>
#include <ctype.h>
#include <limits.h>
#include <stdint.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>

#include "core/internal.h"
#include "enc/enc.h"
#include "facts/startanch.h"
#include "opt/scan_choice.h"
#include "../shared/message_fit.h"

/* Is this refusal a broken invariant of the compiler's own? By its text, which
 * every such site opens with "internal error": in the format, or in a message
 * already rendered and passed through "%s". Read before the message is
 * written, so a caller that gave no `err` gets the same answer. */
static bool fail_is_internal(const char *fmt, va_list ap)
{
    const char tag[] = "internal error";
    const char *text = strcmp(fmt, "%s") == 0 ? va_arg(ap, const char *) : fmt;
    return text && strncmp(text, tag, sizeof tag - 1) == 0;
}

/* Records `cause` and formats the printf-style refusal into `cx->err`
 * (position plus the PATTERN input tag) when a caller supplied one, then
 * raises the FAIL exit: the innermost recovery frame that receives it
 * (src/core/frame.c's receive table; `cx->jb` where no frame is armed) -- the
 * one exit every refusal in a compile funnels through. */
__attribute__((noreturn, format(printf, 4, 0)))
static void ctx_raise(Ctx *cx, PcrecCause cause, size_t pos, const char *fmt,
                      va_list args)
{
    cx->cause = cause;
    if (cx->err) {
        va_list ap;
        va_copy(ap, args);
        pcrec_message_vfit(cx->err->msg, sizeof(cx->err->msg), fmt, ap);
        va_end(ap);
        /* [K79] a diagnostic that names an emitted identifier names it at
         * the caller's prefix, never the placeholder. Only a broken invariant
         * names one, and its arguments are the compiler's own text. A refusal
         * is left as written: its arguments are the caller's (a path, a name),
         * and may hold the placeholder's bytes (K240). A refusal that comes to
         * name an emitted identifier renders that argument itself. */
        if (cx->user_prefix && cx->cause == PCREC_CAUSE_INTERNAL)
            pcrec_render_prefix_msg(cx->err->msg, sizeof(cx->err->msg),
                                    cx->user_prefix);
        cx->err->pos = pos;
        /* [M4.4] (subst note §9 Q8, D42.4): pcrec_compile()'s only input is
         * the pattern text today — the substitution-template compiler
         * ([M4-SUBST]) is the first future producer of
         * PCREC_ERR_INPUT_TEMPLATE. */
        cx->err->input = PCREC_ERR_INPUT_PATTERN;
    }
    pcrec_frame_raise(cx, PCREC_EXIT_FAIL);
}

void pcrec_ctx_raise(Ctx *cx, PcrecCause cause, size_t pos, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    ctx_raise(cx, cause, pos, fmt, ap);
}

void pcrec_ctx_decline(Ctx *cx, size_t pos, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    ctx_raise(cx, PCREC_CAUSE_DECLINED, pos, fmt, ap);
}

/* A refusal of the pattern or its options, or, by its text, an internal error. */
void pcrec_ctx_fail(Ctx *cx, size_t pos, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    const bool internal = fail_is_internal(fmt, ap);
    va_end(ap);
    va_start(ap, fmt);
    ctx_raise(cx, internal ? PCREC_CAUSE_INTERNAL : PCREC_CAUSE_REFUSED, pos, fmt, ap);
}

/* [M4.7b/K7] See internal.h for why there is exactly one of these. The
 * `errno == ENOMEM` distinction is deliberately NOT drawn: malloc failing for
 * any reason is the same event to a caller, and reading errno after a
 * longjmp-shaped path is a portability question with no payoff. */
#define NOMEM_TEXT "out of memory compiling this pattern (the compiler could " \
                   "not allocate; shrink the pattern or raise the limit)"
void pcrec_ctx_nomem(Ctx *cx)
{
    pcrec_ctx_raise(cx, PCREC_CAUSE_NOMEM, 0, NOMEM_TEXT);
}

void pcrec_ctx_unread(Ctx *cx, int why, const char *said)
{
    pcrec_ctx_raise(cx, why == ENOMEM ? PCREC_CAUSE_NOMEM : PCREC_CAUSE_UNREAD, 0,
                    "%s", said);
}

/* Can a retry row that leaves the VM program's node count as it is still help?
 * Not after a stop at the node limit, unless a rung of the ladder run that led
 * here got past that limit and failed on something else: the row restarts the
 * ladder, and that smaller `K` may fit without what the row drops. Where every
 * rung stopped on nodes too, or no ladder ran, the retry fails the same way, at
 * the cost of a whole ladder (r294 F2). */
static bool size_same_nodes_can_help(const Ctx *cx)
{
    return !cx->size_stopped_nodes || cx->size_rung_past_nodes;
}

/* Records a SIZE refusal for the retry rows, before the diagnostic that ends
 * the attempt: `n` against `cap`, in the unit of the limit crossed (bytes, or
 * nodes for the VM node limit). Labelled first ([OPT-4]): this compiler has one
 * FAIL recovery point, so a row that acts on a particular failure has to be
 * told it here. `stopped`: the attempt ends before its text is complete, so
 * `n` is a lower bound of what it would have measured. */
static void size_refusal(Ctx *cx, bool stopped, unsigned long long n,
                         unsigned long long cap)
{
    cx->size_cap_refused = true;
    /* [COMPOUND] the refused text is an ASSEMBLED compound: the
     * `drop-compound` row's arrival label (§A.8). */
    cx->comp_assembled = cx->job->comp_shell != NULL;
    cx->size_cap_bytes = n;
    cx->size_cap_limit = cap;
    if (!stopped) return;
    cx->size_stopped = true;
    /* the `drop-handoff` row's input, which a complete attempt sets at the
     * text it writes after the program: asked here, so the row fires after a
     * stop exactly where it would have fired without one. The question costs a
     * walk of the whole pattern, so it is not put where the row cannot help. */
    cx->job->req_handoff_vm = size_same_nodes_can_help(cx) && pcrec_req_handoff_in_vm(cx);
}

/* What the caller can do about a refusal, each part only where it is known to
 * help (K207): `unroll`, the factor to pass as `--unroll=`, or 0; the byte
 * limits to raise. */
typedef struct { int unroll; bool code, source; } SizeAdvice;

/* `snprintf` for a diagnostic, which `pcrec_error.msg` cuts at its own size. */
static void size_put(char *msg, size_t len, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(msg, len, fmt, ap);
    va_end(ap);
}

/* Writes the refusal's diagnostic: which limit, by how much, and `h`'s advice.
 * Every text stays inside pcrec_error.msg's 256 bytes with all of its advice at
 * the shipped limits: a diagnostic that names the fix and is then truncated has
 * not named it. No `.o` figure on the code limit: the ~17 % source-to-object
 * ratio is measured against TOTAL source, and that limit is about compile TIME. */
static void size_refusal_text(char *msg, size_t len, const SizeRefusal *r, SizeAdvice h)
{
    char what[96] = "", opt[96] = "";
    if (h.unroll) snprintf(what, sizeof what, "try --unroll=%d", h.unroll);
    if (h.code || h.source)
        snprintf(opt, sizeof opt, "raise %s%s%s", h.code ? "--max-emit-code-bytes" : "",
                 h.code && h.source ? " and " : "", h.source ? "--max-emit-bytes" : "");
    char adv[232];   /* what follows a first piece of advice that is always there */
    snprintf(adv, sizeof adv, "%s%s%s%s%s", *what ? (*opt ? ", " : ", or ") : "", what,
             *opt ? ", or " : "", opt, r->groups ? ", or pass --no-captures" : "");
    const char *least = r->stopped ? "at least " : "";
    switch (r->kind) {
    case SIZE_REF_NONE: return;
    case SIZE_REF_CODE:
        size_put(msg, len, "pattern too large: %s%llu bytes of emitted code (limit "
                 "%llu), which gcc cannot compile in reasonable time. "
                 "Repeat counts MULTIPLY through nesting -- lower a count%s",
                 least, r->n, r->cap, adv);
        return;
    case SIZE_REF_SOURCE:
        size_put(msg, len, "pattern too large: %s%llu bytes of emitted C source "
                 "(limit %llu, ~%llu KB .o). Lower a repeat count%s; see "
                 "limits.md \"Handling an oversized artifact\"",
                 least, r->n, r->cap, r->n * 17 / 100 / 1024, adv);
        return;
    case SIZE_REF_NODES:
        size_put(msg, len, "pattern too large (VM exceeds %llu emitted nodes)%s%s",
                 r->cap, *adv ? " -- lower a repeat count" : "", adv);
        return;
    case SIZE_REF_PRODUCT:
        size_put(msg, len, "pattern too large: nested bounded repeats would "
                 "replicate a body %llu times in total (limit %llu). "
                 "Repetition counts MULTIPLY through nesting%s "
                 "-- lower a count, %sreduce the nesting%s", r->n, r->cap,
                 *adv ? "" : ", so depth costs far more than any one count suggests",
                 *adv ? "" : "or ", adv);
        return;
    case SIZE_REF_COPIES:
        size_put(msg, len, "pattern too large: a bounded repeat would replicate its body "
                 "%llu times (limit %llu). A body containing an alternation is "
                 "copied once per repetition -- lower the count, or remove the "
                 "alternation so the body compiles to a span loop instead%s",
                 r->n, r->cap, adv);
        return;
    case SIZE_REF_SLOTS:
        size_put(msg, len, "pattern too large: its inlined subroutine "
                 "calls need more save slots than can be numbered%s%s",
                 *adv ? " -- lower a repeat count" : "", adv);
        return;
    }
}

/* Ends the attempt on the size refusal `r`, at pattern offset `pos`. The text
 * carries no advice yet: `compile_driver` writes it again, with what is then
 * known to help, when this refusal is the compile's answer. */
__attribute__((noreturn))
static void refuse_size(Ctx *cx, SizeRefusal r, size_t pos)
{
    char msg[sizeof ((pcrec_error *)0)->msg];
    cx->size_ref = r;
    size_refusal_text(msg, sizeof msg, &r, (SizeAdvice){ 0, false, false });
    pcrec_ctx_decline(cx, pos, "%s", msg);
}

/* [ENG-TDFA] Is this artifact, `n` bytes against `cap`, over the limit only by the
 * walk that finds its moving groups, which no rung of the ladder drops? */
static bool over_by_groups(const Ctx *cx, unsigned long long n, unsigned long long cap)
{
    const size_t walk = cx->job->finish_len;
    return walk && n >= walk && n - walk <= cap;
}

/* The emitted-code limit's one refusal. `source_over`: is the source limit
 * crossed too, or possibly crossed (an attempt that stopped cannot say). */
__attribute__((noreturn))
static void refuse_code_size(Ctx *cx, bool stopped, unsigned long long n,
                             unsigned long long cap, bool source_over)
{
    size_refusal(cx, stopped, n, cap);
    refuse_size(cx, (SizeRefusal){ SIZE_REF_CODE, stopped, true, source_over, n, cap,
                                   over_by_groups(cx, n, cap) }, 0);
}

/* The emitted-source limit's one refusal. A complete attempt reaches it only
 * within the code limit. */
__attribute__((noreturn))
static void refuse_total_size(Ctx *cx, bool stopped, unsigned long long n,
                              unsigned long long cap)
{
    size_refusal(cx, stopped, n, cap);
    refuse_size(cx, (SizeRefusal){ SIZE_REF_SOURCE, stopped, stopped, true, n, cap,
                                   over_by_groups(cx, n, cap) }, 0);
}

bool pcrec_size_past_stop(const Ctx *cx, unsigned long long code)
{
    return cx->size_stop_code && code > cx->size_stop_code;
}

void pcrec_size_floor(Ctx *cx, unsigned long long code, unsigned long long total)
{
#ifdef PCREC_SIZE_FLOOR_CHECK
    if (!cx->size_floor_asked) {
        cx->size_floor_asked = true;
        cx->size_floor_handoff = pcrec_req_handoff_in_vm(cx);
    }
    if (code > cx->size_floor_max) cx->size_floor_max = code;
    if (total > cx->size_floor_total_max) cx->size_floor_total_max = total;
#endif
    if (pcrec_size_past_stop(cx, code))
        refuse_code_size(cx, true, code,
                         pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES)), true);
    if (cx->size_stop_total && total > cx->size_stop_total)
        refuse_total_size(cx, true, total,
                          pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES)));
}

/* K196: a size refusal like the two above, because the count follows the
 * unroll factor and the optional parts as the bytes do: the ladder or a
 * smaller form may fit where this attempt did not. */
void pcrec_size_stop_nodes(Ctx *cx, long long nodes)
{
    cx->size_stopped_nodes = true;
    size_refusal(cx, true, (unsigned long long)nodes, PCREC_MAX_VM_NODES);
    refuse_size(cx, (SizeRefusal){ SIZE_REF_NODES, true, false, false,
                                   (unsigned long long)nodes, PCREC_MAX_VM_NODES, false }, 0);
}

/* K207: refusals the plan can already make. The product and the slots are size
 * refusals like the node limit's, whose value the product shares, and no row
 * that leaves the program's nodes alone can help them. The copies of ONE repeat
 * pass their limit only at a factor the caller asked for (or with the counter
 * rung denied), so no row and no ladder is asked; the record is what lets the
 * diagnostic name a factor that fits. */
void pcrec_size_stop_count(Ctx *cx, SizeRefKind kind, long long n, size_t pos)
{
    const unsigned long long cap = kind == SIZE_REF_PRODUCT ? PCREC_MAX_VM_REPLICATION_PRODUCT
                                 : kind == SIZE_REF_COPIES  ? PCREC_MAX_VM_REPEAT_COPIES : 0;
    if (kind != SIZE_REF_COPIES) {
        cx->size_stopped_nodes = true;
        size_refusal(cx, true, (unsigned long long)n, cap);
    }
    refuse_size(cx, (SizeRefusal){ kind, true, false, false, (unsigned long long)n, cap, false }, pos);
}

/* K154 REFUSES a pattern whose own text is past an emitted-size cap, before
 * it is parsed. EXACT, not an estimate: an artifact with an `rx_info` carries
 * the pattern as a string literal (`emit_info_def`, at least one byte of code
 * per pattern byte), whatever the engine, the unroll factor or the rung, so
 * no attempt could have fitted. Parsing first cost ~700 bytes of memory per
 * byte of a pattern the size of the caller's input file. */
static void refuse_long_text(Ctx *cx)
{
    if (!pcrec_entry_requested(cx, PCREC_ENTRY_INFO)) return;
    const unsigned long long code =
        pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES));
    const unsigned long long tot =
        pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES));
    if (cx->patlen > code)
        pcrec_ctx_fail(cx, 0, "pattern too large: its own text is %zu bytes of "
                       "emitted code (limit %llu), since the artifact carries it "
                       "(rx_info.pattern). Shorten it, or raise "
                       "--max-emit-code-bytes", cx->patlen, code);
    if (cx->patlen > tot)
        pcrec_ctx_fail(cx, 0, "pattern too large: its own text is %zu bytes of "
                       "emitted C source (limit %llu), since the artifact carries "
                       "it (rx_info.pattern). Shorten it, or raise "
                       "--max-emit-bytes", cx->patlen, tot);
}

/* Zero-fills `*opt` and lays down the shipped defaults (prefix "rx", byte
 * encoding, no companion header, the size-warning on) so a caller's own field
 * writes are the only thing that can override them. */
void pcrec_default_options(pcrec_options *opt)
{
    memset(opt, 0, sizeof(*opt));
    opt->prefix = "rx";
    opt->encoding = PCREC_ENC_BYTE;
    opt->header_name = NULL; /* self-contained .c by default */
    /* [OPT-4] the advisory size warning is ON by default. It is the one
     * `pcrec_options` field whose zero value means DISABLED rather than
     * "use the built-in", which is why it is set here explicitly: a caller
     * who memsets the struct and calls `pcrec_compile` gets no warning, and
     * that is deliberate — a library embedder has not asked for stderr. The
     * CLI, which has, goes through this function. */
    opt->warn_emit_bytes = PCREC_DEFAULT_WARN_EMIT_BYTES;
}

/* [EMIT-VERB] (D111, D112) IS THIS AXIS ON? The first reader of
 * `src/core/axes.def`'s `default_state` column, and it is general over every
 * row rather than a clause for the one axis that needed it: deny wins, then
 * force, then the row's own declared default. For the twenty-two rows that
 * are DEFAULT_ON with no force bit it reduces to `!(flags & deny)`, which is
 * what every call site in this tree spells inline today — those are not
 * rewritten here (they are correct, and rewriting them would move no byte for
 * no reason), but a row whose default is OFF cannot be read that way at all,
 * which is why the function exists.
 *
 * An axis with neither bit in the table answers ON, the same answer a
 * hand-written `!(flags & 0)` would give. */
bool pcrec_axis_on(uint64_t flags, uint64_t deny, uint64_t force)
{
    if (deny  && pcrec_flags_has(flags, deny))  return false;
    if (force && pcrec_flags_has(flags, force)) return true;
/* The `!= 0` is spelled rather than left implicit because a row's `0`
 * column and MOST of its macro column are ENUM CONSTANTS since
 * [OPT-REQPOS] widened the flags enum to `1ull << N`, and gcc reads an
 * enum constant in a boolean context as a likely mistake
 * (`-Wint-in-bool-context`, which `make strict` promotes to an error).
 * [b2fix] (2026-09-23) pulled bit 31 (`PCREC_NO_REQ_RUN`) out of the enum
 * into a `#define` (its value exceeds `INT_MAX`, which `-Wpedantic`
 * refuses as an enumerator before C23 — lib/pcrec.h's own comment at that
 * site), so this row's `dm` is now a plain integer constant expression
 * rather than an enum constant; the cast is still correct and still
 * needed for every OTHER row, so it stays uniform here rather than
 * special-cased per macro. Same value, same generated code either way. */
#define PCREC_AXIS(dm, df, fm, ff, defst)                                 \
    if ((deny  && (uint64_t)(dm) != 0 && (uint64_t)(dm) == deny) ||       \
        (force && (uint64_t)(fm) != 0 && (uint64_t)(fm) == force))        \
        return (defst) == PCREC_AXIS_DEFAULT_ON;
#define PCREC_XAXIS(n, NAME, lever, defst)   /* internal keys: no public bit */
#include "core/axes.def"
    return true;
}

/* [FLAG-ACCESS] every key `axes.def` names is zero (no such bit) or ONE bit,
 * which is what lets `pcrec_flags_has` (internal.h) read a key as a single
 * axis; a multi-bit key is only ever a caller's own OR. Derived from the
 * table, not retyped beside it. */
#define PCREC_AXIS(dm, df, fm, ff, defst)                                  \
    _Static_assert(((uint64_t)(dm) & ((uint64_t)(dm) - 1)) == 0,           \
                   "axes.def deny key is not a single bit");               \
    _Static_assert(((uint64_t)(fm) & ((uint64_t)(fm) - 1)) == 0,           \
                   "axes.def force key is not a single bit");
#define PCREC_XAXIS(n, NAME, lever, defst)                                \
    _Static_assert((n) < 32 && (n) < PCREC_XI_COUNT,                     \
                   "axes.def internal key index out of range");
#include "core/axes.def"

/* [FLAG-DEMOTE] THE INTERNAL KEYS' ONE TABLE: `PCREC_XKEY(NAME)`
 * (core/internal.h) is the address of a row here, so it is defined ONCE,
 * with external linkage (map rev 2.1 G5): a per-TU copy would make two
 * spellings of one key compare unequal. Each row is generated from its
 * `PCREC_XAXIS` line in core/axes.def. */
const struct PcrecXAxis pcrec_xaxis_rows[PCREC_XI_COUNT] = {
#define PCREC_AXIS(dm, df, fm, ff, defst)
#define PCREC_XAXIS(n, NAME, lever, defst) \
    [n] = { (n), #NAME, "PCREC_XKEY(" #NAME ")", lever, defst },
#include "core/axes.def"
};
/* The rows' indexes are DENSE and distinct: their union is 0..COUNT-1. */
enum {
    PCREC_XI_UNION_ = 0u
#define PCREC_AXIS(dm, df, fm, ff, defst)
#define PCREC_XAXIS(n, NAME, lever, defst) | (1u << (n))
#include "core/axes.def"
};
_Static_assert(PCREC_XI_COUNT < 32 &&
               (unsigned)PCREC_XI_UNION_ == (1u << PCREC_XI_COUNT) - 1u,
               "axes.def internal key indexes are not dense from 0");

/* The internal key whose lever spelling, less its `--harness=` prefix, is
 * exactly `x`; NULL for none (the caller's unknown-option path). */
PcrecXKey pcrec_xaxis_by_lever(const char *x)
{
    static const char pfx[] = "--harness=";
    for (unsigned i = 0; i < (unsigned)PCREC_XI_COUNT; i++) {
        const char *l = pcrec_xaxis_rows[i].lever;
        if (!strncmp(l, pfx, sizeof pfx - 1) && !strcmp(l + sizeof pfx - 1, x))
            return &pcrec_xaxis_rows[i];
    }
    return NULL;
}

/* [ART-SIZE] THE TWO EMITTED-SIZE QUANTITIES are measured on the finished
 * buffer by `pcrec_emit_size_measure` (src/core/sb.c, which carries the
 * definition's reasons; moved there for [MEMFN] RQ-3 so the SIMD bracket can
 * measure its own text) and read through `pcrec_sb_size_decide`, which
 * subtracts the guarded text. */

/* The two numbers the caps read. TOTAL is the artifact minus its comments
 * (the size log's quantity); CODE is that minus its table initializers. */
static size_t emit_size_total(const PcrecEmitSize *z) { return z->total - z->prose; }
/* CODE = TOTAL minus this artifact's TABLE bytes, floored at zero -- the
 * size-cap term actually charged, per the comment above emit_size_total. */
static size_t emit_size_code(const PcrecEmitSize *z)
{
    size_t t = z->total - z->prose;
    return t > z->tables ? t - z->tables : 0;
}

/* True iff `p` is a legal emitted-symbol prefix: non-empty, within
 * PCREC_MAX_PREFIX_LEN, alpha-or-underscore first, alnum-or-underscore after. */
static bool valid_prefix(const char *p)
{
    if (!p || !*p || strlen(p) > PCREC_MAX_PREFIX_LEN) return false;
    if (!isalpha((unsigned char)p[0]) && p[0] != '_') return false;
    for (const char *q = p + 1; *q; q++)
        if (!isalnum((unsigned char)*q) && *q != '_') return false;
    return true;
}

/* [COMPOUND] THE NAMESPACE RESERVATION TABLE (compound.md §A.5; alignment
 * note §8.3): the symbol families pcrec reserves, one first-match row each,
 * and the user prefixes each refuses -- a prefix that could spell a reserved
 * name inside one translation unit. A new reservation is a row, never a
 * second refusal. `docs/spec/cli.md` lists the rows beside `-p`'s grammar.
 * Row 2 (`callout-bindings`, `rx_callout_<name>`) arrived with its first
 * producer ([INLINE-C] stage 1b, docs/design/inline_c/inline_c.md §1.4). The binding
 * NAME's own rule (no `__`) is the parser's, at the `(?C"name")` port
 * (src/parse/mod_callouts.c): it is a pattern fact, not a prefix one. */
typedef struct {
    const char *name;
    bool (*refuses)(const char *prefix);
    const char *why;
} NsReserve;

/* row 1: a compound's parts are `<prefix>__<role>`, so a user prefix with
 * `__` can collide with a part beside a compound in one TU. */
static bool ns_parts(const char *p) { return strstr(p, "__") != NULL; }
/* row 2: a callout artifact declares `extern const rx_callout_ref
 * rx_callout_<name>`, unprefixed; a prefix `rx_callout` or `rx_callout_...`
 * names its own entries inside that family (`-p rx_callout` emits
 * `rx_callout_search`, which `(?C"search")` binds). */
static bool ns_callout(const char *p)
{
    static const char fam[] = "rx_callout";
    const size_t l = sizeof fam - 1;
    return !strncmp(p, fam, l) && (p[l] == '\0' || p[l] == '_');
}
/* row 3: the harness lever's reserved prefix (compound.md §A.11). */
static bool ns_harness(const char *p)
{
    return !strncmp(p, PCREC_HARNESS_PREFIX, sizeof PCREC_HARNESS_PREFIX - 1);
}

/* row 4: the subst types block's and the support unit's names
 * (docs/spec/subst_api.md §1¶2: `pcrec_subst_*`, and the macros
 * `PCREC_SUBST_*` and `PCREC_SUPPORT_*`) share a TU with any artifact. A
 * prefix that opens one of their families, in either case, could spell one;
 * so could one whose subst artifact's own names do (`<prefix>_subst_*`):
 * `-p pcrec`'s record would be `pcrec_subst_info`, the record type's tag. */
static const char *const ns_subst_families[] = { "pcrec_subst", "pcrec_support" };
static bool ns_subst_opens(const char *p)
{
    for (size_t i = 0; i < sizeof ns_subst_families / sizeof ns_subst_families[0]; i++) {
        size_t l = strlen(ns_subst_families[i]);
        if (!strncasecmp(p, ns_subst_families[i], l) && (p[l] == '\0' || p[l] == '_'))
            return true;
    }
    return false;
}
static bool ns_subst_block(const char *p)
{
    char stem[PCREC_MAX_PREFIX_LEN + sizeof "_subst"];   /* p is a valid prefix by now */
    snprintf(stem, sizeof stem, "%s_subst", p);
    return ns_subst_opens(p) || ns_subst_opens(stem);
}

static const NsReserve ns_reserved[] = {
    { "parts", ns_parts,
      "contains `__`, which is reserved for a compound's parts (<prefix>__<role>)" },
    { "callout-bindings", ns_callout,
      "is rx_callout or begins with rx_callout_, the family a callout's binding (rx_callout_<name>) is declared in" },
    { "harness-lever", ns_harness,
      "begins with a prefix reserved for pcrec's own internal symbols" },
    { "subst-block", ns_subst_block,
      "is pcrec or opens a family the subst block reserves (pcrec_subst, pcrec_support)" },
};

/* The reservation row `p` falls under, or NULL. */
static const NsReserve *ns_reserved_by(const char *p)
{
    for (size_t i = 0; i < sizeof ns_reserved / sizeof ns_reserved[0]; i++)
        if (ns_reserved[i].refuses(p)) return &ns_reserved[i];
    return NULL;
}

/* [M4-SUBST] True iff `p` is a prefix pcrec_compile accepts; else false
 * with `why` filled. The subst compiler's -p check, so a template and a
 * regex share one prefix rule (valid_prefix + the reservation table). */
bool pcrec_prefix_acceptable(const char *p, char *why, size_t whysz)
{
    if (!valid_prefix(p)) {
        snprintf(why, whysz, "invalid symbol prefix (must be a C identifier, <= %d chars)",
                 PCREC_MAX_PREFIX_LEN);
        return false;
    }
    const NsReserve *ns = ns_reserved_by(p);
    if (ns) {
        snprintf(why, whysz, "invalid symbol prefix: it %s", ns->why);
        return false;
    }
    return true;
}

/* A header name goes into its `#include` as written, C having no escape for
 * one, so an empty name and a byte that ends the name or the line there are
 * refused. */
bool pcrec_header_name_acceptable(const char *name, char *why, size_t whysz)
{
    if (!name || (*name && !strpbrk(name, "\"\n\r"))) return true;
    snprintf(why, whysz, "invalid output name: the header's name is empty or holds a "
             "'\"' or a line break, which #include cannot name");
    return false;
}

/* The template's parse and emission, as a `pcrec_arena_run` body over the
 * arena the parse is written in. */
typedef struct {
    Arena                   *a;
    const char              *tmpl;
    size_t                   len;
    const PcrecSubstOptions *o;
    pcrec_output            *out;
    pcrec_error             *err;
    int                      rc;
    bool                     emitted;
} SubstJob;
static void subst_body(void *ud)
{
    SubstJob *j = ud;
    SubstTmpl t;
    j->rc = pcrec_subst_parse(j->a, j->tmpl, j->len, j->o->encoding,
                              j->o->extended, &t, j->err);
    if (j->rc == 0)
        j->emitted = pcrec_emit_subst(j->a, j->tmpl, j->len, &t, j->o, j->out);
}

/* [M4-SUBST] Compiles a substitution template into a subst artifact: the
 * prefix check `pcrec_compile` applies, the template parse, the emitter.
 * Not a pattern compile, so it does not run `compile_driver` and has no
 * `Ctx` (docs/spec/subst_api.md §5). */
int pcrec_subst_compile(const char *tmpl, size_t len, const PcrecSubstOptions *o,
                        pcrec_output *out, pcrec_error *err)
{
    Arena a = { 0 };
    SubstJob j = { .a = &a, .tmpl = tmpl, .len = len, .o = o, .out = out, .err = err };
    out->c_src = out->h_src = NULL;
    if (!pcrec_prefix_acceptable(o->prefix, err->msg, sizeof err->msg) ||
        !pcrec_header_name_acceptable(o->header_name, err->msg, sizeof err->msg)) {
        err->pos = 0;
        err->input = PCREC_ERR_INPUT_TEMPLATE;
        return -1;
    }
    const bool ran = pcrec_arena_run(&a, subst_body, &j);
    pcrec_arena_free(&a);
    if (ran && j.rc != 0) return j.rc;
    if (ran && j.emitted) return 0;
    *err = (pcrec_error){ .msg = "out of memory compiling this template",
                          .input = PCREC_ERR_INPUT_TEMPLATE };
    return -1;
}

/* Frees every heap array and StrBuf a Job may have allocated
 * (NFA/DFA/reverse-DFA/optional-anchored-DFA state+table arrays, the
 * text/header/vm/ir scratch buffers, the two [ART-SIZE] scratch buffers, the
 * taken-but-unpublished output strings) plus the compile's arena, then clears
 * `cx->job` -- the one cleanup both the success path and every longjmp'd
 * refusal calls, so a new allocation belongs here or it leaks on abort. */
static void job_cleanup(Ctx *cx)
{
    if (cx->job) {
        /* [WINDOW-E1] F-5: the attempt's end, so its asks join the
         * compile's union before its record is freed (D167 addendum 3). */
        if (cx->find_union) *cx->find_union |= pcrec_find_asked(cx);
        /* [MEASURE-SET] M0: and its kit read's `consulted` (§3.5) */
        if (cx->meas_union && cx->job->meas_consulted) *cx->meas_union = true;
        free(cx->job->nfa.st);
        free(cx->job->rnfa.st);
        free(cx->job->dfa.st);
        free(cx->job->dfa.tab);
        free(cx->job->rdfa.st);
        free(cx->job->rdfa.tab);
        /* [ENG-ABS] the optional MATCH-HERE machine, freed on exactly the same
         * terms — it is heap-held for longjmp cleanup's sake like the two
         * above, and an OVERFLOWED one still owns whatever it allocated before
         * it stopped. */
        free(cx->job->adfa.st);
        free(cx->job->adfa.tab);
        /* [FINDALL-NEXT] the iterator's retry machine, the same terms. */
        free(cx->job->nedfa.st);
        free(cx->job->nedfa.tab);
        /* D164 B3 the set of machines that is not live (see Job.xnfa). */
        free(cx->job->xnfa.st);
        free(cx->job->xrnfa.st);
        free(cx->job->xdfa.st);
        free(cx->job->xdfa.tab);
        free(cx->job->xrdfa.st);
        free(cx->job->xrdfa.tab);
        free(cx->job->xadfa.st);
        free(cx->job->xadfa.tab);
        free(cx->job->xprio.st);
        free(cx->job->xprio.tab);
        /* [CHECKERS] U2b the checker builds' scratch machine. */
        free(cx->job->chknfa.st);
        free(cx->job->chkdfa.st);
        free(cx->job->chkdfa.tab);
        /* [LANDWALK] the landmark machine and the NFA its gate reused. */
        free(cx->job->lmnfa.st);
        free(cx->job->lmdfa.st);
        free(cx->job->lmdfa.tab);
        free(cx->job->fnfa.st);
        free(cx->job->fdfa.st);
        free(cx->job->fdfa.tab);
        pcrec_sb_free(&cx->job->csb);
        pcrec_sb_free(&cx->job->hsb);
        pcrec_sb_free(&cx->job->vmsb);
        pcrec_sb_free(&cx->job->irsb);
        pcrec_sb_free(&cx->job->scr_test);   /* [ART-SIZE] the two scratch buffers, */
        pcrec_sb_free(&cx->job->scr_desc);   /* see internal.h's Job.scr_* comment  */
        /* [M4.7b/K7] Strings already TAKEN from the buffers above but not yet
         * published to the caller. They exist for a window of three statements
         * at the end of compile_driver, and now that an allocation failure in
         * that window is a diagnosed refusal rather than an abort, the window
         * is reachable and the second take would otherwise strand the first. */
        free(cx->job->out_c);
        free(cx->job->out_h);
        free(cx->job->out_ir);
        /* [COMPOUND] the shell and its part texts are the arena's (the
         * texts stored into its holds, pcrec_arena_hold, [K155]), freed
         * below with any scope a refusal left open. */
        free(cx->job);
        cx->job = NULL;
    }
    pcrec_arena_free(&cx->arena);
}

/* Is this attempt a ONE-PASS RUN, one the compile may answer by running again
 * without the one-pass search? Its pattern moved to that search
 * (`pcrec_scan_moved`), or the test lever `--harness=first-run-over` says so of
 * every compile's first run. Asked where the answer is used: "moved" is known
 * from the fork on, and forecast only while the first NFA is built. */
static bool run_is_one_pass(const Ctx *cx)
{
    return !cx->one_pass_denied &&
           (pcrec_scan_moved(cx) ||
            pcrec_harness_lever_on(cx->emit_in ? cx->emit_in->harness : NULL,
                                   LEVER_FIRST_RUN_OVER));
}

/* Is this a one-pass run whose match-here entries the anchored machine serves?
 * On a split that machine is the search's own (its tie, its landmark walk) and
 * the VM finishes a match-here, so its loss costs a match-here nothing. */
static bool lost_match_here_matters(const Ctx *cx)
{
    return run_is_one_pass(cx) && cx->job->fit.chosen == ENGM_DFA;
}

/* [ENG-ABS] THE OPTIONAL MATCH-HERE MACHINE (docs/design/anchored_match_
 * unwrapped.md §2, §5.2).
 *
 * A DFA artifact's `<prefix>_match` promises a match at exactly `ctx->pos`.
 * It used to reach that by running the UNANCHORED search and rejecting any
 * match whose start is not `ctx->pos` — correct, but it pays a reverse pass
 * whose only job is to recover a start the caller already gave, and a failing
 * probe can skim the rest of the subject. This machine is the answer: the SAME
 * subset construction over the SAME NFA, rooted at `nfa.anch_start` — the
 * pattern's own first state, which `pcrec_nfa_wrap_unanchored` deliberately leaves
 * addressable — so it is the forward machine WITHOUT the start-anywhere
 * self-loop, and running it from `ctx->pos` needs no reverse pass at all.
 *
 * FOUR THINGS ABOUT ITS PLACEMENT, each load-bearing:
 *
 * 1. IT IS BUILT LAST. `PCREC_MAX_SUBSET_ELEMS` is a per-COMPILE budget, so an
 *    optional machine built FIRST could push a MANDATORY one over it and
 *    refuse a pattern that compiles today. Built last, it cannot.
 * 2. IT IS OPTIONAL, so its overflow at any cap DECLINES to its build's frame
 *    instead of `pcrec_ctx_fail`ing (src/ir/dfa.c `dfa_decline`). An overflow here is a SELECTION OUTCOME —
 *    `<prefix>_match` keeps the search-and-filter form, stamped — never a
 *    diagnostic.
 * 3. ITS OVERFLOW WRITES NO OVERFLOW RECORD. `Ctx.dfa_overflowed` means
 *    "the DFA ENGINE cannot compile this pattern", which is FALSE when only
 *    this machine overflowed, so `decline_arrival` (src/ir/dfa.c; `dfa_decline` and the NFA
 *    cap's `pcrec_nfa_cap_decline` both end there) writes it on
 *    the MANDATORY arm only (r160 F-1; until then this caller saved and
 *    restored it by hand). `subset_elems` is deliberately NOT restored — the
 *    memory really was spent.
 * 4. THE FLAG IS READ HERE AS WELL AS AT THE EMITTER'S CANDIDATE, and the two
 *    are not two decisions. The emitter's `deny` field on the `unwrapped`
 *    candidate is the ONE decision point (D82); this gate only avoids paying
 *    for a machine that decision has already discarded, and it can only ever
 *    agree with it, because not building leaves `anchored_ok` false and
 *    `anchored_ok` false makes that same candidate inapplicable.
 *
 * NOT BUILT FOR A VM HYBRID. A hybrid inlines this file's DFA as a PREFILTER;
 * its `<prefix>_match` is the VM's own anchored body and has never had the
 * skim this machine removes. `fit.chosen == ENGM_DFA` is the predicate for
 * "the DFA emitter writes this artifact's `_match`". A SPLIT (the DFA finishes
 * the search, the VM the match-here) builds it for the search's own finishes.
 *
 * [K53-SELRETRY] A FIFTH THING, AND IT IS THE ONE §5.2's PROMISE WAS MISSING.
 * The drop-ladder rung (`Ctx.size_drop_rung`, internal.h) is read on the same
 * line as the deny flag and for the same reason: an attempt the driver is
 * making BECAUSE the emitted-bytes cap already refused this artifact once must
 * not pay for the optional machine again. It reads exactly like the flag here
 * — not building leaves `anchored_ok` false, which makes the emitter's axis-G
 * `unwrapped` candidate inapplicable — so the retry needs no second decision
 * point in the emitter and D82's single-decision-point rule is untouched. */
static void build_anchored_dfa(Ctx *cx)
{
    /* [OPT-REVEND] L0 the path derivation's NEEDS half: build A iff a FINISH
     * row on this compile's finisher route declares it (today `verify-at` on
     * the DFA route alone, so this is `fit.chosen == ENGM_DFA` on the
     * ENG_UNANCH branch it is called from). The deny below is the one reader
     * of the anchored-DFA denial: it removes the build, and `verify-at` is
     * available exactly where the machine was built. */
    if (!pcrec_cand_finish_needs(cx, CAND_MA)) return;
    if (pcrec_cx_xhas(cx, PCREC_XKEY(ANCHORED_DFA))) return;
    /* [OPT-REVEND] L2 (LR-S12): the drop row FIRED, not the ladder's ordinal
     * passing it (the row declines where dropping grows the member set). */
    if (cx->anchored_dropped) return;

    /* `PCREC_ANCHORED_MAX_STATES` is the anchored machine's own state
     * ceiling, LOWER than the mandatory pair's `PCREC_MAX_DFA_STATES_TABLE`
     * (its derivation: src/core/limits.h [ENG-ABS]); past it this optional
     * machine is not built and the pattern runs without it. It also bounds
     * the `cover` route's exact stretch (docs/design/kit_notes/cover_cap.md §3.1).
     * tests/codegen/run_anchored_match.sh lowers it to drive the overflow
     * arm. */
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, &cx->job->nfa, &cx->job->adfa,
                        cx->job->nfa.anch_start);

    /* A one-pass run whose artifact cannot be held ends here: without this
     * machine it would answer a match-here by a search (`FIT_OP_HELD`). The
     * message is never read, the run being no answer. */
    if (cx->job->adfa.overflowed && lost_match_here_matters(cx) && !cx->may_hold)
        pcrec_ctx_fail(cx, 0, "the one-pass search has no match-here machine");
    if (cx->job->adfa.overflowed) return;   /* stays `anchored_ok == false` */
    /* [OPT-5], the third machine. [ENG-ABS]'s anchored MATCH-HERE form has no
     * candidate-start prefilter at all — `anch_start` builds its `UnanchStart`
     * with `kind = DFA_PF_NONE` unconditionally, because a prefilter CHOOSES
     * WHERE THE SCAN BEGINS and that is wrong for a match-here — so nothing
     * can reseed its state variable and precondition (8) has no hazard to
     * guard. The predicate answers that through the same axis-B walk. A
     * match-here walks forward and stops at `n`, so its END view is an exit
     * ([OPT-VEDGE]'s `end_is_exit`). */
    pcrec_scanedge_dfa(cx, &cx->job->adfa,
                       pcrec_dfa_scan_state_written(cx, &cx->job->adfa), true);
    cx->job->anchored_ok = true;
}

/* [FINDALL-NEXT] I1 THE ITERATOR'S RETRY MACHINE (findall_iter.md §3.3,
 * Job.nedfa): where a DFA artifact can report an empty span, `<prefix>_next`
 * answers PCRE2's global iteration, whose NOTEMPTY_ATSTART retry is an
 * anchored attempt at the empty match's position that rejects the empty
 * match there. A DFA has no guard to reject it with, so the retry is its own
 * machine: the anchored construction over the PLAIN forward NFA (built before
 * any lowered set is swapped in), rooted at `nfa.anch_start`, with the
 * notempty start root. MANDATORY and built BEFORE the optional anchored
 * machine (`build_anchored_dfa`'s rule 1: an optional machine built first
 * could push this one over the subset budget). Built where the retry table's
 * winner needs it (`pcrec_iter_retry_of`): not where no `<prefix>_next` is
 * exported or no empty span is ever reported. */
static void build_notempty_dfa(Ctx *cx)
{
    if (!(pcrec_iter_retry_of(cx)->needs & PCREC_ITER_NEEDS_NEDFA)) return;
    cx->job->nedfa.notempty = true;
    pcrec_build_min_dfa(cx, &pcrec_bs_retry, &cx->job->nfa, &cx->job->nedfa,
                        cx->job->nfa.anch_start);
    /* [UCP] U3 no scan edge on an island machine (hazard H2) */
    if (!cx->job->nedfa.island)
        pcrec_scanedge_dfa(cx, &cx->job->nedfa,
                           pcrec_dfa_scan_state_written(cx, &cx->job->nedfa), true);
}

/* D164 B3 ONE OPTIONAL MACHINE of the `tagged` form, built from `nfa` (its
 * scan-edge pass is the caller's, once the machine is the Job's: K261).
 * Returns false where it overflowed, or
 * where `nfa` erases a bit `accepted` lacks (U2e-2 R5, untouched then): the
 * caller then keeps today's machines (§R.5, a decline, never a refusal). An
 * optional overflow writes no overflow RECORD (`build_anchored_dfa`'s rule
 * 3): only this machine overflowed, not the DFA engine. */
static bool revend_build_one(Ctx *cx, const PcrecBuildSite *site, Nfa *nfa,
                             Dfa *d, int root, unsigned accepted)
{
    /* [CHECKERS] U2e-2 R5 (checkers.md (g)(2), r167 D2 RULED): the ONE home
     * of "this optional build is LESS EXACT than what it replaces": an
     * erasure (`Nfa.erased` bits) its caller does not already accept
     * declines, TESTED FIRST (never built and thrown away) */
    if (nfa->erased & ~accepted) return false;
    pcrec_build_min_dfa(cx, site, nfa, d, root);
    return !d->overflowed;
}

/* D164 B3 THE LOWERED MACHINES (docs/design/endmark.md §R.2): the forward,
 * reverse and (where today's was built) anchored machines over the NFA with
 * the end mark's tails lowered to `T` and each thread's mark distance as
 * state (a tails record, `pcrec_nfa_mark_distances`), all OPTIONAL
 * (§R.5), into the Job's `x*` set; then the tie fact off the tagged reverse
 * machine (§R.1.2: some view its walk can read holds two or more distances)
 * and, where it holds, `mark_prio` off the unpruned anchored machine
 * (§R.1.4). Writes `revend_built`/`revend_fit`/`revend_tie` and `mark_prio`.
 * The subset budget is restored afterwards: optional builds are charged to
 * their own caps, never to the engine-selection budget. */
static void revend_build_marked(Ctx *cx, Ast *root, const EndMark *em)
{
    Job *job = cx->job;
    long long subset_before = cx->subset_elems;
    /* checkers.md §3.1: the rev-end marked machines are OPTIONAL, so ERASE;
     * on a product artifact (an exact lowering beside them) the erasure
     * conjunct in `revend_build_one` declines them: since u2e2b6 (r174
     * GENERAL-4) rev-end admits a lookbehind product, so it is the guard. */
    NfaLower lo = { em->tail, em->ntails, em->body, NFA_LOOK_ERASE, false,
                    job->nfa.lower.present, NULL };
    int ld;

    job->revend_built = true;
    job->revend_fit = false;
    pcrec_build_nfa(cx, root, &job->xnfa, false, false, &lo, true);
    ld = pcrec_nfa_mark_distances(cx, &job->xnfa, 7);
    if (ld < 0) goto out;
    pcrec_nfa_wrap_unanchored(cx, &job->xnfa, PCREC_WRAP_GATE_COMPILE);
    pcrec_build_nfa(cx, root, &job->xrnfa, true, false, &lo, true);
    if (pcrec_nfa_mark_distances(cx, &job->xrnfa, 7) < 0) goto out;
    /* each accepts the erasure of the machine it would replace */
    if (!revend_build_one(cx, &pcrec_bs_revend_forward, &job->xnfa, &job->xdfa,
                          job->xnfa.start, job->nfa.erased)) goto out;
    if (!revend_build_one(cx, &pcrec_bs_revend_reverse, &job->xrnfa, &job->xrdfa,
                          job->xrnfa.start, job->rnfa.erased)) goto out;
    if (job->anchored_ok &&
        !revend_build_one(cx, &pcrec_bs_revend_match_here, &job->xnfa, &job->xadfa,
                          job->xnfa.anch_start, job->nfa.erased)) goto out;
    job->revend_fit = true;
    job->revend_tie = job->xrdfa.facts.ties;
    if (job->revend_tie) {
        /* `mark_prio`: the probe's build is unpruned and never minimized, so
         * every pre-set's END closure is seen; an overflow answers
         * state-dependent, the side on which FINISH runs. */
        job->xprio.prio_probe = true;
        pcrec_build_dfa(cx, &job->xnfa, &job->xprio, false, false,
                        PCREC_MARK_PRIO_MAX_STATES,
                        (int)pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_TABLE_ENTRIES)),
                        job->xnfa.anch_start, true);
        unsigned seen = job->xprio.prio_seen;
        /* The tie fact says two distances accept at some start of some text
         * (a RUN fact, K261): a complete probe that saw no END closure
         * holding two is two constructions disagreeing about one language,
         * never a fact to act on. */
        if (!job->xprio.overflowed && seen == 0)
            pcrec_ctx_fail(cx, 0, "internal error: mark_prio found no tie on a "
                           "machine the tie fact says ties (endmark.md R.1.4)");
        if (job->xprio.overflowed || (seen & (seen - 1))) job->mark_prio = MP_STATE;
        else if (seen == 0) job->mark_prio = MP_NONE;
        else {
            job->mark_prio = MP_CONST;
            job->mark_prio_c = __builtin_ctz(seen);
        }
    }
out:
    (void)ld;
    cx->subset_elems = subset_before;
}

/* [LANDWALK] THE LANDMARK MACHINE ML (rev 2 §Mechanism): the reverse
 * machine of the cut P·L the admission chose (`PcrecLmwalk.pl`), built where
 * every PRE row holds (`pcrec_lmwalk_admits`, whose first test is the row's
 * deny) AFTER the forward, reverse and anchored machines are final, so ML
 * can never push a mandatory machine or A over a budget
 * (`build_anchored_dfa`'s rule 1). OPTIONAL like the lowered set: its own
 * cap, no overflow record (`revend_build_one`), the subset budget restored
 * here, an overflow the POST row `machine`'s decline.
 * `lm_built` is the one fact the row's predicate reads of it. */
static void lmwalk_build(Ctx *cx, Ast *root)
{
    Job *job = cx->job;
    long long subset_before = cx->subset_elems;
    job->lm_built = false;
    if (!pcrec_lmwalk_admits(cx, root)) return;
    /* checkers.md §3.1/§3.10: optional, DECLINED through `erased`, so ERASE. */
    NfaLower lo = pcrec_nfa_lower_erase;
    lo.present = job->nfa.lower.present;
    pcrec_build_nfa(cx, pcrec_lmwalk(cx)->pl, &job->lmnfa, true, false, &lo, true);
    /* the landmark decides an answer and replaces no erased machine: it
     * accepts no erasure (0) */
    if (revend_build_one(cx, &pcrec_bs_landmark, &job->lmnfa, &job->lmdfa,
                         job->lmnfa.start, 0)) {
        pcrec_scanedge_dfa(cx, &job->lmdfa,
                           pcrec_dfa_scan_state_written(cx, &job->lmdfa), false);
        job->lm_built = true;
    }
    cx->subset_elems = subset_before;
}

/* D164 B3 THE `rev-end` WALK's FORM (docs/design/endmark.md §R.1, §R.2.1),
 * decided once the forward, reverse and anchored machines exist. `nl_last` is
 * read off TODAY's reverse machine and the first-match table
 * (`pcrec_revend_form`, src/gen/emit_dfa.c) is walked; where it reaches the
 * rows that need the lowered machines (the fallback), they are built and the
 * table walked again. On `tagged` the lowered set replaces today's in the Job
 * (one lowering per artifact, D164 add. 4); on any decline today's stay.
 *
 * The lowered set's scan-edge pass runs AFTER the swap (K261): its question
 * whether the scan writes a start state mid-run (`pcrec_dfa_scan_state_written`)
 * is about the Job's forward machine and knows it by its place in the Job, so
 * a marked machine asked before the swap was answered "no scan reads it" and
 * could carry an edge on a state the prefilter's reseed writes. */
static void revend_choose_form(Ctx *cx, Ast *root)
{
    Job *job = cx->job;
    const EndMark *em = pcrec_fact_end_mark(cx);
    job->revend_tail = em->body;
    job->revend_tail_byte = em->body && em->width == 1 && em->byte >= 0 && em->byte < 0x80
                          ? em->byte : -1;
    job->revend_maxd = em->body ? em->width : 0;
    job->revend_nl_last = pcrec_revend_nl_last(cx);
    job->revend_form = pcrec_revend_form(cx);
    if (job->revend_form != RF_OVERFLOW) return;
    if (em->body && em->complete && em->width > 0 && em->width <= 7 &&
        !cx->end_mark_dropped && !pcrec_scan_says(cx, SCAN_ASK_END_MARKS))
        revend_build_marked(cx, root, em);
    job->revend_form = pcrec_revend_form(cx);
    if (job->revend_form != RF_TAGGED) return;
    Nfa tn;
    Dfa td;
    tn = job->nfa;  job->nfa  = job->xnfa;  job->xnfa  = tn;
    tn = job->rnfa; job->rnfa = job->xrnfa; job->xrnfa = tn;
    td = job->dfa;  job->dfa  = job->xdfa;  job->xdfa  = td;
    td = job->rdfa; job->rdfa = job->xrdfa; job->xrdfa = td;
    if (job->anchored_ok) { td = job->adfa; job->adfa = job->xadfa; job->xadfa = td; }
    pcrec_scanedge_dfa(cx, &job->dfa, pcrec_dfa_scan_state_written(cx, &job->dfa), true);
    pcrec_scanedge_dfa(cx, &job->rdfa, pcrec_dfa_scan_state_written(cx, &job->rdfa), false);
    if (job->anchored_ok)
        pcrec_scanedge_dfa(cx, &job->adfa, pcrec_dfa_scan_state_written(cx, &job->adfa), true);
}

/* [M4.5c] ONE driver, two callers. `pcrec_compile` and DD-8's `pcrec_emit_ir`
 * differ only in whether the VM emitter also renders its program listing, and
 * that difference is a single bool — so they share this function rather than
 * forking a second pipeline. The fork is the thing to avoid on principle
 * (M2.12's `$`-engine fork is this project's standing example) and here it
 * would also break engine_m4.md S10's constraint at the pipeline level: a
 * listing produced by a second driver would describe a compile that never
 * happened.
 *
 * `ir_out`, when non-NULL, receives the malloc'd listing and turns the listing
 * on; the caller owns it.
 *
 * [SEL-1] (2026-08-28) THE ONE-SHOT RETRY. `auto`'s DFA-cap-overflow contract
 * (plan row [SEL-1]): under `--engine=auto`, a DFA build that overflows a cap
 * is a SELECTION OUTCOME rather than a refusal — the compile falls back to
 * the VM, and an auto-selected prefilter whose DFA overflows is dropped.
 * `--engine=dfa` and `-fprefilter` stay do-or-die with today's diagnostic.
 *
 * There is exactly one FAIL recovery point per compile — the `setjmp` below
 * (its FAIL frame, src/core/frame.c; the one other landing, an OPTIONAL DFA
 * build's DECLINE frame, receives only that machine's declines, never a
 * refusal, and an optional overflow is no selection input: checkers.md
 * §3.11, D109 addendum 2026-12-03) — so feeding a MANDATORY DFA build's own
 * result back into selection means running
 * the WHOLE pipeline again with one more input bit (`Ctx.dfa_disabled`) set,
 * not wrapping the DFA build in a second recovery point local to this
 * function (no try/catch-shaped clause at the `pcrec_ctx_fail` site, no second
 * selector — src/opt/select_engine.c's existing fixpoint consumes the
 * result as an ordinary rung, exactly as it already consumes `forces_
 * captures`/`forces_registry`). `COMPILE_MAX_ATTEMPTS` bounds the loop from
 * day one, though nothing should reach it: `dfa_disabled` is consumed
 * on the retry's FIRST pass through selection (it forces `ENGM_VM` and
 * drops the prefilter together, in one step — see select_engine.c's
 * `forces_dfa_overflow` and its prefilter-derivation comment), so there is
 * nothing left for a third attempt to discover. */
/* [ART-SIZE] THE UNROLL LADDER (D84; docs/design/artifact_size_term.md §3.3).
 *
 * The DEFAULT attempt already runs at K = PCREC_DEFAULT_UNROLL_K (8), so its
 * figures are the ladder's K=8 entry and only the LOWER rungs need attempts of
 * their own. Descending, because the term may only make an artifact smaller
 * than the one today's compiler emits.
 *
 * IT IS EVALUATED, NEVER DESCENDED — and with the ladder at its two ENDPOINTS
 * that distinction is what the set is chosen for rather than a property it
 * needs. Both the node count and the byte count are NON-MONOTONE in K
 * (measured: a 6-deep `{17}` tower emits 16,252,391 bytes at K=8 and
 * 35,511,862 at K=6; K41's first witness has 3,234 nodes at K=4 against 3,248
 * at K=3 — `vm_counter_copies`' mandatory `K + m%K` term is why), so a greedy
 * DESCENT would stop at a local minimum. Evaluating the endpoints cannot.
 *
 * THE INTERIOR RUNGS EARN THEIR PLACE, MEASURED. A ladder of just the two
 * endpoints [8,1] was proposed on the observation that the argmin is an
 * endpoint on all 15 subjects of docs/design/artsize_impl/ksweep.tsv — and
 * that turned out to be a property of fifteen hand-picked subjects rather than
 * of the corpus. `tests/axes/run_ksweep.sh`'s interior-optimum report found
 * three corpus patterns whose argmin is K=2 on its first run
 * (`^(?:(?<g>(?=a)a(?&g)?b)){0}(?&g)$` and two siblings), so dropping [6,4,3,2]
 * would have cost real patterns their best K.
 *
 * That report is the standing CENSUS of whether the interior points earn their
 * cost: the K-sweep gate emits the corpus at several K anyway, so it names any
 * pattern whose argmin is interior, every run, for free.
 *
 * And their cost is bounded at the source rather than by shortening the set:
 * the threshold below gates on CODE bytes, so the ladder runs only where K can
 * act at all — measured at ~0.65 s of marginal compiler time on the worst
 * pattern in the project, against a gcc compile it takes from 55 s to 1 s. */
static const int SIZE_TERM_LADDER[] = { 6, 4, 3, 2, 1 };
enum { SIZE_TERM_LADDER_N = (int)(sizeof SIZE_TERM_LADDER / sizeof SIZE_TERM_LADDER[0]) };

/* [SEL-1] one retry for the DFA-overflow fallback, [ART-SIZE] one attempt per
 * lower ladder rung plus one FINAL attempt that re-emits the chosen K.
 * DERIVED from the ladder rather than hand-typed, so adding a rung cannot
 * silently truncate the search. */
/* [OPT-4] RULING B DOUBLES THE LADDER-BEARING HALF. The size rung restarts
 * the size term from scratch with a smaller prefilter (it must: the collapsed
 * artifact's figures are not the exact one's, and a `K` chosen for the latter
 * is a `K` chosen for an artifact that no longer exists), so the ladder can run
 * TWICE — once for the exact attempt and once after the collapse. `+1` for
 * that rung's own transition. Derived rather than typed, so adding a ladder
 * rung cannot silently truncate the search. */
/* [K53-SELRETRY]/[K59-PREMUL] `+ SDR_MAX` for the optional-contributor drop
 * ladder: one attempt per rung, now TWO (`SDR_NO_ANCHORED`, `SDR_NO_PREMUL`).
 * Both cost ONE and not one-ladder's-worth each, and that is the same
 * exclusivity argument stated as arithmetic for a second rung: rung 1 is
 * offered only to a DFA-engine artifact (`Job.anchored_ok` implies it) and
 * rung 2 is DELIBERATELY SCOPED to the same engine
 * (`compile_driver`'s own `fit.chosen == ENGM_DFA` conjunct, K59), while the
 * size-term ladder runs only for the VM — so NEITHER drop attempt can ever
 * enter it, and neither doubles the ladder-bearing half the way [OPT-4]'s
 * size rung does. Derived from `SDR_MAX` rather than typed, for the reason
 * both paragraphs above give for their own terms — a third rung raises
 * `SDR_MAX` and this formula grows with it automatically. */
/* [PF-DROP] (D135) AND A THIRD LADDER RUN: the prefilter-drop rung restarts
 * the size term for [OPT-4]'s own reason (the artifact it chose `K` for no
 * longer exists), and it can follow the collapse rung on one compile, so the
 * ladder-bearing half is now THREE runs. `SDR_MAX` grew to three with it. */
/* [COMPOUND] `+ 1 + COMP_LEVER_ATTEMPTS`: the `drop-compound` rung's one
 * retry (a compound over a cap ships the plain artifact), and the harness
 * lever's plain re-emission (§A.11), which is no row of the table. A
 * compound's P is a DFA artifact, so neither can meet the size-term ladder. */
enum { COMP_OFF, COMP_WALK, COMP_FORCED };
enum { COMP_LEVER_ATTEMPTS = 1 };
/* D164 B3 a further `+ 1` for `drop-end-mark` (docs/design/endmark.md §R.5), the first
 * size rung: one retry with the `rev-end` walk pinned to today's form, and a
 * SIXTH ladder run (K286): a hybrid's walk is its prefilter's body, so the
 * factor was chosen for an artifact that had the dropped machines. */
/* [REQRUN-VM] `drop-handoff`: one more retry, and a FOURTH ladder run, since
 * it restarts the size term for the prefilter drop's reason and both can fire
 * on one compile. */
/* [LANDWALK] and a further `+ 1` for `drop-landmark-walk`, one retry with the
 * walk's deny OR'd in (it restarts nothing: the walk is a DFA artifact's
 * body, whose size the term never measures). */
/* [RUN-POS-SET] K139 `drop-islands`: one more retry, and a FIFTH ladder run,
 * since dropping a VM program's islands changes the figures the size term
 * chose `K` for. */
/* K177 `decline-dfa-size`: one more retry, the VM attempt after the DFA
 * artifact's own rungs did not fit it (it restarts nothing: the size term
 * never ran on a DFA attempt). */
/* [CHECKERS] U3 step 3 `decline-product`: one more retry, the compile with
 * the lookaround DFA denied (it restarts nothing: a product-bearing attempt
 * is DFA-chosen, and the size term runs only on the VM). */
/* K207 the LATE LADDER: a refusal that no ladder run preceded takes the VM's
 * part of the walk a second time, so up to six more ladder runs and one more
 * attempt for each of the five rows that restart the term (`fit_attempt_bound`). */
/* K288 `PROBE_ATTEMPTS`: the one-pass probe of a refusal (`probe_owed`), which
 * no row of the table asks for. The probe before it takes a ladder's place. */
enum { PROBE_ATTEMPTS = 1 };
/* [ENG-TDFA] U4d `decline-split`: one more attempt, today's artifact after a
 * split that failed or that the size term would answer (it restarts nothing:
 * it is asked before the term's record of the attempt is written). */
enum { COMPILE_MAX_ATTEMPTS = 3 + 6 * (SIZE_TERM_LADDER_N + 1) + 1 + SDR_MAX + 1 + 1 + 1 +
                              COMP_LEVER_ATTEMPTS + 1 + 1 + 1 + 1 + 1 +
                              6 * (SIZE_TERM_LADDER_N + 1) + 5 + PROBE_ATTEMPTS };

/* [ART-SIZE] Which phase an attempt is in. The phases run in a fixed order and
 * compose with [SEL-1]'s retry in ONE stated direction: SEL-1's DFA-overflow
 * retry decides the ENGINE and always resolves first (it is a property of the
 * pattern, not of K); the ladder then runs on whatever engine that produced,
 * and only when it is the VM. A ladder attempt's failure is never the
 * compile's answer. */
/* K207 `ST_PROBE` is no part of the term: one attempt at `K` = 1 after a
 * refusal the ladder was not allowed to answer, whose only product is whether
 * the diagnostic may name `--unroll=1`. It never ships. K288: after a one-pass
 * run there can be a second, with the one-pass search (`probe_owed`). */
typedef enum { ST_DEFAULT = 0, ST_LADDER, ST_FINAL, ST_PROBE } SizeTermPhase;

/* [ART-SIZE] THE LADDER'S DECISION (docs/design/artifact_size_term.md §3.3,
 * §4.4). Entry 0 is the DEFAULT attempt (K = the built-in default); entries
 * 1..n are the lower rungs, `ok[i]` false where that attempt was refused, the
 * default's included. An attempt that was stopped has no sizes, so it is never
 * a candidate; its declared capacity is known (it is decided before the program
 * is written) and stays the floor below.
 *
 * TWO STEPS, AND THE SECOND MUST NOT INHERIT THE FIRST'S VERDICT:
 *
 *  (1) the SELECTION picks `argmin nodes` — exact, no model in it (r40 S4:
 *      an `argmin` over the fitted model is identically `argmin N`, because
 *      the table term and the intercept are constant in K, so the model was
 *      never doing work here) — and keeps it only if it saves at least 25 %
 *      of the default's BYTES. That bar gates a THROUGHPUT preference: K=1
 *      costs 1-3 % on single-level large counts, so a 3 % size win is not
 *      worth taking.
 *
 *  (2) the CAPS then get the WHOLE ladder, bar bypassed. r40 S5: the bar is
 *      in bytes and a cap is a refusal, so a declined bar must never strand a
 *      pattern that some rung would have brought under a cap. Measured on
 *      K41's second witness — byte ratio 0.913 declines the bar despite an
 *      81 % node reduction. When step 2 takes a rung step 1 declined, that is
 *      a `cap-rescue` and the artifact says so. */
/* [ART-SIZE] THE DECLARED-CAPACITY FLOOR (§3.3a). A sentinel means NO BOUND
 * and therefore compares as +infinity: `frame_capacity` -1 is unbounded and
 * `subject_ceiling` 0 is "no ceiling", so a rung that declares a FINITE bound where
 * the default declared none has LOWERED the artifact's capacity and reading
 * either sentinel as zero would invert exactly that comparison. */
static unsigned long long cap_or_inf(long long v)
{
    return v <= 0 ? ULLONG_MAX : (unsigned long long)v;
}

/* Rung `i` may be chosen only if the artifact it produced declares at least as
 * much capacity as the DEFAULT attempt's did, and costs no more per byte: two
 * rungs that both declare 1 still differ in how deep they reach. */
static bool size_term_capacity_holds(const long long *fc, const SubjectReach *sc, int i)
{
    return cap_or_inf(fc[i]) >= cap_or_inf(fc[0]) &&
           cap_or_inf(sc[i].stamp) >= cap_or_inf(sc[0].stamp) &&
           cap_or_inf(sc[i].per_byte) >= cap_or_inf(sc[0].per_byte);
}

/* [ART-SIZE] THE MATERIALITY BAR, in PERCENT of the default K's bytes: a
 * smaller K ships only if it saves at least a quarter of them. [OPT-DIAL]
 * made this a dial cell (`--tune=-2` raises it to 95, `-1` to 85), so the
 * constant moved out of the expression below and into a name; [REVW.4] wave
 * 4 (D106 addendum 3's F2) then moved the DEFAULT itself out of this file
 * and into `PCREC_SIZE_TERM_BAR`, a `src/core/limits.def` row beside the
 * ladder's other parameter `PCREC_SIZE_TERM_THRESHOLD`. `src/core/tune.c`
 * still carries an em-dash sentinel rather than a copy of either. */

/* Does rung `i` beat the standing choice `best` on nodes, the larger K on a
 * tie? `best` is the default until a rung is taken, and a default with no
 * sizes loses to any rung that has them. */
static bool size_term_fewer(const int *k, const bool *ok, const size_t *nodes,
                            int i, int best)
{
    return !ok[best] || nodes[i] < nodes[best] ||
           (nodes[i] == nodes[best] && k[i] > k[best]);
}

static void size_term_choose(const int *k, const bool *ok, const size_t *nodes,
                             const size_t *code, const size_t *total,
                             const long long *fc, const SubjectReach *sc, int n,
                             unsigned long long cap_code,
                             unsigned long long cap_total, int bar,
                             bool rescue_ok,
                             int *out_k, bool *out_rescue, bool *out_capexcl)
{
    *out_rescue = false;
    *out_capexcl = false;

    /* THE CAPACITY FLOOR IS APPLIED FIRST, AND IT IS NOT A PREFERENCE.
     * `K` is answer-identical in the LANGUAGE and not in the DEPTH an
     * artifact reaches: a smaller K raises the per-iteration frame need, so
     * the same default budgets carry a shorter subject (MEASURED:
     * `^(a(?1)?b)$` stamps `subject_ceiling` 512 at the default K and 341 at
     * K=1). A compiler-chosen K that turns a MATCH into a frames give-up is
     * an answer change no flag asked for, and "fail and document" does not
     * cover it — so such a rung is not a candidate at all, in step 1 OR in
     * the cap rescue below. An explicit `--unroll=K` may still lower it;
     * that is the caller's own choice and `docs/spec/limits.md` says so. */
    /* WHICH rung the term WANTED, ignoring the floor. `*out_capexcl` says the
     * floor was the BINDING reason for a decline — that the argmin the term
     * would otherwise have taken is exactly the rung the floor removed — and
     * not merely that some rung somewhere was excluded. Without that
     * distinction the stamp would read `capacity-declined` on a pattern the
     * materiality BAR declined, which is a different fact with a different
     * remedy. */
    int best_free = 0;
    for (int i = 1; i < n; i++)
        if (ok[i] && size_term_fewer(k, ok, nodes, i, best_free)) best_free = i;
    *out_capexcl = best_free != 0 && !size_term_capacity_holds(fc, sc, best_free);

    int best = 0;
    for (int i = 1; i < n; i++)
        if (ok[i] && size_term_capacity_holds(fc, sc, i) &&
            size_term_fewer(k, ok, nodes, i, best))
            best = i;
    /* the materiality bar, in bytes, against the default; a stopped default
     * cannot ship, so there is nothing to weigh a rung against */
    int sel = 0;
    if (best != 0 && (!ok[0] || total[best] * 100 <= total[0] * (size_t)bar)) sel = best;

    if (ok[sel] && code[sel] <= cap_code && total[sel] <= cap_total) { *out_k = k[sel]; return; }

    /* step 2: the caps get the whole ladder. Prefer the LARGEST K that fits,
     * so a rescue gives up as little throughput as it can. The capacity floor
     * still applies: a rescue that silently shortens the subject the artifact
     * can carry trades one refusal for a wrong answer, which is the worse of
     * the two. If nothing capacity-preserving fits, the pattern refuses at the
     * cap and the diagnostic says so. */
    /* ASCENDING INDEX IS DESCENDING K, and that is the whole bug this loop
     * once had (r42 critic-sem S2). `k[]` is [default(8), 6, 4, 3, 2, 1]:
     * index 0 is the LARGEST K, index n-1 the smallest. Walking i from n-1
     * down to 0 therefore took the SMALLEST fitting K while this comment
     * claimed the largest — measured on §5's witness under the 30,000-byte
     * reference cap, the rescue chose K=1 (25,271 B) where K=3 (28,907) and
     * K=2 (27,711) both fit, giving up throughput the cap never asked for. */
    /* [PF-DROP] `rescue_ok` is `fit_rungs[]`' own verdict on this row
     * (`unroll-rescue`); false skips the rescue and the cap refuses. */
    for (int i = 0; rescue_ok && i < n; i++) {
        if (!ok[i] || !size_term_capacity_holds(fc, sc, i)) continue;
        if (code[i] <= cap_code && total[i] <= cap_total) {
            *out_k = k[i];
            *out_rescue = (i != sel);
            return;
        }
    }
    /* Nothing fits. Re-emit the DEFAULT so the refusal quotes the figures the
     * caller's own options produce, not the last rung the ladder happened to
     * try (r40 R3's condition: a trial's numbers are never the answer). */
    *out_k = k[0];
}

/* Appends one formatted line to what a run says of its artifact (`*to`, NULL:
 * nothing yet). Where no memory is left the line is printed at once: said
 * early, perhaps of an artifact that does not ship, but not lost. */
__attribute__((format(printf, 2, 3)))
static void says_add(char **to, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    const int n = vsnprintf(NULL, 0, fmt, ap);
    va_end(ap);
    const size_t had = *to ? strlen(*to) : 0;
    char *p = n < 0 ? NULL : realloc(*to, had + (size_t)n + 1);
    va_start(ap, fmt);
    if (p) {
        vsnprintf(p + had, (size_t)n + 1, fmt, ap);
        *to = p;
    } else {
        vfprintf(stderr, fmt, ap);
    }
    va_end(ap);
}

/* [K53-SELRETRY]/[K59-PREMUL] THE DROP LADDER'S VERBOSE NOTE (Frank's
 * addendum, 2026-09-17): EVERY rung firing — the pre-existing anchored rung
 * too, which shipped with the opposite ruling ("no stderr note", K53's own
 * report §2) — now says so, loudly and non-fatally, naming what was
 * dropped, the cost direction in one honest clause, and the caller's
 * recourse. ONE HELPER for both rungs rather than two copies: the SHAPE is
 * identical (what/cost/recourse) and only the two clauses differ, which is
 * exactly what a shared emission point is for. Printed only for a rung that
 * ACTUALLY FIRED on this compile (its bit in the fired record `fit_fired`,
 * not `size_drop_rung`'s ordinal — see that declaration's comment for why the
 * ordinal alone cannot tell "fired" from "never applicable"), at the same
 * placement rule the `WARN_EMIT_BYTES`/`[LIM-2]` N1 notes already use: past
 * the recovery point, on the attempt that is about to succeed, never on a
 * trial the driver discarded. */
static void size_drop_note(char **says, const char *what, const char *cost)
{
    says_add(says,
            "pcrec: note: the emitted-size cap forced a smaller artifact: "
            "dropped %s -- %s. Raise --max-emit-bytes/--max-emit-code-bytes "
            "to keep the faster form, or accept the fit.\n",
            what, cost);
}

/* A compound's parts are thrown away, by the walk or with the attempt: what
 * they said goes with them (an attempt's own notes come last, so nothing else
 * is in `says` yet). On a pattern that moved to the one-pass search; elsewhere
 * such a warning is printed, as it was before the messages were collected. */
static void parts_unsay(Ctx *cx)
{
    if (!pcrec_scan_moved(cx)) return;
    free(*cx->says);
    *cx->says = NULL;
}

/* [PF-DROP] (D135) THE SIZE-CAP LADDER AS ONE FIRST-MATCH TABLE: which rung
 * the driver takes when an emitted-size cap has just refused an attempt.
 * Rows are tried in order; a row whose deny bit the caller set, or a
 * DEGRADING row under `PCREC_SIZE_CAP_REFUSE`, is transparent; the first row
 * that applies is taken, and the last row always applies and refuses.
 *
 * THE ORDER IS BY MEASURED RUN-TIME COST, cheapest first
 * (docs/dev/lanes/pfdrop_report.md §2): a smaller K ~1.03-1.06x, the count
 * collapse ~1.03x (its superset filter still dismisses most starts), the
 * anchored machine costs `_match` its reverse pass, the premultiplied table
 * ~1.05-1.27x of the scan, and dropping the VM hybrid's prefilter up to ~4x
 * (on its witness, where matches are sparse). Engine scope
 * makes most pairs disjoint (the collapse and the prefilter drop need a VM
 * hybrid, the anchored and premul drops a DFA artifact), so the order binds
 * only within one engine.
 *
 * `degrading` IS THE CLASSIFICATION D135 asks for, one column, and
 * `fit_rung_denied` is the ONE predicate `--size-cap=refuse` acts through —
 * no rung tests the switch itself. Every rung today measures slower, so
 * every rung is degrading; the column exists so that a rung which costs no
 * speed is allowed under the switch by saying so here. The unroll rescue is
 * a row too, though its choice is made inside `size_term_choose` rather than
 * by this walk (`applies` NULL). */
typedef struct {
    Ctx          *cx;               /* the attempt that just failed (not const:
                                     * a row may ask a pattern fact, and an
                                     * ask marks it used on that attempt) */
    uint64_t      flags;            /* the options it ran under */
    PcrecXSet     xdeny;            /* [FLAG-DEMOTE] and its internal keys */
    unsigned char collapse_reason;  /* the retry state it ran under */
    unsigned char size_drop_rung;
    bool          dfa_disabled;
    bool          dial_spent;       /* K278 every `--tune` position was refused
                                     * (`CompileRun.dial_spent`) */
    SizeTermPhase st_phase;         /* [DEC-FALLBACK] row 1's `applies` reads it */
    bool          comp_assembled;   /* [COMPOUND] the refused text is a compound */
} FitSel;

typedef enum {
    FIT_PROPAGATE, FIT_TERM_NEXT, FIT_SEL1_COLLAPSE, FIT_SEL1_DROP,
    FIT_DROP_COMPOUND, FIT_UNROLL_RESCUE, FIT_COLLAPSE, FIT_DROP_ANCHORED,
    FIT_DROP_PREMUL, FIT_DROP_PREFILTER, FIT_REFUSE, FIT_DROP_END_MARK, FIT_DROP_HANDOFF,
    FIT_DROP_LANDMARK_WALK, FIT_DROP_ISLANDS, FIT_DECLINE_DFA, FIT_DECLINE_PRODUCT,
    FIT_DECLINE_SPLIT
} FitAct;

/* [DEC-FALLBACK] B2 THE TABLE BECOMES THE WHOLE LADDER (docs/design/
 * dec_fallback.md §1.1-§1.3): every arrival at `compile_driver`'s recovery
 * point, not only a size-cap refusal, takes a row of this table, and each row
 * states as DATA the state it writes and the stamp tokens it attributes.
 *
 * AN ARRIVAL'S LABELS are the flags the failing attempt left (§1.1); a row is
 * asked only on the labels in its `on` mask, and an arrival that set none is
 * `other`. B2 added the columns and the five arrival rows ahead of the size
 * rows; B3 made `fit_walk` the recovery point's one dispatch (the five tests
 * it replaced were held equal to it by B2's both-derivations oracle) and the
 * `sets` cell the one writer of the state a retry starts from.
 *
 * EVERY ENUMERATED CELL'S 0 IS `UNSTATED`, so a cell left out of a row's
 * initializer is visible to `fit_tables_selfcheck` rather than silently
 * meaning "keep" or "pass" (memory `pcrec-no-silent-defaults`). */
enum {
    FIT_L_SIZE     = 1u << 0,   /* an emitted-size cap refused the artifact */
    FIT_L_OVERFLOW = 1u << 1,   /* a DFA state, context or work cap declined a machine */
    FIT_L_NOMEM    = 1u << 2,   /* a genuine allocation failure (K60) */
    FIT_L_INTERNAL = 1u << 3,   /* an internal error: ours, not the pattern's */
    FIT_L_UNREAD   = 1u << 4,   /* a file that could not be read (K234) */
    FIT_L_OTHER    = 1u << 5,   /* none of the five: a refusal no rung rescues */
    FIT_L_BROKEN   = FIT_L_NOMEM | FIT_L_INTERNAL | FIT_L_UNREAD,   /* no verdict on the pattern: no rung, no ladder and no probe may answer it */
    FIT_L_ALL      = (1u << 6) - 1u
};

/* `sets`' state cells: KEEP, or the value the row writes. */
typedef enum { FIT_DD_UNSTATED, FIT_DD_KEEP, FIT_DD_SET } FitDdCell;
typedef enum {
    FIT_CR_UNSTATED, FIT_CR_KEEP, FIT_CR_TO_NONE, FIT_CR_TO_SEL1, FIT_CR_TO_SIZECAP
} FitCrCell;
typedef enum {
    FIT_SDR_UNSTATED, FIT_SDR_KEEP, FIT_SDR_TO_ANCHORED, FIT_SDR_TO_PREMUL,
    FIT_SDR_TO_PREFILTER
} FitSdrCell;
/* [COMPOUND] the attempt-level compound state (§A.8): KEEP, or OFF. */
typedef enum { FIT_COMP_UNSTATED, FIT_COMP_KEEP, FIT_COMP_OFF } FitCompCell;
/* `carry`: the failed attempt's figures a row copies forward, because
 * `job_cleanup` frees the attempt that measured them. */
enum { FIT_CARRY_OVW = 1u << 0, FIT_CARRY_SIZECAP = 1u << 1,
       FIT_CARRY_SIZEWHY = 1u << 2,
       FIT_CARRY_LOOKWHY = 1u << 3 };   /* [CHECKERS] U3 the declined lookaround DFA's WHY */

/* The cross-attempt state a row writes when it fires (§1.3), every field a
 * cell: `dfa_disabled`, `collapse_reason`, `size_drop_rung`, the flag bits OR'd
 * into the options, the carried figures, the FIRST-overflow latch of
 * `dfa_was_engine`/`budget_fallback`; and `restart`, no write: EVERY row
 * that retries starts the size term over (`compile_driver`), and this cell says
 * that the row can be taken after a ladder run, so that one more run can follow
 * (`fit_attempt_bound`; the trace build holds it where a FINAL attempt fails). */
typedef struct {
    FitDdCell  dd;
    FitCrCell  cr;
    FitSdrCell sdr;
    uint64_t   flags_or;
    unsigned   carry;       /* FIT_CARRY_* */
    bool       latch;
    bool       restart;     /* another ladder run can follow this row */
    FitCompCell comp;       /* [COMPOUND] the compound state the retry runs under */
    /* [FLAG-DEMOTE] the internal keys a row adds to the attempt's set (map
     * 1.3 item 3). The LAST cell, so a row that writes none leaves it out
     * and no earlier cell moves (rev 2.1 G1: a cell retyped mid-row would
     * re-home every later cell by brace elision). Applied with `flags_or`
     * by the one `pcrec_deny_write_apply`. */
    PcrecXSet  xdeny_or;
} FitSets;

/* `fof`: inside `--size-cap=refuse`'s reach (§1.2). The switch denies a row only
 * when it is degrading AND in the reach; the [SEL-1] rows are degrading and
 * outside it (Q2, KEEP: the switch is a size-cap policy). */
typedef enum { FIT_FOF_UNSTATED, FIT_FOF_OUT, FIT_FOF_IN } FitFof;
/* How often a row may fire on one compile (§1.2, asserted in the trace build):
 * `once`, `many` (the trial catch's row), or `final`
 * (the compile ends). */
typedef enum { FIT_REP_UNSTATED, FIT_REP_ONCE, FIT_REP_MANY, FIT_REP_FINAL } FitRepeat;
/* What a row does to a compile's FIRST run when that run is a one-pass run
 * (`CompileRun`): the run goes on; it goes on only where its caller can hold
 * the artifact (the row costs the match-here machine and not the search); or
 * it ends, and the whole compile runs again without the one-pass search. */
typedef enum { FIT_OP_UNSTATED, FIT_OP_GOES_ON, FIT_OP_HELD, FIT_OP_ENDS } FitOnePass;
/* The stderr note a row prints when it fired (`what`/`cost`; `what` NULL: none). */
typedef struct { const char *what, *cost; } FitNote;

typedef struct {
    const char *name;
    uint64_t    deny;        /* the rung's own caller deny bit, or 0 */
    bool        degrading;   /* costs run time to make the artifact fit */
    bool      (*applies)(const FitSel *s);   /* NULL: chosen at its own site */
    FitAct      act;
    unsigned    on;          /* FIT_L_*: the arrival labels the row is asked on */
    FitFof      fof;
    FitSets     sets;
    FitCells    cells;       /* the token payload readers see (core/internal.h) */
    const char *ukw;         /* the `UNROLL_K_WHY` token it contributes, or NULL */
    FitNote     note;
    int         retries;     /* attempts the row adds when it fires (§1.8) */
    FitRepeat   repeat;
    FitOnePass  ends_one_pass;
    FbList      axlist[3];   /* the `--list-axes` cells this row carries (B6) */
} FitRung;

/* [PF-DROP] (D135) THE SIZE-CAP LADDER. Every rung below is a row
 * of `fit_rungs[]`, which carries the order, each rung's deny bit
 * and its degrading classification; the walk takes the first that
 * applies and is not denied (`--size-cap=refuse` denies every degrading
 * row inside its reach). Every rung restarts the size-term ladder, whose
 * record would otherwise pick a
 * `K` for an artifact that no longer exists. Each rung's reason sits
 * above its `applies` predicate (until B3 it sat beside the rung's case in
 * `compile_driver`'s recovery point, whose cases are now the rows' cells). */
/* [OPT-4] FRANK'S RULING B — THE SIZE RUNG. The exact artifact was
 * refused by an emitted-size cap; before giving up, try ONE more
 * attempt with the prefilter built from the count-collapsed
 * language. This is the whole of the new default: the collapse
 * acts where the caps say the exact artifact cannot ship, and
 * nowhere else.
 *
 * IT IS THE SAME LADDER, not a second recovery point: one more
 * pass of the existing loop around the existing FAIL `setjmp`,
 * labelled at the failure site by `cx.size_cap_refused` exactly as
 * [SEL-1] labels its own with `cx.dfa_overflowed`.
 *
 * OFFERED AT MOST ONCE (`collapse_reason != CR_SIZECAP`), so a
 * pattern whose COLLAPSED artifact is also over the cap refuses
 * after two attempts rather than looping. The size-term ladder's
 * own state is reset with it, because the smaller prefilter
 * changes every figure that ladder chose `K` on and reusing the
 * old record would pick a `K` for an artifact that no longer
 * exists.
 *
 * THE CONJUNCTS (`fit_collapse_applies`) ARE THE GATE'S, RESTATED
 * ONLY TO AVOID A POINTLESS ATTEMPT: no rung for a pattern with
 * nothing to collapse, none for a DFA-engine artifact (a superset
 * would be a miscompile), and none when the caller denied the axis
 * (the row's deny bit) — that caller gets the refusal, which is
 * the only thing `-fno-prefilter-collapse` still buys them under
 * ruling B. */
/* [DEC-COLLAPSE-WASTE] (abi next at landing; docs/design/dec_fallback.md
 * §5.1, critB1's three-way split) WHETHER A COLLAPSE RUNG CAN HELP THIS
 * ATTEMPT, asked by both collapse rungs (rows 2 and 7). Until this row a
 * rung was offered on every attempt its scope admitted, and two of the three
 * classes of attempt it bought could not succeed:
 *   (i)   no collapsible repeat: the collapsed lowering IS the exact one
 *         (T3's `exact`/`no-rep` rows build it), so the rebuilt machine is
 *         the one that just failed, and fails again;
 *   (ii)  nullable but NOT `empty_admits`: T2 keeps the prefilter (its
 *         nullable rows read `empty_admits`) while T3 declines the COLLAPSE
 *         (its `rung` row reads bare `nullable`), so again the exact machine
 *         is rebuilt and fails again.
 * The third class, (iii) `empty_admits`, is [OPT-4.1]'s DESIGNED outcome (T2
 * `nullable-collapsed` declines the prefilter, `declined-nullable`) and is
 * kept. `-fprefilter` keeps every rung it reaches: T3's `rung` row builds the
 * collapse under it whatever the nullability. When the rung is skipped the
 * next row fires on the same arrival (`sel1-drop`, `drop-prefilter`, ...),
 * the row the wasted attempt led to, so every final token holds; what goes
 * is one failed attempt, and with it the byte figure `VM_PREFILTER_WHY`
 * carried from that attempt (the stamp-value mover the row declares). F-B3
 * (a [SEL-1] retry stamping `collapsed-prefilter` beside an uncollapsed
 * prefilter) needs class (i), so it is unreachable from here on.
 *
 * The facts are E1's, sealed before any machine is built, so this reads
 * them on the failed attempt's own record. */
static bool fit_collapse_can_help(const FitSel *s)
{
    Ctx *cx = s->cx;
    if (!cx->job || !(pcrec_fact_kinds(cx) & PF_KIND_COLLAPSIBLE_REP)) return false;
    return pcrec_flags_has(s->flags, PCREC_FORCE_PREFILTER) ||
           !pcrec_fact_nullable(cx) || pcrec_fact_empty_admits(cx);
}

/* [OPT-4] the count-collapsed prefilter: a VM hybrid whose prefilter was
 * built from the exact language (a DFA artifact's language must stay
 * exact), on an attempt the collapse can help. */
static bool fit_collapse_applies(const FitSel *s)
{
    const Job *j = s->cx->job;
    return s->collapse_reason != CR_SIZECAP && size_same_nodes_can_help(s->cx) &&
           j && j->fit.chosen != ENGM_DFA &&
           j->fit.prefilter &&
           !pcrec_scan_says(s->cx, SCAN_ASK_SIZE_RETRY) &&
           fit_collapse_can_help(s);
}

/* [K53-SELRETRY] THE OPTIONAL-CONTRIBUTOR DROP RUNG — the same
 * ladder again, one budget over. K53: the artifact was refused by
 * an emitted-size cap and it CONTAINS a machine whose own design
 * says its cost is never allowed to become a diagnostic
 * (`docs/design/dfa_engine/anchored_match_unwrapped.md` §2/§5.2). Drop it and
 * re-emit; the caller gets an artifact that answers identically
 * and pays [OPT-2]'s reverse pass in `<prefix>_match`, which is
 * strictly better than the refusal it gets today.
 *
 * OFFERED AT MOST ONCE (`size_drop_rung == SDR_NONE` — spelled
 * against rung 1's OWN value now that a second rung exists,
 * [K59-PREMUL]; `< SDR_MAX` would have kept working today only by
 * accident, through `anchored_ok` going false once rung 1 fires,
 * and that coincidence is exactly the kind of coupling a second
 * rung is supposed to break rather than inherit), so a pattern
 * still over the cap with the anchored machine dropped falls
 * through to rung 2 below rather than looping here.
 *
 * `anchored_ok` IS THE CONTRIBUTOR-PRESENT TEST, and it is exact
 * rather than approximate: it is set only when this emitter writes
 * the artifact's `_match` (`fit.chosen == ENGM_DFA`), the axis was
 * not denied, and the machine BUILT — which is precisely the
 * emitter's own axis-G `unwrapped` predicate less its empty-engine
 * conjunct. That conjunct is left out deliberately: an
 * empty-engine artifact is a handful of lines and cannot reach a
 * size cap, so adding it would guard an unreachable case.
 *
 * IT DOES NOT NEED TO BE ORDERED AGAINST [OPT-4]'s SIZE RUNG
 * ABOVE, AND THAT IS DERIVED RATHER THAN OBSERVED. That rung
 * requires `fit.chosen != ENGM_DFA` (a VM hybrid's prefilter);
 * this one requires `anchored_ok`, which implies `fit.chosen ==
 * ENGM_DFA`. The two are mutually exclusive on every pattern, so
 * no attempt can take both and their relative position in this
 * chain is free.
 *
 * [K59-PREMUL] THE SECOND DROPPABLE CONTRIBUTOR HAS ARRIVED, AND
 * IT IS RUNG 2 BELOW RATHER THAN A REORDERING HERE — Frank's
 * ruling (2026-09-17): APPEND. Rung 1 stays exactly as shipped
 * for its own population; rung 2 is tried only when this rung
 * declines (fired already and insufficient, or never applicable
 * to this artifact at all).
 *
 * THE SIZE-TERM LADDER'S STATE IS NOT RESET, unlike [OPT-4]'s rung
 * above, and the reason is the same exclusivity: that ladder runs
 * only for `fit.chosen == ENGM_VM` (`run`'s own conjunct at the
 * measurement below), so an attempt eligible here has never
 * entered it and its record is still the untouched entry state. */
/* D164 B3 `drop-end-mark` (docs/design/endmark.md §R.5): the attempt carried
 * the `tagged` form's lowered machines and the mark was not already dropped.
 * They are no VM nodes, so past the node limit the drop cannot help. */
static bool fit_end_mark_applies(const FitSel *s)
{
    return size_same_nodes_can_help(s->cx) && s->cx->job && s->cx->job->revend_form == RF_TAGGED && !s->cx->end_mark_dropped;
}

/* [LANDWALK] `drop-landmark-walk` (p1build_report.md rev 3 FIX-3): the
 * attempt's body is the landmark walk (ML is a path member), so the drop
 * always shrinks the member set. The retry ORs the walk's deny in, so the
 * gate builds no ML again and the row never re-applies. */
static bool fit_lmwalk_applies(const FitSel *s)
{
    return s->size_drop_rung == SDR_NONE && s->cx->job && s->cx->job->lm_built &&
           pcrec_cand_lmwalk_member(s->cx);
}

/* [RUN-POS-SET] K139 `drop-islands`: the attempt's VM program carries an
 * alternation island. The island's size rule decides from ESTIMATES that can
 * read several times over or under the real program on either side, so the
 * one exact statement of "the island axis never refuses what the chain
 * accepts" is this retry: the artifact the `--harness=no-alt-island` lever's
 * produces. The retry ORs that deny in, so the row never re-applies. */
static bool fit_islands_applies(const FitSel *s)
{
    /* K151: an attempt stopped early never stamped its islands, and they are
     * IN the program that was too large, so the row is asked as if it had
     * some. Where it had none the drop changes nothing, and no row follows
     * this one: at worst one more run of the ladder. */
    /* K207: a replication product is the same with and without islands, so
     * after one the row is asked only where the ladder ran and a smaller `K`
     * may have failed on the islands' bytes. */
    if (s->cx->size_ref.kind == SIZE_REF_PRODUCT && s->st_phase != ST_FINAL) return false;
    if (s->cx->size_stopped)
        return !pcrec_xset_has(s->xdeny, PCREC_XKEY(ALT_ISLAND));
    return s->cx->job && s->cx->job->vm_islands;
}

/* [K53-SELRETRY] the optional anchored machine: `anchored_ok` is exactly
 * "this DFA artifact carries it". */
static bool fit_anchored_applies(const FitSel *s)
{
    /* [OPT-REVEND] L2 (LR-S12): only where the drop SHRINKS the member set
     * (a `rev-end` tie with no anchored machine relocates to the composite,
     * which adds the forward machine); otherwise the ladder goes on to its
     * next rung. */
    return s->size_drop_rung == SDR_NONE &&
           s->cx->job && s->cx->job->anchored_ok &&
           pcrec_cand_drop_anchored_shrinks(s->cx);
}

/* [K59-PREMUL] THE DROP LADDER'S SECOND RUNG — the premultiplied
 * DFA transition table (docs/dev/known_issues.md K59;
 * docs/dev/lanes/dialimpl_report.md §1). `--tune=min-size`
 * already denies `--harness=no-premul-table` UNCONDITIONALLY, and that
 * denial alone was already rescuing this rung's own witness
 * (`[^\p{C}\p{M}\p{P}]` under `-e utf8 --features unicode-props`)
 * at every dial position but the one that carries the flag —
 * K59's finding. The dial did not create the lever, and neither
 * does this rung: `PCREC_XKEY(PREMUL_TABLE)` is an ordinary
 * `pcrec_options.flags` bit the emitter's candidate list already
 * filters on (`src/gen/emit_dfa.c`'s `dfa_premul`), so the rung
 * needs no new gate at a build site the way rung 1 needed
 * `build_anchored_dfa`'s own read — it is spelled as the flag
 * itself, OR'd into `defo.flags` for every attempt from here on,
 * exactly the way `[OPT-DIAL]`'s `--tune=-2` already ORs it in at
 * driver entry. That is also what makes an explicit
 * `--harness=no-premul-table` from the CALLER a naturally INELIGIBLE case
 * (the flag is already set; this rung's OR adds nothing) rather
 * than a second code path.
 *
 * NO FORCE-FLAG CONJUNCT: THERE IS NO FORCE FLAG. `-fprefilter`
 * has a conjunct on [OPT-4]'s own size rung because an explicit
 * force beats a rescue; `--harness=no-premul-table` is DENY-ONLY
 * (`docs/spec/tuning.md` §2.13, `lib/pcrec.h`'s own comment:
 * "there is one table form per machine and the compiler picks
 * it, so there is nothing to address and nothing to force") —
 * checked, not assumed, by grep over `cli/main.c` and
 * `lib/pcrec.h` before this rung was written. If a force
 * spelling is ever added, it needs the identical conjunct here.
 *
 * SCOPED TO THE DFA ENGINE (`fit.chosen == ENGM_DFA`), matching
 * rung 1's own scope rather than the axis's own reach (a VM
 * hybrid's embedded prefilter table can be premultiplied too):
 * extending this rung to `ENGM_VM` would let a retry re-enter the
 * size-term ladder above MID-LADDER with no measured population
 * to justify the interaction (D77) — `SDR_*`'s own comment states
 * the same narrowing. THE SIZE-TERM LADDER'S STATE THEREFORE
 * NEEDS NO RESET HERE EITHER, for rung 1's own reason: an attempt
 * eligible here has never entered it.
 *
 * OFFERED AT MOST ONCE (`size_drop_rung < SDR_NO_PREMUL`, spelled
 * against THIS rung's own value for the identical reason rung 1's
 * check now is), so a pattern still over the cap with everything
 * this ladder can drop already dropped refuses after one more
 * attempt rather than looping. */
/* [K59-PREMUL] the premultiplied table, DFA engine only; a denial already in
 * force (a test lever, the dial) means there is none to drop. Nor is there one
 * after a DFA overflow: the only DFA artifact then is the empty one of a hybrid
 * whose prefilter shows that nothing matches, which has no table (K281). */
static bool fit_premul_applies(const FitSel *s)
{
    return s->size_drop_rung < SDR_NO_PREMUL && !s->dfa_disabled &&
           s->cx->job && s->cx->job->fit.chosen == ENGM_DFA &&
           !pcrec_xset_has(s->xdeny, PCREC_XKEY(PREMUL_TABLE));
}

/* [REQRUN-VM] `drop-handoff`: give up the VM-side handoff rows the attempt
 * emitted (`Job.req_handoff_vm`: the attempt loop's `handoff-attempts[-entry]`
 * or, [REQ-PAST-LAST], `handoff-attempts-unbounded`, or the hybrid prefilter's re-entry). The retry declines those rows
 * (`Ctx.req_handoff_dropped`) and is the VM artifact without them; a hybrid
 * keeps its entry, which has no rung. Ordered by measured cost: the rows
 * gained at most x2.53 in instructions on their witnesses
 * (docs/dev/lanes/reqvm1_report.md, Measurement), under the prefilter drop's
 * ~4x, so this row is tried first; a VM-only artifact reaches it only after
 * the prefilter drop, whose attempt loop then carries the rows. It changes
 * the VM's figures, so the size term restarts, as for the prefilter drop.
 * It carries no figures: `VM_PREFILTER_WHY` quotes the hybrid the prefilter
 * drop refused, and a later VM-only attempt is no hybrid. */
static bool fit_handoff_applies(const FitSel *s)
{
    /* K151: true after an early stop too (`size_refusal` asks for it).
     * Dropping the rows cannot bring the stopped program under its bound, but
     * the row also restarts the size term, and a smaller `K` may fit without
     * them where it did not fit with them. */
    return s->cx->job && s->cx->job->req_handoff_vm;
}

/* [PF-DROP] (D135) the last rung but `drop-islands`: drop the VM hybrid's
 * prefilter. Spelled as the caller's own `-fno-prefilter`
 * OR'd in, the way the premul rung spells its flag, so the
 * prefilter decision (`src/opt/select_engine.c`) needs no
 * new input. The refused attempt's figures are carried
 * forward for `<PREFIX>_VM_PREFILTER_WHY`, and the size term
 * restarts, the collapse rung's reason. */
/* [PF-DROP] the VM hybrid's prefilter, not under `-fprefilter`, which demands
 * one. K278: after a DFA overflow the prefilter is the count-collapsed one
 * `sel1-collapse` kept, and its text can be over a limit too. There the row
 * WAITS until every `--tune` position was refused (`dial_spent`), since
 * another position may ship the artifact with its prefilter, whose loss costs
 * more. `CompileRun.row_waits` tells `compile_fitted` that such a run is owed. */
static bool fit_prefilter_applies(const FitSel *s)
{
    return s->size_drop_rung < SDR_NO_PREFILTER &&
           (!s->dfa_disabled || s->dial_spent) &&
           size_same_nodes_can_help(s->cx) &&
           s->cx->job && s->cx->job->fit.chosen != ENGM_DFA &&
           s->cx->job->fit.prefilter &&
           !pcrec_flags_has(s->flags, PCREC_FORCE_PREFILTER);
}

/* The total fallback: nothing smaller is left, and the refusal stands. */
static bool fit_always(const FitSel *s) { (void)s; return true; }

/* [COMPOUND] `drop-compound` (compound.md §A.8): the refused text is an
 * assembled compound, whose plain artifact already fit the caps. */
static bool fit_compound_applies(const FitSel *s) { return s->comp_assembled; }

/* [ART-SIZE] the size term's trial catch: a LADDER attempt's failure, for any
 * reason but an allocation failure, means "this K is out". */
static bool fit_trial_applies(const FitSel *s) { return s->st_phase == ST_LADDER; }

/* [SEL-1] (rows 2-3, `sel1-collapse`/`sel1-drop`; until B3 these reasons
 * sat beside the test the walk replaced) Retry ONLY under `--engine=auto`, ONLY when
 * `-fprefilter` was not requested (both force forms stay
 * do-or-die with today's diagnostic — `--engine=dfa`'s own
 * refusal never sets `retry` since `defo.engine` is not AUTO
 * there either), and ONLY ONCE (`!dfa_disabled`: this attempt
 * was not itself the retry). Every other failure — including a
 * DFA overflow reached the same way under a force form, and
 * ANY failure on the retry attempt itself — reports normally. */
/* [SEL-1] + [OPT-4]: ONE retry ladder with TWO rungs, in the
 * SAME attempt loop and around the SAME FAIL `setjmp`. The
 * eligibility test is shared — an auto-mode DFA overflow with no
 * `-fprefilter` — and only what the next attempt is TOLD differs:
 *
 *   rung 1  dfa_disabled + collapse_reason = CR_SEL1
 *           the DFA stops being the ENGINE, but the prefilter
 *           SURVIVES and is built from the count-collapsed
 *           language. [OPT-4]: the premise that made rung 2 the
 *           only option — "rebuilding it would be the identical
 *           machine that just overflowed" — is false of that
 *           language (design note §6).
 *   rung 2  dfa_disabled alone
 *           today's behaviour: no prefilter at all. Reached only
 *           when the COLLAPSED machine overflows too, which is the
 *           case rung 1 cannot help.
 *
 * `!dfa_disabled` on the first and the CR_SEL1 test on the second
 * are what make this a LADDER rather than a loop: each rung is
 * offered at most once, so the whole fallback is bounded at two
 * extra builds however many caps a pattern manages to overflow.
 *
 * Rung 1 is skipped outright when the axis is denied
 * (`-fno-prefilter-collapse`), because taking it would build the
 * collapsed machine for a caller who asked for exactly the
 * opposite; such a caller falls straight to rung 2 and gets
 * today's artifact. */
/* [SEL-1] a DFA overflow is a selection outcome only under `--engine=auto`
 * and without `-fprefilter` (both force forms stay do-or-die). */
/* [UCP] U3 nor on a character-stepped machine (`Ctx.island_route`): the
 * VM cannot read its set, so its over-limit refusal stands as
 * `--engine=dfa`'s does (limits.md §3.9¶4); nor on a program with an `&`,
 * whose filters the VM does not carry ([CHECKERS] U7d). */
static bool fit_sel1_eligible(const FitSel *s)
{
    return s->cx->opt->engine == PCREC_ENGINE_AUTO &&
           !pcrec_flags_has(s->flags, PCREC_FORCE_PREFILTER) &&
           !s->cx->island_route && !s->cx->span;
}

/* K177 `decline-dfa-size`: an auto-selected DFA artifact that is still over
 * an emitted-size cap once the DFA's own rungs (`drop-end-mark`,
 * `drop-landmark-walk`, `drop-anchored`, `drop-premul`) declined, retried on
 * the VM. The DFA was a SELECTION, not a request, so its size is a selection
 * outcome exactly as its state count is (the [SEL-1] rows' class; D158).
 * Eligible where `sel1-drop` is (auto, no `-fprefilter`, no character-stepped
 * route, the VM can host the pattern) and only once (`!dfa_disabled`); the
 * failed attempt's own fit says the DFA was the engine. `--engine=dfa` stays
 * do-or-die: `fit_sel1_eligible` reads the engine choice. */
static bool fit_decline_dfa_applies(const FitSel *s)
{
    return fit_sel1_eligible(s) && !s->dfa_disabled &&
           s->cx->job && s->cx->job->fit.chosen == ENGM_DFA;
}

/* [CHECKERS] U3 step 3 `decline-product` (checkers.md U3 "The decline"):
 * the failing attempt was PRODUCT-BEARING (a product node recorded at the
 * port and the latched DFA choice, `pcrec_look_product_bearing`), whatever
 * its engine request: under `--engine=dfa` the retry ends as the deny's
 * compile ends (today's refusal), and under `-fprefilter` row 2 yields at
 * the port, so no attempt is product-bearing and the row is never asked.
 * [K235] Never for a compound part bound to the DFA: the retry could only end
 * in "requires the VM engine", a REFUSED cause that hides the limit the part
 * crossed, and only a crossed limit lets the whole pattern take its plain form. */
static bool fit_decline_product_applies(const FitSel *s)
{
    if (pcrec_is_part(s->cx) && s->cx->opt->engine == PCREC_ENGINE_DFA) return false;
    return pcrec_look_product_bearing(s->cx);
}

/* [ENG-TDFA] U4d `decline-split`: the failing attempt was a split. Read off the
 * attempt itself, so an attempt that failed before the split was decided is
 * answered as today's is. */
static bool fit_decline_split_applies(const FitSel *s)
{
    return s->cx->job && pcrec_fit_split(&s->cx->job->fit);
}

/* [OPT-4] the [SEL-1] rung that keeps a count-collapsed prefilter: offered
 * on the FIRST overflow only, and only where the collapse can help
 * ([DEC-COLLAPSE-WASTE]); otherwise `sel1-drop` takes the same arrival. */
static bool fit_sel1_collapse_applies(const FitSel *s)
{
    return fit_sel1_eligible(s) && !s->dfa_disabled && fit_collapse_can_help(s);
}

/* [SEL-1] the rung that drops the prefilter: the first overflow when the
 * collapse is denied, or the collapsed machine's own overflow. */
static bool fit_sel1_drop_applies(const FitSel *s)
{
    return fit_sel1_eligible(s) &&
           (!s->dfa_disabled || s->collapse_reason == CR_SEL1);
}

/* The ladder (§1.2's row list, in walk order). Rows 0-1 are the arrivals
 * whose action is code (propagate, next trial); the rows after them retry
 * with the state their `sets` cell names; the last refuses on every label
 * (r163 R-7 deleted the force loop's row: a forced ask's failure lands in
 * its own frame, src/facts/facts.c, and never reaches this table). KEEP is spelled on every row that writes nothing. */
#define FIT_SETS_NONE { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0, 0, false, false, FIT_COMP_KEEP }
#define FIT_CELLS_PASS { { ESEL_PASS, ESEL_PASS }, PFLW_PASS, NULL }
static const FitRung fit_rungs[] = {
    /* 0 [K60] a genuine allocation failure propagates, and an internal error */
    { .name = "nomem", .deny = 0, .degrading = false, .applies = fit_always,
      .act = FIT_PROPAGATE, .on = FIT_L_BROKEN, .fof = FIT_FOF_OUT,
      .sets = FIT_SETS_NONE, .cells = FIT_CELLS_PASS, .ukw = NULL,
      .note = { NULL, NULL }, .retries = 0, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON },
    /* 1 [ENG-TDFA] U4d (fixcap_design.md section 4.1, condition 6) a split
     * that fails for any reason about the pattern is tried again without the
     * split, and that attempt is today's compile. It is TAKEN AT THE TOP of
     * the recovery point, before anything reads the failed attempt's figures,
     * so it writes no state cell, attributes no stamp and enters no record:
     * whatever follows is answered as if the split had never been tried. */
    { .name = "decline-split", .deny = 0, .degrading = false,
      .applies = fit_decline_split_applies, .act = FIT_DECLINE_SPLIT,
      .on = FIT_L_ALL & ~FIT_L_BROKEN, .fof = FIT_FOF_OUT,
      .sets = FIT_SETS_NONE, .cells = FIT_CELLS_PASS, .ukw = NULL,
      .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON },
    /* 2 [ART-SIZE] the size term's trial catch */
    { .name = "size-term-trial", .deny = 0, .degrading = false,
      .applies = fit_trial_applies, .act = FIT_TERM_NEXT,
      .on = FIT_L_OVERFLOW | FIT_L_SIZE | FIT_L_OTHER, .fof = FIT_FOF_OUT,
      .sets = FIT_SETS_NONE, .cells = FIT_CELLS_PASS, .ukw = NULL,
      .note = { NULL, NULL }, .retries = 0, .repeat = FIT_REP_MANY,
      .ends_one_pass = FIT_OP_GOES_ON },
    /* 3 [CHECKERS] U3 step 3 (D206) THE DECLINE of the lookaround DFA: every
     * exit of a product-bearing attempt (site A's lower bound and site B's
     * running count, the `lookaround-cells` row of `decline_kinds[]`; every
     * other DFA cap and both emitted-size caps, site C) meets this row FIRST,
     * so the retry is the compile with the product row denied: today's
     * artifact, which keeps its prefilter (`dd`/`cr`/`sdr` KEEP). It mirrors
     * `decline-dfa-size` (an optional DFA move declined) but is NOT
     * degrading: a declined optional move is no fallback of today's
     * artifact, so `--size-cap=refuse` never refuses what ships today. Its
     * stamp outranks the admission and ladder rows' (`attrib_first`); its
     * WHY is the arrival's own render (`FIT_CARRY_LOOKWHY`). */
    { .name = "decline-product", .deny = 0, .degrading = false,
      .applies = fit_decline_product_applies, .act = FIT_DECLINE_PRODUCT,
      .on = FIT_L_OVERFLOW | FIT_L_SIZE, .fof = FIT_FOF_OUT,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, PCREC_NO_LONG_LOOKAROUND_DFA,
                FIT_CARRY_LOOKWHY, false, false, FIT_COMP_KEEP },
      .cells = { { ESEL_DECLINED_LOOK_DFA, ESEL_DECLINED_LOOK_DFA }, PFLW_PASS, NULL, true },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,
      .axlist = { { "engine-route", 2, "declined-lookaround-dfa", 0, 0, "",
                    "a compile whose lookaround the DFA hosts (tuning.md §2.32 row 2) crossed the lookaround DFA's cells budget (its lower bound or its running count, limits.md §3.3.4a) or any other DFA or emitted-size limit, and compile_driver's retry DECLINED the lookaround DFA: the artifact is the one the compile builds under -fno-long-lookaround-dfa, and this value outranks every admission and ladder value that compile would stamp" } } },
    /* 4 [SEL-1]/[OPT-4] the collapsed-prefilter rung */
    { .name = "sel1-collapse", .deny = PCREC_NO_PREFILTER_COLLAPSE, .degrading = true,
      .applies = fit_sel1_collapse_applies, .act = FIT_SEL1_COLLAPSE,
      .on = FIT_L_OVERFLOW, .fof = FIT_FOF_OUT,
      .sets = { FIT_DD_SET, FIT_CR_TO_SEL1, FIT_SDR_KEEP, 0, FIT_CARRY_OVW, true, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_COLLAPSED_PREFILTER, ESEL_ROLE }, PFLW_SEL1, NULL },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,
      .axlist = { { "engine-route", 5, "collapsed-prefilter", 0, 0, "",
                    "auto, a DFA build overflowed a cap, and compile_driver's retry KEPT a prefilter by rebuilding it from the count-collapsed language ([OPT-4]/K39; -fno-prefilter-collapse skips this rung)" },
                  { "engine-route", 6, "overflowed-dfa", 0, 0, "",
                    "auto, the DFA was to be the ENGINE, its build overflowed, and no prefilter survived the fallback ([SEL-1]/K40)" },
                  { "engine-route", 7, "overflowed-prefilter", 0, 0, "",
                    "auto, the VM was already chosen for another reason, and only its auto-selected PREFILTER's DFA overflowed, so the prefilter was dropped" } } },
    /* 5 [SEL-1] the prefilter-drop rung */
    { .name = "sel1-drop", .deny = 0, .degrading = true,
      .applies = fit_sel1_drop_applies, .act = FIT_SEL1_DROP,
      .on = FIT_L_OVERFLOW, .fof = FIT_FOF_OUT,
      .sets = { FIT_DD_SET, FIT_CR_TO_NONE, FIT_SDR_KEEP, 0, FIT_CARRY_OVW, true, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_ROLE, ESEL_ROLE }, PFLW_PASS, NULL },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS },
    /* 6 [COMPOUND] drop the compound: the plain artifact already fit, so it
     * is tried before any rung that degrades P's own machine (§A.8) */
    { .name = "drop-compound",      .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_compound_applies, .act = FIT_DROP_COMPOUND, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0, 0, false, false, FIT_COMP_OFF },
      .cells = FIT_CELLS_PASS, .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON,
      .note = { "the compound (its controller and parts)",
                "the plain artifact's attempt loop ships instead, the form the "
                "compound exists to avoid (docs/design/compound.md)" } },
    /* 7 D164 B3 the FIRST size rung: the match-end mark's lowered machines
     * cost no answer and no other optimization (endmark.md §R.5); the retry
     * pins the `rev-end` walk to today's form (`Ctx.end_mark_dropped`). */
    { .name = "drop-end-mark",      .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_end_mark_applies, .act = FIT_DROP_END_MARK, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0, 0, false, true,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON,
      .note = { "the match-end mark's lowered machines",
                "the rev-end walk keeps its two-seed form: a final-newline "
                "tie is decided by one more walk and an anchored run "
                "(docs/design/endmark.md §R.5)" } },
    /* 8-15 [PF-DROP] (D135) the size-cap rungs, cheapest first; 16 refuses */
    { .name = "unroll-rescue",      .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = NULL, .act = FIT_UNROLL_RESCUE, .on = FIT_L_SIZE,
      .sets = FIT_SETS_NONE, .cells = FIT_CELLS_PASS, .ukw = "cap-rescue",
      .note = { NULL, NULL }, .retries = 0, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS },
    { .name = "prefilter-collapse", .deny = PCREC_NO_PREFILTER_COLLAPSE, .degrading = true,
      .fof = FIT_FOF_IN, .applies = fit_collapse_applies, .act = FIT_COLLAPSE, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_TO_SIZECAP, FIT_SDR_KEEP, 0, FIT_CARRY_SIZECAP, false, true,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_PASS }, PFLW_SIZECAP, NULL },
      .ukw = NULL, .note = { NULL, NULL }, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,
      /* [LIM-1] (D90, 2026-08-30) THE SEVENTH ROUTE, folded in from the
       * lane's own brief. Before this row, a successful [OPT-4] SIZE-rung
       * rescue (the emitted-size cap refused the exact artifact, the
       * retry's count-collapsed prefilter shipped and survived) stamped
       * `"selected"` — indistinguishable from a compile that never hit
       * any cap at all. Placed LAST among the "fell back" outcomes rather
       * than beside `collapsed-prefilter` (order 4 since B7): that row's own
       * `applies` text already reads "auto, a DFA build overflowed" —
       * true only of the [SEL-1] rung — and inserting a SIZE-rung outcome
       * between it and its neighbours would suggest the two rungs share
       * one ladder position, which they do not (compile_driver's own
       * comment: two SEPARATE rungs in one retry loop, offered under
       * different conditions). `order` is this dump's own field and
       * carries no promise about `ESEL_*`'s numeric values (internal.h's
       * own comment states why `ESEL_SIZE_CAP_RETRY` sits outside the
       * DFA-overflow range at the C level). */
      .axlist = { { "engine-route", 8, "size-cap-retry", 0, 0, "",
                    "auto, an emitted-size cap (--max-emit-code-bytes/--max-emit-bytes) or the VM-node limit REFUSED the exact artifact, and the size-cap ladder (docs/spec/tuning.md §2.17) shipped a smaller one: [OPT-4]'s size rung rebuilt it with a prefilter from the count-collapsed language that SURVIVED, or a later [PF-DROP] rung dropped the optional anchored machine, the landmark walk, the VM's alternation islands, the premultiplied table or the prefilter, or declined the DFA engine for the VM (K177); or no artifact fitted at the --tune position asked for and one built at another position did (tuning.md §5.5), which reads this value ahead of every value but forced and declined-lookaround-dfa. Distinct from collapsed-prefilter, which is the [SEL-1] DFA-state-cap rung's own success" } } },
    /* [LANDWALK] ahead of `drop-anchored`: the walk's own machine ML is the
     * cheaper loss (the composite's per-byte scan comes back, the anchored
     * fast path stays); then A, then the table. */
    { .name = "drop-landmark-walk", .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_lmwalk_applies, .act = FIT_DROP_LANDMARK_WALK, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, PCREC_NO_LANDMARK_WALK, 0,
                false, false, FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON,
      .note = { "the landmark walk's reverse machine",
                "the search runs the forward scan over every byte again "
                "instead of walking back from each landmark "
                "(docs/spec/tuning.md section 2.54)" } },
    { .name = "drop-anchored",      .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_anchored_applies, .act = FIT_DROP_ANCHORED, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_TO_ANCHORED, 0, 0, false, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_HELD,
      .note = { "the optional anchored match-here machine",
                "loses the [OPT-2] fast path -- <prefix>_match "
                "falls back to search-and-filter, which the "
                "anchored machine exists specifically to avoid "
                "(docs/design/dfa_engine/anchored_match_unwrapped.md)" } },
    { .name = "drop-premul",        .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_premul_applies, .act = FIT_DROP_PREMUL, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_TO_PREMUL, 0, 0,
                false, false, FIT_COMP_KEEP, PCREC_XSET_INIT(PREMUL_TABLE) },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_GOES_ON,
      .note = { "the premultiplied DFA transition table",
                "slower per-byte scan dispatch, measured ~1.27x "
                "on scan-bound subjects "
                "(docs/dev/opt3_dfa_scan_measurement.md)" } },
    /* K177 the DFA's LAST size row: the cheaper DFA drops above did not fit
     * it, so auto declines the DFA and retries on the VM, `sel1-drop`'s
     * cells (the prefilter would be the same over-size DFA, so none is
     * built). The VM attempt then meets the VM rows below like any other.
     * Its ENGINE_WHY is the refused DFA's figures (`FIT_CARRY_SIZEWHY`). */
    { .name = "decline-dfa-size",   .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_decline_dfa_applies, .act = FIT_DECLINE_DFA, .on = FIT_L_SIZE,
      .sets = { FIT_DD_SET, FIT_CR_TO_NONE, FIT_SDR_KEEP, 0, FIT_CARRY_SIZEWHY, false, false,
                FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,
      .note = { "the DFA engine",
                "the pattern runs on the VM (backtracking) engine instead, "
                "with no prefilter; --engine=dfa refuses rather than fall "
                "back (docs/spec/limits.md section 8.4)" } },
    { .name = "drop-handoff",       .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_handoff_applies, .act = FIT_DROP_HANDOFF, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0, 0, false, true, FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,
      .note = { "the VM's required-run handoff",
                "the VM no longer jumps its attempts to the necessary "
                "run's next occurrence, measured up to ~2.5x more "
                "instructions where it is rare "
                "(docs/dev/lanes/reqvm1_report.md)" } },
    { .name = "drop-prefilter",     .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_prefilter_applies, .act = FIT_DROP_PREFILTER, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_TO_PREFILTER, PCREC_NO_PREFILTER,
                FIT_CARRY_SIZECAP, false, true, FIT_COMP_KEEP },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS,
                 "\"size cap retry, hybrid %llu > %llu\"" },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,
      .note = { "the VM hybrid's prefilter",
                "the VM tries every start position itself, "
                "measured up to ~4x slower where matches are "
                "sparse (docs/dev/lanes/pfdrop_report.md)" } },
    /* [RUN-POS-SET] K139: the VM's alternation islands, the LAST VM rung
     * before `refuse`, placed by measured cost as the ladder orders its rows:
     * the chain an island replaces measured up to ~140x the instructions
     * (bench altwide w-256 under the VM; `(` 400 words `)\d+` at default
     * flags, docs/dev/reviews/2026-11-06-r5-altcode.md EMIT-2), against the
     * handoff drop's x2.53 and the prefilter drop's ~4x, so an artifact the
     * cheaper drops fit keeps its islands. The artifact it ships is the
     * caller's own `--harness=no-alt-island` one with those drops applied, the
     * baseline the island axis promises never to refuse below
     * (docs/spec/tuning.md §2.20). */
    { .name = "drop-islands",       .deny = 0, .degrading = true,  .fof = FIT_FOF_IN,
      .applies = fit_islands_applies, .act = FIT_DROP_ISLANDS, .on = FIT_L_SIZE,
      .sets = { FIT_DD_KEEP, FIT_CR_KEEP, FIT_SDR_KEEP, 0, 0,
                false, true, FIT_COMP_KEEP, PCREC_XSET_INIT(ALT_ISLAND) },
      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },
      .ukw = NULL, .retries = 1, .repeat = FIT_REP_ONCE,
      .ends_one_pass = FIT_OP_ENDS,
      .note = { "the VM's alternation islands",
                "each alternation tries its branches through the serial "
                "chain again instead of one trie dispatch "
                "(docs/spec/tuning.md section 2.20)" } },
    { .name = "refuse",             .deny = 0, .degrading = false, .fof = FIT_FOF_OUT,
      .applies = fit_always, .act = FIT_REFUSE, .on = FIT_L_ALL,
      .sets = FIT_SETS_NONE, .cells = FIT_CELLS_PASS, .ukw = NULL,
      .note = { NULL, NULL }, .retries = 0, .repeat = FIT_REP_FINAL,
      .ends_one_pass = FIT_OP_ENDS },
};
#undef FIT_SETS_NONE
#undef FIT_CELLS_PASS

/* [K285] THE ROWS' STATE: every cell a row of `fit_rungs[]` writes for the
 * attempts after it, and nothing else. Two things a row does stand outside it on
 * purpose: `decline-split` sets the driver's `split_denied` (a split that failed
 * stays denied for the whole compile, so going back must not take that back),
 * and the driver clears the size term's `st_*` and `defo.unroll_k` after every
 * row (the ladder's own record, which the late ladder sets itself).
 *
 * It is one object so that whoever goes back to an earlier attempt (the late ladder, `LateLadder.rows`) takes it back
 * WHOLE: that restore was a list of cells once, and six were not on it.
 *
 * What keeps a new cell in here: `fit_row_write`, the one writer, is handed the
 * failed attempt and this struct, so a cell that stands elsewhere is out of its
 * reach.
 *
 * It stands in the caller's `CompileRun`, not among the driver's locals: an
 * object the function holding the `setjmp` does not own keeps its value across
 * the `longjmp`, so no cell is `volatile`. The driver clears it at the start of
 * each run. */
typedef struct {
    /* the options the next attempt runs under, and its internal deny keys */
    uint64_t           flags;
    PcrecXSet          xdeny;
    /* [SEL-1] the DFA is out of selection, and what its build said
     * (`overflow_why`, copied because `job_cleanup` frees the attempt that
     * found it; valid where `dfa_disabled`) */
    bool               dfa_disabled;
    char               overflow_why[PCREC_DFA_OVERFLOW_WHY_LEN];
    /* [OPT-4] the collapse rung (`CR_*`) and [K53-SELRETRY] the drop rung
     * (`SDR_*`); see `Ctx`'s fields of the same names */
    unsigned char      collapse_reason, size_drop_rung;
    /* [COMPOUND] the attempt-level compound state (`COMP_*`; compound.md §A.3
     * item 4, §A.8, §A.11): WALK runs `compound_rows[]` on this attempt; OFF
     * does not (a part compile, `--emit-ir`, or `drop-compound` fired); FORCED
     * is the harness lever's re-emission of the plain text, stamped
     * "forced-off", the one value the driver writes itself. */
    unsigned char      comp_state;
    /* [OPT-4] the size refusal a row carried, for the stamps that quote it */
    unsigned long long size_cap_bytes, size_cap_limit;
    /* THE FIRST OVERFLOW's LATCH: the role the DFA was to play
     * (`<PREFIX>_ENGINE_SEL`), whether the auto route's work budget caused it
     * ([LIM-2] N1, the stderr note) and the NFA cap it crossed, or 0 (K179) */
    bool               dfa_was_engine, budget_fallback;
    long long          nfa_cap_arrival;
    /* [CHECKERS] U3 the declined lookaround DFA's WHY, seeded into every
     * attempt after `decline-product` fired */
    char               look_why[PCREC_DFA_OVERFLOW_WHY_LEN];
    /* [DEC-FALLBACK] THE FIRED RECORD (§1.3, `fit_record`): the attributing
     * rows in firing order, their cells as `Ctx.fit_seq` hands them on, and a
     * bit per `once` row that fired. Each attributing row fires at most once,
     * so the table's own length bounds the record. The drop notes read
     * `fit_fired`, not `size_drop_rung`'s ordinal, which can reach
     * `SDR_NO_PREMUL` without the anchored rung ever having fired: a note must
     * name only what a retry actually dropped. */
    const FitRung     *fit_seq_rows[sizeof fit_rungs / sizeof fit_rungs[0]];
    const FitCells    *fit_seq_cells[sizeof fit_rungs / sizeof fit_rungs[0]];
    int                fit_nseq;
    unsigned           fit_fired;
} RowState;

/* True when the caller has turned row `r` off: its own deny bit, or
 * `--size-cap=refuse` on a degrading row inside the switch's reach (`fof`). */
static bool fit_rung_denied(const FitRung *r, uint64_t flags)
{
    return pcrec_flags_has(flags, r->deny) ||
           (r->degrading && r->fof == FIT_FOF_IN && pcrec_flags_has(flags, PCREC_SIZE_CAP_REFUSE));
}

/* The rung row whose action is `act`. */
static const FitRung *fit_rung_of(FitAct act)
{
    for (size_t i = 0; i < sizeof fit_rungs / sizeof fit_rungs[0]; i++)
        if (fit_rungs[i].act == act) return &fit_rungs[i];
    return &fit_rungs[sizeof fit_rungs / sizeof fit_rungs[0] - 1];
}

/* Says to the caller that asked (`PcrecEmitIn.cause`) why this compile failed. */
static void cause_say(const PcrecEmitIn *in, PcrecCause cause)
{
    if (in && in->cause) *in->cause = cause;
}

/* How one run of `compile_driver` ended, for the caller that may run it again.
 * Not a `PcrecCause`: it separates the refusals by the LIMIT crossed, which a
 * cause does not say.
 * BROKEN is no verdict on the pattern (`FIT_L_BROKEN`). OVER_BYTES: some attempt
 * that could have shipped had nothing against it but the two limits on emitted
 * bytes. That is the one refusal a `--tune` cell can move: a cell chooses how a
 * program is WRITTEN, so it changes bytes, while every other limit counts the
 * program or the machines, which no cell is read for (the unroll ladder answers
 * the program's limits at every position alike). A cell read for a machine or
 * for the program makes that limit's refusal such a one too.
 * ONE_PASS_OVER is no answer either: the run searched in one pass and a limit
 * would have cost it more than that search is worth (the `ends_one_pass` column
 * of `fit_rungs[]`). It leaves no artifact, no message and no cause, and the
 * compile runs again with `one_pass_denied`. */
typedef enum { RUN_REFUSED, RUN_OVER_BYTES, RUN_BROKEN, RUN_ONE_PASS_OVER } RunEnd;
typedef struct {
    bool   notes_said;         /* in: an earlier run said the notes of the request */
    bool   tune_returned;      /* in: the run is at a position of `TUNE_RETURN` */
    int    asked;              /* in: the caller's `--tune` position, where `tune_returned` */
    bool   dial_spent;         /* in: every `--tune` position was refused, so no row of `fit_rungs[]` waits */
    bool   one_pass_denied;    /* in: no one-pass search where today's compile has none */
    bool   may_hold;           /* in: the caller can hold an artifact that lost its match-here machine */
    RunEnd end;                /* out: read only where the run returned nonzero */
    bool   row_waits;          /* out, never cleared: at some arrival a row waited for `dial_spent` */
    bool   lost_match_here;    /* out: a one-pass run shipped, without its match-here machine for a limit's sake */
    bool   match_here_searches;/* out, where `one_pass_denied`: the artifact's match-here is the search, filtered */
    char  *says;               /* in and out, malloc'd (NULL: nothing): the size warning and the notes about the
                                * artifact, its parts' included, printed when the compile ends */
    PcrecListing listing;      /* in and out: the rows the listing hook wrote of the artifact */
    RowState rows;             /* the run's own, cleared at its start; nothing of it reaches the next run */
    bool   after_one_pass;     /* in: a one-pass run went before this one */
    int    unroll_seen;        /* K288, never cleared: the largest unroll factor below the default that some ladder
                                * at the caller's own `--tune` position built within both byte limits, or 0. Read
                                * by a refusal's advice only, never by a choice */
} CompileRun;

/* Does row `r`, taken on a one-pass run, end it? */
static bool row_ends_one_pass(const FitRung *r, bool may_hold)
{
    return r->ends_one_pass == FIT_OP_ENDS ||
           (r->ends_one_pass == FIT_OP_HELD && !may_hold);
}

/* Says what became of a one-pass run (`how`) and by what (`what`: a row of
 * `fit_rungs[]`, or how the match-here machine was lost), in the trace build and
 * under either lever. A shipped compile prints nothing here. */
static void one_pass_say(const PcrecEmitIn *in, const char *how, const char *what)
{
    const char *const part = in && in->part_role ? in->part_role : "-";
#ifdef PCREC_CAND_TRACE
    PCREC_CAND_TRACE_RECF("one-pass", part, "one-pass", "%s %s", how, what);
#endif
    const PcrecHarnessOptions *const h = in ? in->harness : NULL;
    if (pcrec_harness_lever_on(h, LEVER_FIRST_RUN_OVER) ||
        pcrec_harness_lever_on(h, LEVER_ONE_PASS_CARET))
        fprintf(stderr, "FIRSTRUN\t%s\t%s\t%s\n", part, how, what);
}

/* Ends a one-pass run (`RUN_ONE_PASS_OVER`): everything the attempt and the run
 * hold is released, and the driver returns the value. */
static int one_pass_over(Ctx *cx, DfaMemo *memo, CompileRun *run, const char *what)
{
    one_pass_say(cx->emit_in, "ended", what);
    run->end = RUN_ONE_PASS_OVER;
    job_cleanup(cx);
    pcrec_dfa_memo_free(memo);
    return -1;
}

/* The label of a failure that is no verdict on the pattern; 0 of one that is. */
static unsigned cause_label(PcrecCause cause)
{
    switch (cause) {
    case PCREC_CAUSE_NOMEM:    return FIT_L_NOMEM;
    case PCREC_CAUSE_INTERNAL: return FIT_L_INTERNAL;
    case PCREC_CAUSE_UNREAD:   return FIT_L_UNREAD;
    case PCREC_CAUSE_NONE:
    case PCREC_CAUSE_DECLINED:
    case PCREC_CAUSE_REFUSED:  break;
    }
    return 0;
}

/* [DEC-FALLBACK] the arrival's LABEL SET (§1.1), from the cause and the flags
 * the failed attempt left in `cx`; `FIT_L_OTHER` when it set none. */
static unsigned fit_labels(const Ctx *cx)
{
    const unsigned l = cause_label(cx->cause) |
                       (cx->dfa_overflowed ? FIT_L_OVERFLOW : 0u) |
                       (cx->size_cap_refused ? FIT_L_SIZE : 0u);
    return l ? l : FIT_L_OTHER;
}

/* [DEC-FALLBACK] THE WALK (§1.3): the row an arrival with label set `labels`
 * takes, and since B3 the recovery point's one dispatch. A row is asked only
 * on its own labels, and is transparent when it has no `applies` or the
 * caller denied it; the first row that applies is taken, and `refuse`
 * applies to every label, so the walk is total. */
static const FitRung *fit_walk(const FitSel *s, unsigned labels)
{
    for (size_t i = 0; i < sizeof fit_rungs / sizeof fit_rungs[0]; i++) {
        const FitRung *r = &fit_rungs[i];
        if (!(r->on & labels) || !r->applies || fit_rung_denied(r, s->flags)) continue;
        if (r->applies(s)) return r;
    }
    return fit_rung_of(FIT_REFUSE);
}

/* K278 Would this arrival take another row than `taken` if nothing waited for
 * `dial_spent`? Asked of the table itself, so a row that waits is known by its
 * `applies`; and asked at EVERY arrival, since what a later row does meanwhile
 * can end in a refusal the waiting row does not answer (r421 F1: the islands
 * dropped, then too many VM nodes). */
static bool fit_row_waits(const FitSel *s, unsigned labels, const FitRung *taken)
{
    FitSel spent = *s;
    spent.dial_spent = true;
    return fit_walk(&spent, labels) != taken;
}

/* [ENG-TDFA] U4d THE SPLIT IS DROPPED: forget this attempt whole and deny the
 * split, so the caller's next attempt is today's first one. The trace line is
 * the caller's (`FIT_TRACE` reads the driver's locals). */
static void split_drop(Ctx *cx, volatile bool *denied)
{
    *denied = true;
    parts_unsay(cx);
    job_cleanup(cx);
}

/* Does `decline-split` take this arrival? Asked ahead of the walk, by the
 * recovery point's second landing. */
static bool split_declines(Ctx *cx, unsigned labels)
{
    const FitRung *const r = fit_rung_of(FIT_DECLINE_SPLIT);
    return (labels & r->on) && r->applies(&(const FitSel){ .cx = cx });
}

/* [DEC-FALLBACK] §1.8 the attempt bound the TABLE implies: the default
 * attempt, one per retrying row, and the size term's ladder (N trials plus
 * its final attempt) once per run, a restarting row adding a run.
 * The late ladder takes the VM's part a second time: a ladder run more for each
 * restarting row, and that row's default attempt. The `sel1-*` rows can fire
 * there too and are not counted twice: they need a compile whose DFA was not
 * the artifact, on which the five rows of a DFA artifact never fire.
 * `fit_tables_selfcheck` holds `COMPILE_MAX_ATTEMPTS`' hand formula to it. */
__attribute__((unused))
static int fit_attempt_bound(void)
{
    int retries = 0, restarts = 0;
    for (size_t i = 0; i < sizeof fit_rungs / sizeof fit_rungs[0]; i++) {
        retries += fit_rungs[i].retries;
        restarts += fit_rungs[i].sets.restart;
    }
    return 1 + retries + (1 + restarts) * (SIZE_TERM_LADDER_N + 1) +
           COMP_LEVER_ATTEMPTS +
           (1 + restarts) * (SIZE_TERM_LADDER_N + 1) + restarts +   /* K207 the late ladder */
           PROBE_ATTEMPTS;
}

/* [DEC-FALLBACK] T3's projection (§1.5): the one T1 row whose `sets` writes
 * collapse reason `cr`, read for its `pflw` cell (a payload read, A's
 * `fit_rung_of(act)` shape). `refuse`, whose cells all PASS, when none does;
 * `fit_tables_selfcheck` asserts each rung reason has exactly one writer. */
static const FitRung *fit_row_setting_cr(unsigned char cr)
{
    const FitCrCell want = cr == CR_SEL1 ? FIT_CR_TO_SEL1
                         : cr == CR_SIZECAP ? FIT_CR_TO_SIZECAP : FIT_CR_UNSTATED;
    for (size_t i = 0; i < sizeof fit_rungs / sizeof fit_rungs[0]; i++)
        if (want != FIT_CR_UNSTATED && fit_rungs[i].sets.cr == want) return &fit_rungs[i];
    return fit_rung_of(FIT_REFUSE);
}

/* [DEC-FALLBACK] T3 `pflw_rows[]` (§1.5): THE COLLAPSE GATE AND ITS REASON as
 * rows, each writing the collapse decision and `VM_PREFILTER_LANG_WHY`
 * together (D81). `compile_driver`'s collapse gate walks it (B5; B2 built it
 * beside the gate's six-way ternary, which B5 deleted). The inputs are the
 * gate's conjuncts; a row asks `nullable` only where the old gate did
 * (`wanted` and no `-fprefilter`), so `--emit-facts`' `used` column did not
 * move. */
typedef struct {
    Ctx          *cx;
    bool          wanted;      /* `pfc_wanted`: VM, not denied, a collapsible repeat, force or rung */
    bool          fpf;         /* `-fprefilter` */
    bool          rep;         /* a collapsible repeat (the E1 kind bit) */
    unsigned char cr;          /* the rung reason this attempt runs under */
} PflwSel;

typedef struct {
    const char   *name;
    bool        (*applies)(const PflwSel *s);
    bool          collapse;
    unsigned char pflw;        /* PFLW_PASS: the T1 row that set the reason gives it */
    FbList        axlist[1];   /* the `--list-axes` cell this row carries (B6) */
} PflwRow;

/* The collapse is worth building: asked, and not nullable unless forced. */
static bool pflw_worth(const PflwSel *s)
{
    return s->wanted && (s->fpf || !pcrec_fact_nullable(s->cx));
}
static bool pflw_rung(const PflwSel *s)   { return s->cr != CR_NONE && pflw_worth(s); }
static bool pflw_wanted(const PflwSel *s) { return s->wanted; }
static bool pflw_rep(const PflwSel *s)    { return s->rep; }
static bool pflw_always(const PflwSel *s) { (void)s; return true; }

/* A RUNG BEATS THE FLAG (the gate's own comment): row 1 before row 2. */
static const PflwRow pflw_rows[] = {
    { "rung",     pflw_rung,   true,  PFLW_PASS,
      .axlist = { { "prefilter-lang", 1, "count-collapsed", PCREC_NO_PREFILTER_COLLAPSE, PCREC_FORCE_PREFILTER_COLLAPSE, "",
                    "these machines serve only as the VM's prefilter (the DFA is not the engine), a counted repeat with rmin > 1 or rmax > 1 exists, AND either -fprefilter-collapse was passed or compile_driver took a retry rung (a DFA state cap overflowed, or an emitted-size cap refused the exact artifact). There is no state-count knee: the default is the exact language (Frank's ruling B). Every X{m,n} then lowers as X{min(m,1),}" } } },
    { "forced",   pflw_worth,  true,  PFLW_FORCED, .axlist = FB_NO_LIST },
    { "nullable", pflw_wanted, false, PFLW_NULLABLE,
      .axlist = { { "prefilter-lang", 2, "exact", 0, 0, "",
                    "always (fallback) — the pattern's own language, which is also what the collapse produces for a pattern that has nothing to collapse" } } },
    { "exact",    pflw_rep,    false, PFLW_EXACT, .axlist = FB_NO_LIST },
    { "no-rep",   pflw_always, false, PFLW_NO_REP,   .axlist = FB_NO_LIST },
};

/* T3's walk: the first row that applies (the last always does). */
static const PflwRow *pflw_walk(const PflwSel *s)
{
    return PCREC_FIRST_ROW(pflw_rows, r, r->applies(s));
}

/* The `VM_PREFILTER_LANG_WHY` value row `r` writes under rung reason `cr`. */
static unsigned char pflw_value(const PflwRow *r, unsigned char cr)
{
    return r->pflw == PFLW_PASS ? fit_row_setting_cr(cr)->cells.pflw : r->pflw;
}

/* [DEC-FALLBACK] T4 `st_whys[]` (§1.6): `UNROLL_K_WHY`, seven rows in the
 * ternary's own order (`compile_driver`, after the size term decided), which
 * the `size-term` listing already prints in. `cap-rescue`'s token is the T1
 * `unroll-rescue` row's `ukw` cell, projected (`ladder_cell`). B2 built it
 * beside the seven-arm ternary; since B5 it is the derivation. */
typedef struct {
    int           unroll_k;    /* the K the attempt ran at (`defo.unroll_k`) */
    SizeTermPhase phase;
    uint64_t      flags;
    bool          rescue;      /* the bar declined it; a cap took it */
    bool          moved;       /* the final K differs from the default attempt's */
    bool          capexcl;     /* a rung was excluded by the capacity floor */
} StWhySel;

typedef struct {
    const char *tok;           /* NULL on the `ladder_cell` row */
    bool      (*applies)(const StWhySel *s);
    bool        ladder_cell;   /* the token is the T1 row's `ukw` cell */
    FbList      axlist[1];     /* the `--list-axes` cell this row carries (B6) */
} StWhy;

static bool stw_option(const StWhySel *s)  { return s->unroll_k > 0 && s->phase == ST_DEFAULT; }
static bool stw_denied(const StWhySel *s)  { return pcrec_flags_has(s->flags, PCREC_NO_SIZE_TERM); }
static bool stw_default(const StWhySel *s) { return s->phase != ST_FINAL; }
static bool stw_rescue(const StWhySel *s)  { return s->rescue; }
static bool stw_moved(const StWhySel *s)   { return s->moved; }
static bool stw_capexcl(const StWhySel *s) { return s->capexcl; }
static bool stw_always(const StWhySel *s)  { (void)s; return true; }

static const StWhy st_whys[] = {
    { "option",              stw_option,  false,
      .axlist = { { "size-term", 1, "option", 0, 0, "",
                    "an explicit --unroll=K on the command line: the term never runs (compile.c: defo.unroll_k > 0 && st_phase == ST_DEFAULT)" } } },
    { "denied",              stw_denied,  false,
      .axlist = { { "size-term", 2, "denied", PCREC_NO_SIZE_TERM, 0, "",
                    "the axis is denied: K stays at --unroll=K or PCREC_DEFAULT_UNROLL_K" } } },
    { "default",             stw_default, false,
      .axlist = { { "size-term", 3, "default", 0, 0, "",
                    "the counter rung is not live and the artifact was not refused for its size, or the emitted CODE size did not exceed PCREC_SIZE_TERM_THRESHOLD, so the ladder never ran" } } },
    { NULL,                  stw_rescue,  true,
      .axlist = { { "size-term", 4, "cap-rescue", 0, 0, "",
                    "the ladder ran; the materiality bar declined its argmin K on bytes alone, but an emitted-size cap (--max-emit-bytes/--max-emit-code-bytes) took a smaller K anyway — natural corpus population 0 at the shipped caps (tests/codegen/run_size_term.sh §5/§6), reached only through a lowered-cap reference build" } } },
    { "size-model",          stw_moved,   false,
      .axlist = { { "size-term", 5, "size-model", 0, 0, "",
                    "the ladder ran and its argmin K saved at least 25% of the default K's bytes, so the materiality bar took it; or the default K's attempt was stopped for its size, so no bar was asked and the argmin of the K that fit was taken" } } },
    { "capacity-declined",   stw_capexcl, false,
      .axlist = { { "size-term", 6, "capacity-declined", 0, 0, "",
                    "the ladder ran; the K it wanted would have lowered this artifact's declared capacity (.frame_capacity or .subject_ceiling, §3.3a) below the default K's, so that rung was excluded before the materiality bar was ever asked — natural corpus population 0 at the shipped threshold (tests/codegen/run_size_term.sh §7/§7b), reached only through a lowered-threshold reference build" } } },
    { "size-model-declined", stw_always,  false,
      .axlist = { { "size-term", 7, "size-model-declined", 0, 0, "",
                    "always (fallback) — the ladder ran and the materiality bar rejected its argmin K on bytes alone, with no capacity exclusion in play" } } },
};

/* The T1 row whose `ukw` cell T4's `ladder_cell` row reads. */
static const FitRung *fit_ukw_row(void)
{
    for (size_t i = 0; i < sizeof fit_rungs / sizeof fit_rungs[0]; i++)
        if (fit_rungs[i].ukw) return &fit_rungs[i];
    return fit_rung_of(FIT_REFUSE);
}

/* T4's walk: the token of the first row that applies (the last always does). */
static const char *st_why_walk(const StWhySel *s)
{
    const StWhy *w = PCREC_FIRST_ROW(st_whys, r, r->applies(s));
    return w->ladder_cell ? fit_ukw_row()->ukw : w->tok;
}

/* [DEC-FALLBACK] B6: the cell of `l[0..n)` listed under (`axis`, `order`), and
 * the number of cells that matched (added to `*nmatch` when not NULL). */
static const FbList *fb_pick(const FbList *l, size_t n, const char *axis, int order,
                             int *nmatch)
{
    const FbList *hit = NULL;
    for (size_t k = 0; k < n; k++) {
        if (!l[k].axis || strcmp(l[k].axis, axis) || l[k].order != order) continue;
        if (!hit) hit = &l[k];
        if (nmatch) (*nmatch)++;
    }
    return hit;
}

/* The cell of (`axis`, `order`) over all four tables and the walk's ends,
 * first match in T1, T3, T4, T2 order; `*nmatch` counts them all. */
static const FbList *fb_find(const char *axis, int order, int *nmatch)
{
    const FbList *hit = NULL, *h;
    for (size_t r = 0; r < sizeof fit_rungs / sizeof fit_rungs[0]; r++)
        if ((h = fb_pick(fit_rungs[r].axlist, sizeof fit_rungs[r].axlist / sizeof fit_rungs[r].axlist[0],
                         axis, order, nmatch)) && !hit) hit = h;
    for (size_t r = 0; r < sizeof pflw_rows / sizeof pflw_rows[0]; r++)
        if ((h = fb_pick(pflw_rows[r].axlist, 1, axis, order, nmatch)) && !hit) hit = h;
    for (size_t r = 0; r < sizeof st_whys / sizeof st_whys[0]; r++)
        if ((h = fb_pick(st_whys[r].axlist, 1, axis, order, nmatch)) && !hit) hit = h;
    if ((h = pcrec_pf_admits_list_row(axis, order, nmatch)) && !hit) hit = h;
    return hit;
}

/* The `i`th (from 0) candidate of fallback axis `axis` (internal.h). */
const FbList *pcrec_fb_list_row(const char *axis, int i)
{
    return fb_find(axis, i + 1, NULL);
}

/* [DEC-FALLBACK] B7: T1 listed whole, one candidate per row (internal.h's
 * `FbTabRow`). The `desc` is built from the row's cells, so the listing
 * states what the walk does and cannot drift from it. */
static const char *fit_act_verb(FitAct a)
{
    switch (a) {
    case FIT_PROPAGATE:      return "propagate the allocation failure or the internal error";
    case FIT_TERM_NEXT:      return "the size term's trial catch: try the next K";
    case FIT_SEL1_COLLAPSE:  return "retry with a prefilter from the count-collapsed language ([SEL-1])";
    case FIT_SEL1_DROP:      return "retry with the prefilter dropped ([SEL-1])";
    case FIT_DROP_COMPOUND:  return "retry without the compound: ship the plain artifact";
    case FIT_UNROLL_RESCUE:  return "take the smaller unroll K the cap allows";
    case FIT_COLLAPSE:       return "retry with a prefilter from the count-collapsed language ([OPT-4] size rung)";
    case FIT_DROP_ANCHORED:  return "retry without the optional anchored match-here machine";
    case FIT_DROP_PREMUL:    return "retry without the premultiplied DFA transition table";
    case FIT_DROP_PREFILTER: return "retry without the VM hybrid's prefilter";
    case FIT_REFUSE:         return "refuse the compile";
    case FIT_DROP_END_MARK:  return "retry with the rev-end walk's two-seed form (no match-end mark)";
    case FIT_DROP_HANDOFF:   return "retry without the VM's required-run handoff rows";
    case FIT_DROP_LANDMARK_WALK: return "retry without the landmark walk's reverse machine";
    case FIT_DROP_ISLANDS:   return "retry without the VM's alternation islands";
    case FIT_DECLINE_DFA:    return "retry on the VM, the DFA engine declined for its size";
    case FIT_DECLINE_PRODUCT: return "retry with the lookaround DFA declined";
    case FIT_DECLINE_SPLIT:  return "retry with the VM finishing the search too (no VM-free search)";
    }
    return "?";
}

bool pcrec_fit_table_row(int i, FbTabRow *out)
{
    if (i < 0 || (size_t)i >= sizeof fit_rungs / sizeof fit_rungs[0]) return false;
    const FitRung *r = &fit_rungs[i];
    static const struct { unsigned bit; const char *name; } labels[] = {
        { FIT_L_SIZE, "size" }, { FIT_L_OVERFLOW, "overflow" }, { FIT_L_NOMEM, "nomem" },
        { FIT_L_INTERNAL, "internal" }, { FIT_L_UNREAD, "unread" }, { FIT_L_OTHER, "other" } };
    char on[64] = "";
    size_t k = 0;
    if (r->on == FIT_L_ALL) snprintf(on, sizeof on, "every");
    else for (size_t l = 0; l < sizeof labels / sizeof labels[0]; l++)
        if (r->on & labels[l].bit) k += (size_t)snprintf(on + k, sizeof on - k, "%s%s", k ? "," : "", labels[l].name);
    const char *rep = r->repeat == FIT_REP_ONCE ? "once" : r->repeat == FIT_REP_MANY ? "many" : "final";
    out->name = r->name;
    out->deny = r->deny;
    int n = snprintf(out->desc, sizeof out->desc,
                     "%s; asked on the arrivals: %s; %s; --size-cap=refuse %s; adds %d attempt%s; fires %s; "
                     "on a one-pass run: %s",
                     fit_act_verb(r->act), on,
                     r->degrading ? "degrading" : "not degrading",
                     r->fof == FIT_FOF_IN ? "denies it" : "does not reach it",
                     r->retries, r->retries == 1 ? "" : "s", rep,
                     r->ends_one_pass == FIT_OP_ENDS ? "ends it"
                     : r->ends_one_pass == FIT_OP_HELD ? "holds its artifact, or ends it" : "goes on");
    if (r->note.what && n > 0 && (size_t)n < sizeof out->desc)
        snprintf(out->desc + n, sizeof out->desc - (size_t)n, "; stderr note: %s", r->note.what);
    return true;
}

bool pcrec_walk_traced(void)
{
    const char *e = getenv("PCREC_WALK_TRACE");
    return e && strcmp(e, "0") != 0;   /* `=0` disables, like unset */
}

void pcrec_walk_trace(const char *walk, int n, long long steps)
{
    if (!pcrec_walk_traced()) return;
    fprintf(stderr, "WALKWORK\t%s\tn=%d\tsteps=%lld\n", walk, n, steps);
}

#ifdef PCREC_CAND_TRACE
/* ---- [DEC-FALLBACK] THE TRACE BUILD'S INVARIANTS (§1.9) ----------------
 *
 * B2 built a both-derivations ORACLE here ([START-TABLE] C2's shape): at
 * every token site the trace build also read the new table and aborted
 * where it disagreed with the old derivation, in both orders
 * (`-DPCREC_CAND_NEW_FIRST`). B3-B5 deleted the old derivations one table at
 * a time, and since B5 nothing is left to compare, so what stays is the
 * tables' SELF-CHECK below and §1.9's invariants at the fired record, the
 * attempt loop and the admission. Their independent controls are the
 * bytes and the trace against the parent, the attempt histogram and the
 * hand-written witness rows (tests/codegen/run_fallback_table.sh). */
void pcrec_fit_invariant_fail(const char *what, const char *got,
                              const char *want, const char *site)
{
    fprintf(stderr, "CANDORACLE\t%s\t%s\t%s\t%s\n", what, got, want, site);
    abort();
}

/* The name of the T1 row whose `cells` member `c` points at. */
const char *pcrec_fit_cells_row_name(const FitCells *c)
{
    for (size_t i = 0; i < sizeof fit_rungs / sizeof fit_rungs[0]; i++)
        if (&fit_rungs[i].cells == c) return fit_rungs[i].name;
    return "?";
}

/* A REFUSAL, not an abort (§1.9, `esel_of`'s rule): a self-check failure is
 * an internal error the compile reports through `pcrec_ctx_fail`. */
static void fit_check(Ctx *cx, bool ok, const char *what)
{
    if (!ok)
        pcrec_ctx_fail(cx, 0, "internal error: fallback table self-check: %s", what);
}

/* §1.9 THE TABLES' SELF-CHECK, run at the start of every compile in the
 * trace build: each label has a total walk; every cell an action reads is
 * stated (no row leaves an enumerated cell at its UNSTATED 0, and no ladder
 * cell reads ESEL_FORCED or PFLW_EXACT, the two values a ladder row never
 * holds and an omitted cell would); every row's `fof` is stated; the table's
 * attempt bound equals `COMPILE_MAX_ATTEMPTS`' hand formula; each rung
 * reason is written by exactly one row and one row carries a `ukw` cell; T2,
 * T3 and T4 end on a row that always applies. The bound check compares two
 * hand-written things; the independent half is the observed-attempt
 * assertion in `compile_driver`. */
static void fit_tables_selfcheck(Ctx *cx)
{
    const size_t n = sizeof fit_rungs / sizeof fit_rungs[0];
    for (unsigned l = FIT_L_SIZE; l <= FIT_L_OTHER; l <<= 1) {
        bool total = false;
        for (size_t i = 0; i < n; i++) {
            const FitRung *r = &fit_rungs[i];
            total |= (r->on & l) && r->applies == fit_always && !r->deny &&
                     !(r->degrading && r->fof == FIT_FOF_IN);
        }
        fit_check(cx, total, "an arrival label has no row that always applies");
    }
    int sel1 = 0, sizecap = 0, ukw = 0, first = 0;
    for (size_t i = 0; i < n; i++) {
        const FitRung *r = &fit_rungs[i];
        fit_check(cx, r->on && !(r->on & ~(unsigned)FIT_L_ALL), "a row's label mask is unstated");
        fit_check(cx, r->fof != FIT_FOF_UNSTATED, "a row's fof cell is unstated");
        fit_check(cx, r->repeat != FIT_REP_UNSTATED, "a row's repeat cell is unstated");
        fit_check(cx, r->ends_one_pass != FIT_OP_UNSTATED, "a row's ends_one_pass cell is unstated");
        fit_check(cx, r->sets.dd != FIT_DD_UNSTATED && r->sets.cr != FIT_CR_UNSTATED &&
                      r->sets.sdr != FIT_SDR_UNSTATED && r->sets.comp != FIT_COMP_UNSTATED,
                  "a row's sets cell is unstated");
        fit_check(cx, r->cells.esel[FIT_KEPT] != ESEL_FORCED &&
                      r->cells.esel[FIT_OFF] != ESEL_FORCED, "a row's esel cell is unstated");
        fit_check(cx, r->cells.pflw != PFLW_EXACT, "a row's pflw cell is unstated");
        sel1 += r->sets.cr == FIT_CR_TO_SEL1;
        sizecap += r->sets.cr == FIT_CR_TO_SIZECAP;
        ukw += r->ukw != NULL;
        first += r->cells.attrib_first;
    }
    fit_check(cx, sel1 == 1 && sizecap == 1, "a rung reason has no single writing row");
    /* [CHECKERS] U3 step 3 the attribution walk's first rule reads one row */
    fit_check(cx, first <= 1, "more than one row's cells outrank the attribution walk");
    fit_check(cx, ukw == 1, "UNROLL_K_WHY's ladder cell has no single row");
    fit_check(cx, fit_attempt_bound() == COMPILE_MAX_ATTEMPTS,
              "COMPILE_MAX_ATTEMPTS differs from the table's attempt bound");
    fit_check(cx, pflw_rows[sizeof pflw_rows / sizeof pflw_rows[0] - 1].applies == pflw_always,
              "T3's last row does not always apply");
    fit_check(cx, st_whys[sizeof st_whys / sizeof st_whys[0] - 1].applies == stw_always,
              "T4's last row does not always apply");
    pcrec_pf_admits_selfcheck(cx);
    /* B6: each listed axis is orders 1..n, every order carried by exactly one
     * cell and no cell outside them. */
    static const char *const fb_axes[] = { "engine-route", "size-term", "prefilter-lang" };
    for (size_t a = 0; a < sizeof fb_axes / sizeof fb_axes[0]; a++) {
        int nl = 0, total = 0;
        while (pcrec_fb_list_row(fb_axes[a], nl)) nl++;
        for (int o = 1; o <= 64; o++) {
            int m = 0;
            (void)fb_find(fb_axes[a], o, &m);
            fit_check(cx, m <= 1, "a listed order is carried by two cells");
            total += m;
        }
        fit_check(cx, nl > 0 && total == nl, "a listed axis has a gap or a stray order");
    }
}

/* §1.7's legal sequences, as their pairwise transitions (the second may
 * follow the first), asserted where the fired record grows. */
static const struct { FitAct prev, next; } fit_seq_legal[] = {
    { FIT_SEL1_COLLAPSE, FIT_SEL1_DROP },      /* the collapsed machine overflowed too */
    { FIT_SEL1_COLLAPSE, FIT_COLLAPSE },       /* critB1 m2: an F-B3 state, then the size cap */
    { FIT_COLLAPSE,      FIT_SEL1_COLLAPSE },  /* the collapsed prefilter overflowed a cap */
    { FIT_COLLAPSE,      FIT_DROP_PREFILTER },
    { FIT_DROP_ANCHORED, FIT_DROP_PREMUL },
    /* [LANDWALK] the walk dropped, the artifact still over its cap */
    { FIT_DROP_LANDMARK_WALK, FIT_DROP_ANCHORED },
    { FIT_DROP_LANDMARK_WALK, FIT_DROP_PREMUL },
    /* D164 B3 the end mark dropped, the artifact still over its cap */
    { FIT_DROP_END_MARK, FIT_DROP_ANCHORED },
    { FIT_DROP_END_MARK, FIT_DROP_PREMUL },
    { FIT_DROP_END_MARK, FIT_COLLAPSE },
    { FIT_DROP_END_MARK, FIT_DROP_PREFILTER },
    /* [REQRUN-VM] the VM-side handoff rows dropped: before the prefilter
     * drop on a hybrid that carried the re-entry, after it (or after a
     * [SEL-1] retry) on a VM-only attempt loop that carries them */
    { FIT_DROP_END_MARK, FIT_DROP_HANDOFF },
    { FIT_COLLAPSE,      FIT_DROP_HANDOFF },
    { FIT_DROP_HANDOFF,  FIT_DROP_PREFILTER },
    { FIT_DROP_PREFILTER, FIT_DROP_HANDOFF },
    { FIT_SEL1_COLLAPSE, FIT_DROP_HANDOFF },
    { FIT_SEL1_COLLAPSE, FIT_DROP_PREFILTER },   /* K278 the kept prefilter is itself too large */
    { FIT_SEL1_DROP,     FIT_DROP_HANDOFF },
    /* [RUN-POS-SET] K139 the islands dropped, the last VM rung: after any
     * cheaper VM rung or a [SEL-1] retry, the handoff and prefilter drops
     * included, and followed by nothing but `refuse` */
    { FIT_DROP_END_MARK, FIT_DROP_ISLANDS },
    { FIT_COLLAPSE,      FIT_DROP_ISLANDS },
    { FIT_SEL1_COLLAPSE, FIT_DROP_ISLANDS },
    { FIT_SEL1_DROP,     FIT_DROP_ISLANDS },
    { FIT_DROP_HANDOFF,  FIT_DROP_ISLANDS },
    { FIT_DROP_PREFILTER, FIT_DROP_ISLANDS },
    /* K177 the DFA declined after any of its own size rows, then the VM's
     * own rows on the retry */
    { FIT_DROP_END_MARK, FIT_DECLINE_DFA },
    { FIT_DROP_LANDMARK_WALK, FIT_DECLINE_DFA },
    { FIT_DROP_ANCHORED, FIT_DECLINE_DFA },
    { FIT_DROP_PREMUL,   FIT_DECLINE_DFA },
    { FIT_DECLINE_DFA,   FIT_DROP_HANDOFF },
    { FIT_DECLINE_DFA,   FIT_DROP_ISLANDS },
    /* [CHECKERS] U3 step 3 the lookaround DFA declined: the retry IS today's
     * compile, so any act a compile's first fired row may carry today can
     * follow it (DERIVED, dec_fallback.md §1.7): every act of a row but the
     * decline's own (ONCE; the retry is never product-bearing) */
    { FIT_DECLINE_PRODUCT, FIT_PROPAGATE },     { FIT_DECLINE_PRODUCT, FIT_TERM_NEXT },
    { FIT_DECLINE_PRODUCT, FIT_SEL1_COLLAPSE }, { FIT_DECLINE_PRODUCT, FIT_SEL1_DROP },
    { FIT_DECLINE_PRODUCT, FIT_DROP_COMPOUND }, { FIT_DECLINE_PRODUCT, FIT_UNROLL_RESCUE },
    { FIT_DECLINE_PRODUCT, FIT_COLLAPSE },      { FIT_DECLINE_PRODUCT, FIT_DROP_ANCHORED },
    { FIT_DECLINE_PRODUCT, FIT_DROP_PREMUL },   { FIT_DECLINE_PRODUCT, FIT_DROP_PREFILTER },
    { FIT_DECLINE_PRODUCT, FIT_REFUSE },        { FIT_DECLINE_PRODUCT, FIT_DROP_END_MARK },
    { FIT_DECLINE_PRODUCT, FIT_DROP_HANDOFF },  { FIT_DECLINE_PRODUCT, FIT_DROP_LANDMARK_WALK },
    { FIT_DECLINE_PRODUCT, FIT_DROP_ISLANDS },  { FIT_DECLINE_PRODUCT, FIT_DECLINE_DFA },
};
#endif

/* [DEC-FALLBACK] B3 a `sets` cell's state value: the value the cell names,
 * or `cur` when it KEEPs (an UNSTATED cell is `fit_tables_selfcheck`'s
 * refusal in the trace build). */
static unsigned char fit_cr_of(FitCrCell c, unsigned char cur)
{
    switch (c) {
    case FIT_CR_TO_NONE:    return CR_NONE;
    case FIT_CR_TO_SEL1:    return CR_SEL1;
    case FIT_CR_TO_SIZECAP: return CR_SIZECAP;
    case FIT_CR_UNSTATED: case FIT_CR_KEEP: break;
    }
    return cur;
}

static unsigned char fit_sdr_of(FitSdrCell c, unsigned char cur)
{
    switch (c) {
    case FIT_SDR_TO_ANCHORED:  return SDR_NO_ANCHORED;
    case FIT_SDR_TO_PREMUL:    return SDR_NO_PREMUL;
    case FIT_SDR_TO_PREFILTER: return SDR_NO_PREFILTER;
    case FIT_SDR_UNSTATED: case FIT_SDR_KEEP: break;
    }
    return cur;
}

/* [DEC-FALLBACK] B3 THE FIRED RECORD (§1.3), grown by the `sets` routine
 * when a retrying row fires: `fired` gains a `once` row's bit (the drop
 * notes read it), and an ATTRIBUTING row (a cell that is not PASS) is
 * appended, in firing order, to the record the attribution walk reads
 * backwards (`Ctx.fit_seq`). The trace build asserts §1.9's two invariants
 * here: a `once` row fires once, and the sequence is one of §1.7's. */
static void fit_record(const FitRung *r, RowState *rs)
{
    const unsigned bit = 1u << (unsigned)(r - fit_rungs);
    if (r->repeat == FIT_REP_ONCE) {
#ifdef PCREC_CAND_TRACE
        if (rs->fit_fired & bit) pcrec_fit_invariant_fail("fit-once", r->name, "fired twice", "compile_driver");
#endif
        rs->fit_fired |= bit;
    }
    if (r->cells.esel[FIT_KEPT] == ESEL_PASS && r->cells.esel[FIT_OFF] == ESEL_PASS) return;
#ifdef PCREC_CAND_TRACE
    if (rs->fit_nseq > 0) {
        const FitAct prev = rs->fit_seq_rows[rs->fit_nseq - 1]->act;
        bool legal = false;
        for (size_t i = 0; i < sizeof fit_seq_legal / sizeof fit_seq_legal[0]; i++)
            legal |= fit_seq_legal[i].prev == prev && fit_seq_legal[i].next == r->act;
        if (!legal)
            pcrec_fit_invariant_fail("fit-sequence", r->name, rs->fit_seq_rows[rs->fit_nseq - 1]->name, "compile_driver");
    }
#endif
    rs->fit_seq_rows[rs->fit_nseq] = r;
    rs->fit_seq_cells[rs->fit_nseq] = &r->cells;
    rs->fit_nseq++;
}

/* [DEC-FALLBACK] B1 THE FALLBACK TRACE (docs/design/dec_fallback.md §4.2 B1):
 * one `fallback` record per ARRIVAL at `compile_driver`'s recovery point, on
 * [START-TABLE] C1's `PCREC_CAND_TRACE_RECF`. The route is the arrival's
 * LABEL SET (§1.1, `nomem|overflow|size`, `other` when none is set);
 * the row is the T1 row today's code took, followed by the POST-ROW state
 * tuple: `dd` (`dfa_disabled`), `cr` (`collapse_reason`), `sdr`
 * (`size_drop_rung`), `fo` (the ladder's two OR'd flag bits as they stand in
 * `defo.flags`), the carry (`ovw`, the `[SEL-1]` `overflow_why` once
 * `dfa_disabled` makes it valid; `sc`, the size-cap figures), the latch
 * (`dfa_was_engine`/`budget_fallback`) and `restart` (the size term
 * restarted). It reads `compile_driver`'s locals BY NAME, so it is used only
 * there, and after a row's writes so the tuple is the state the next attempt
 * starts from (a row that writes nothing, `nomem`/`refuse`, may
 * print before its action). Trace build only: the default build expands
 * `FIT_TRACE` to nothing and evaluates none of it. */
#ifdef PCREC_CAND_TRACE
static const char *const fit_trace_label_names[8] = {
    "other",           "size",           "overflow",           "overflow|size",
    "nomem",           "nomem|size",     "nomem|overflow",     "nomem|overflow|size",
};

/* The arrival's label set, from the flags the failing attempt left in `cx`. */
static const char *fit_trace_labels(const Ctx *cx)
{
    unsigned nomem = 0;
    switch (cx->cause) {
    case PCREC_CAUSE_INTERNAL: return "internal";
    case PCREC_CAUSE_UNREAD:   return "unread";
    case PCREC_CAUSE_NOMEM:    nomem = 4u; break;
    case PCREC_CAUSE_NONE:
    case PCREC_CAUSE_DECLINED:
    case PCREC_CAUSE_REFUSED:  break;
    }
    return fit_trace_label_names[nomem |
                                 (cx->dfa_overflowed  ? 2u : 0u) |
                                 (cx->size_cap_refused ? 1u : 0u)];
}

#define FIT_TRACE(cxp, row, restart, site)                                     \
    PCREC_CAND_TRACE_RECF("fallback", fit_trace_labels(cxp), site,             \
        "%s dd=%d cr=%d sdr=%d fo=%#llx xo=%#x ovw=%s sc=%llu/%llu latch=%d/%d "      \
        "restart=%d", (row), (int)rs->dfa_disabled, (int)rs->collapse_reason,  \
        (int)rs->size_drop_rung,                                               \
        (unsigned long long)pcrec_flags_masked(rs->flags, PCREC_NO_PREFILTER), \
        pcrec_xset_word(rs->xdeny),                                            \
        rs->dfa_disabled ? rs->overflow_why : "-",                             \
        rs->size_cap_bytes, rs->size_cap_limit,                                \
        (int)rs->dfa_was_engine, (int)rs->budget_fallback, (int)(restart))
#else
#define FIT_TRACE(cxp, row, restart, site) ((void)sizeof("" site))
#endif

/* [ARENA-SCOPES] F4 ([K163], D-4's order): a part's forms string, copied to
 * the HEAP through the part compile's own channel (`cx`, never the walk's)
 * and stored into the walk's arena hold `*hold` the moment it exists, so the
 * enclosing compile's arena owns it and no refusal falls between its birth
 * and its owner. Exactly `strlen(s) + 1` bytes. */
static const char *part_forms_copy(Ctx *cx, void **hold, const char *s)
{
    size_t n = strlen(s) + 1;
    char *p = malloc(n);
    if (!p) pcrec_ctx_nomem(cx);
    memcpy(p, s, n);
    *hold = p;
    return p;
}

/* A part's decision rows, copied as one heap block (the rows, then their
 * strings) under `part_forms_copy`'s ownership rule; marks, which are places
 * and no stamps, are left behind. */
static const PcrecDecision *part_decs_copy(Ctx *cx, void **hold)
{
    size_t n = 0, bytes = 0;
    for (const PcrecDecision *d = cx->job->decs; d; d = d->next)
        if (d->stamp) { n++; bytes += strlen(d->stamp) + strlen(d->value) + 2; }
    if (!n) return NULL;
    PcrecDecision *row = malloc(n * sizeof *row + bytes);
    if (!row) pcrec_ctx_nomem(cx);
    *hold = row;
    char *s = (char *)(row + n);
    size_t k = 0;
    for (const PcrecDecision *d = cx->job->decs; d; d = d->next) {
        if (!d->stamp) continue;
        const size_t a = strlen(d->stamp) + 1, b = strlen(d->value) + 1;
        memcpy(s, d->stamp, a);
        memcpy(s + a, d->value, b);
        row[k] = (PcrecDecision){ s, s + a, k + 1 < n ? &row[k + 1] : NULL };
        s += a + b;
        k++;
    }
    return row;
}

/* The site a `decline-product` arrival names: its recorded `decline_kinds[]`
 * row's (`lb`/`cells` for sites A and B), or NULL for an emitted-size
 * arrival, which records no row. Read before `job_cleanup`. */
static const char *look_decline_site(const Ctx *cx)
{
    return cx->dfa_overflowed ? pcrec_decline_site(cx) : NULL;
}

/* THE `sets` ROUTINE (§1.3): writes what row `r`, taken on the failed attempt
 * `cx`, leaves for the attempts after it. It is the one writer of the rows'
 * state (`RowState`, whose comment says why it can reach nothing else). Called
 * before `job_cleanup`, which frees the figures a row CARRIES and those the
 * FIRST-overflow LATCH reads. The size term's restart is the driver's. */
static void fit_row_write(const FitRung *r, Ctx *cx, RowState *rs)
{
    const FitSets *w = &r->sets;
    if (w->carry & FIT_CARRY_OVW)
        memcpy(rs->overflow_why, cx->dfa_overflow_why, sizeof rs->overflow_why);
    if (w->carry & FIT_CARRY_SIZECAP) {
        rs->size_cap_bytes = cx->size_cap_bytes;
        rs->size_cap_limit = cx->size_cap_limit;
    }
    /* K177 the declined DFA's figures, as the reason the retry's
     * selection gives for the VM (`forces_dfa_overflow` reads it,
     * `<PREFIX>_ENGINE_WHY`): the size row's counterpart of the
     * overflow text `FIT_CARRY_OVW` copies. */
    if (w->carry & FIT_CARRY_SIZEWHY)
        snprintf(rs->overflow_why, sizeof rs->overflow_why,
                 "dfa over the emitted-size cap: %llu bytes (limit %llu)",
                 cx->size_cap_bytes, cx->size_cap_limit);
    /* [CHECKERS] U3 step 3 the declined lookaround DFA's WHY, from the
     * arrival's DATA: an overflow-labelled arrival is its recorded
     * `decline_kinds[]` row rendered with this prefix (sites A and B
     * are that table's `lookaround-cells` row), a size-labelled one
     * (no recorded row) the attempt's emitted-size figures. */
    if (w->carry & FIT_CARRY_LOOKWHY) {
        if (look_decline_site(cx))
            pcrec_decline_render(cx, rs->look_why, sizeof rs->look_why, "lookaround DFA: ");
        else
            snprintf(rs->look_why, sizeof rs->look_why,
                     "lookaround DFA: emitted size %llu > %llu bytes",
                     cx->size_cap_bytes, cx->size_cap_limit);
    }
    /* the trace's one `decline=product` line, where the row FIRES
     * (r197 F10: not inside the carry, so a row that carries nothing
     * still names its site) */
    if (r->act == FIT_DECLINE_PRODUCT) {
        const char *dsite = look_decline_site(cx);
        pcrec_build_trace_decline(dsite ? dsite : "size");
    }
    /* [OPT-4] READ BEFORE `job_cleanup`, and only on the FIRST
     * overflow: `dfa_disabled` false means this attempt still had
     * the DFA in selection, so `fit.chosen` is the role it was
     * about to play. On a later rung the DFA is excluded outright
     * and the answer would always be ENGM_VM — which is why this
     * is latched rather than recomputed. */
    if (w->latch && !rs->dfa_disabled) {
        if (cx->job) rs->dfa_was_engine = cx->job->fit.chosen == ENGM_DFA;
        rs->budget_fallback = cx->dfa_overflow_is_budget;
        rs->nfa_cap_arrival = cx->dfa_overflow_nfa_cap;
    }
    if (w->dd == FIT_DD_SET) rs->dfa_disabled = true;
    rs->collapse_reason = fit_cr_of(w->cr, rs->collapse_reason);
    rs->size_drop_rung = fit_sdr_of(w->sdr, rs->size_drop_rung);
    if (w->comp == FIT_COMP_OFF) rs->comp_state = COMP_OFF;
    pcrec_deny_write_apply(&rs->flags, &rs->xdeny,
                           &(const PcrecDenyWrite){ w->flags_or, w->xdeny_or });
    fit_record(r, rs);
}

/* [ART-SIZE] Three times an emitted-size cap: how far past it an attempt that
 * cannot ship may write before it stops. SATURATING, because this is a RAISE
 * and a raise must never make a build fail that would have succeeded
 * (`limits.md` §8's promise; r42 critic-sem S1). Unsaturated, `3 * cap` wraps
 * in uint64 for any `--max-emit-bytes` above ULLONG_MAX/3: the bound became 2,
 * every ladder trial aborted at its first append, and the term fell through
 * to the default K where the CODE cap refused a pattern that compiles with no
 * flag at all. */
static uint64_t size_stop_bound(uint64_t cap)
{
    return cap > UINT64_MAX / 3u ? UINT64_MAX : 3u * cap;
}

/* [ART-SIZE] Can the unroll ladder help this attempt at all? A VM program
 * with a counter loop, whose unroll factor the caller left alone and did not
 * deny. (The size threshold is the caller's own test.) */
static bool size_term_applies(const Ctx *cx, const pcrec_options *o)
{
    return cx->job->fit.chosen == ENGM_VM && o->unroll_k == 0 &&
           !pcrec_flags_has(o->flags, PCREC_NO_SIZE_TERM) &&
           (cx->job->vm_rungs & 0x10u) != 0;
}

/* K207 Would a smaller unroll factor make this refused attempt's artifact
 * smaller, enough to matter? Asked only after a refusal, of any limit a size
 * refusal records. Not where the text no factor changes, the tables, is over
 * the source limit by itself (`total` - `code`, both 0 when not measured). */
static bool unroll_could_fit(Ctx *cx, const pcrec_options *o, size_t code, size_t total)
{
    return cx->size_ref.kind != SIZE_REF_NONE && cx->job && cx->job->fit.chosen == ENGM_VM &&
           cx->job->vm_unroll_helps && o->unroll_k != 1 &&
           total - code <= pcrec_limit_value(cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES));
}

/* K207 The first factor the ladder tries after this refusal, as an index of
 * SIZE_TERM_LADDER. A program refused for its save slots is one whose slot
 * lists no size stop bounds, and a factor in the middle can number them and
 * then need several GB to write them: only the last factor, which writes the
 * fewest copies, is tried. */
static int size_ladder_first(const Ctx *cx)
{
    return cx->size_ref.kind == SIZE_REF_SLOTS ? SIZE_TERM_LADDER_N - 1 : 0;
}

/* Starts a ladder run at `first`: the factors before it are out, untried. */
static int size_ladder_skip(int *k, bool *ok, int first)
{
    for (int i = 0; i < first; i++) {
        k[i + 1] = SIZE_TERM_LADDER[i];
        ok[i + 1] = false;
    }
    return first;
}

/* K207 THE LATE LADDER's STARTING STATE: the cross-attempt state at the first
 * VM attempt that was refused with no ladder run behind it, kept so that the
 * ladder can answer that attempt AFTER every row that keeps the default factor
 * has failed. In that order a pattern that a row rescues keeps the artifact it
 * has always had. The rows' state is kept whole: a VM row can bring the DFA
 * back (a restarted hybrid builds its prefilter again, and that can overflow),
 * so no cell is settled once a VM attempt has run. */
typedef struct {
    bool               armed;
    RowState           rows;
    bool               ok;              /* the attempt completed: sizes below are real */
    size_t             code, total, nodes, whylen;
    long long          fc;
    SubjectReach       sc;
    int                first;           /* `size_ladder_first` */
} LateLadder;

/* K207 The byte limits whose raising would let some attempt this compile was
 * allowed to ship have shipped. */
typedef struct { bool code, source; } SizeRaise;

/* Adds a byte-limit refusal to `r`: one whose program was within every other
 * limit, and, at a ladder rung, declared what the default does. */
static void size_raise_note(SizeRaise *r, const Ctx *cx, bool capacity_ok)
{
    const SizeRefusal *const f = &cx->size_ref;
    if (!(f->code || f->source) || !cx->job || !capacity_ok) return;
    if (cx->job->fit.chosen == ENGM_VM && !cx->job->vm_nodes_fit) return;
    r->code |= f->code;
    r->source |= f->source;
}

/* How a run whose byte-limit refusals are `r` ends (`RunEnd`). */
static RunEnd size_run_end(const SizeRaise *r)
{
    return r->code || r->source ? RUN_OVER_BYTES : RUN_REFUSED;
}

/* K207 THE COMPILE'S LAST WORD on a size refusal: its text again, with the
 * advice that is known to help. `unroll`: a factor that was seen to fit, or 0.
 * A refusal by a byte limit names the limits its own attempt crossed; any
 * other, those a smaller factor or another form crossed. */
static void size_refusal_final(pcrec_error *err, const SizeRefusal *ref, bool own_raise,
                               const SizeRaise *any, int unroll)
{
    if (!err || ref->kind == SIZE_REF_NONE) return;
    SizeAdvice h = { unroll, any->code, any->source };
    if (own_raise) { h.code = ref->code; h.source = ref->source; }
    size_refusal_text(err->msg, sizeof err->msg, ref, h);
}

/* K207 What a ladder run that shipped nothing says to the caller: the largest
 * factor below the default whose measured artifact fits both limits although
 * the term did not take it (it declares less capacity, or `--size-cap=refuse`
 * denies the rescue), or 0. A factor that is over a byte limit and otherwise
 * eligible is added to `r`: with that limit raised it would have shipped. */
static int size_ladder_advice(const int *k, const bool *ok, const size_t *code,
                              const size_t *total, const long long *fc, const SubjectReach *sc,
                              int n, unsigned long long cap_code,
                              unsigned long long cap_total, SizeRaise *r)
{
    int unroll = 0;
    for (int i = 1; i < n; i++) {
        if (!ok[i]) continue;
        const bool over_code = code[i] > cap_code, over_total = total[i] > cap_total;
        if (!over_code && !over_total) {
            if (!unroll) unroll = k[i];
        } else if (size_term_capacity_holds(fc, sc, i)) {
            r->code |= over_code;
            r->source |= over_total;
        }
    }
    return unroll;
}

/* K288 A ladder run is over: keeps in the compile's own object the factor it
 * saw fit. The run may end here (`one_pass_over`) and the next one, whose text
 * is a little larger, find none: its refusal still names this one, which the
 * caller's `--unroll` builds as the ended run did. A run at a returned `--tune`
 * position says nothing, since the refusal is the asked position's. */
static void size_ladder_seen(CompileRun *run, const int *k, const bool *ok,
                             const size_t *code, const size_t *total,
                             const long long *fc, const SubjectReach *sc, int n,
                             unsigned long long cap_code, unsigned long long cap_total)
{
    SizeRaise unread = { false, false };
    const int fits = size_ladder_advice(k, ok, code, total, fc, sc, n,
                                        cap_code, cap_total, &unread);
    if (!run->tune_returned && fits > run->unroll_seen) run->unroll_seen = fits;
}

/* K288 Is one probe more owed before a refusal that names no factor? After a
 * one-pass run, whose text is the smaller one: `--unroll=1` starts with such a
 * run too, so the probe is that run's first attempt, at `K` = 1. Not where a
 * ladder has already seen a factor fit, and not at a returned `--tune`
 * position, whose refusal nobody reads. */
static bool probe_owed(const CompileRun *run, int user_k)
{
    return run->after_one_pass && !run->tune_returned && !run->unroll_seen && user_k != 1;
}

/* [M4.5c] DD-8's listing describes a VM PROGRAM, and a DFA artifact has none
 * (its transition table is already readable, engine_m4.md S10), so `--emit-ir`
 * on one is refused, naming why the compile is a DFA and an action that gives
 * a VM program. The CAUSE is read off what the compiler recorded, never
 * assumed (K188, K180); first match:
 *   island   the route the `island` row took (r231 F3: its advice is `(?aW)`,
 *            since --engine=vm is refused on that route, so it comes first)
 *   never    a pattern no subject matches, which can also promise live slots
 *   dead     the `captures` row's verdict: slots, none of which can be set
 *   fixed    the same row: every slot is unset or counted from the match span
 *   moving   the same row: the caller asked for the DFA, whose finish walks the
 *            match again for the slots that are at no fixed place
 *   none     the same row: no slot at all
 * Any other verdict on a DFA artifact is a compiler defect: a slot only the VM
 * can track excludes the DFA. Each text stays inside pcrec_error.msg's 256 bytes. */
static bool irr_island(const Ctx *cx) { return cx->island_route; }
static bool irr_never(const Ctx *cx)
{
    return pcrec_fact_never_matches((Ctx *)cx) == PF_NEVER_MACHINE;
}
static bool irr_dead(const Ctx *cx) { return cx->job->fit.caps_verdict == CAPV_DEAD; }
static bool irr_fixed(const Ctx *cx) { return cx->job->fit.caps_verdict == CAPV_FIXED; }
static bool irr_moving(const Ctx *cx) { return cx->job->fit.caps_verdict == CAPV_MOVING; }
static bool irr_none(const Ctx *cx) { return cx->job->fit.caps_verdict == CAPV_NONE; }
#define IR_REFUSAL(ENGINE, CAUSE, ACTION)                                    \
    "--emit-ir lists a VM program; this pattern compiles to the " ENGINE     \
    " because " CAUSE ". " ACTION " for the VM program"
static const struct {
    bool (*when)(const Ctx *cx);
    const char *text;
} ir_refusals[] = {
    { irr_island, IR_REFUSAL("character-stepped DFA",
                             "it has a word boundary over the Unicode word "
                             "set, which the VM cannot read yet",
                             "Restrict the word set with (?aW) and pass "
                             "--engine=vm") },
    { irr_never,  IR_REFUSAL("DFA engine", "it matches nothing",
                             "Pass --engine=vm") },
    { irr_dead,   IR_REFUSAL("DFA engine",
                             "every capture slot it promises is permanently "
                             "UNSET (every group is under a zero-count repeat "
                             "or in a DEFINE group; calls set none)",
                             "Pass --engine=vm") },
    { irr_fixed,  IR_REFUSAL("DFA engine",
                             "every capture slot it promises is UNSET or a "
                             "fixed distance from the match's start or end",
                             "Pass --engine=vm") },
    { irr_moving, IR_REFUSAL("DFA engine",
                             "--engine=dfa was passed, and a second walk over "
                             "the match finds its capture slots",
                             "Pass --engine=vm") },
    { irr_none,   IR_REFUSAL("DFA engine",
                             "it promises no capture slots and nothing in it "
                             "needs the VM", "Pass --engine=vm") },
};

/* Refuses a listing of `cx`'s finished attempt, a DFA artifact. */
__attribute__((noreturn)) static void ir_refuse(Ctx *cx)
{
    for (size_t i = 0; i < sizeof ir_refusals / sizeof ir_refusals[0]; i++)
        if (ir_refusals[i].when(cx)) pcrec_ctx_fail(cx, 0, "%s", ir_refusals[i].text);
    pcrec_ctx_fail(cx, 0, "internal error: --emit-ir met a DFA artifact with "
                   "captures verdict %d", (int)cx->job->fit.caps_verdict);
}

/* THE PIPELINE, and the compile's FAIL `setjmp`: parse -> altcls -> discharge
 * atomic -> compose (`--source` only) -> call graph -> select engine ->
 * postresolve -> NFA -> DFA(s) -> emit, wrapped in a BOUNDED ONE-SHOT
 * RETRY loop (`COMPILE_MAX_ATTEMPTS = 2`). A failed attempt's `pcrec_ctx_fail`
 * lands in the catch branch here; if it was an `auto`-route DFA overflow
 * ([SEL-1]) or an emitted-size-cap refusal with `Job.anchored_ok`/premul
 * available ([K53-SELRETRY]), the WHOLE pipeline reruns once more with one
 * more bit set (`dfa_disabled`, `size_drop_rung`) rather than a second,
 * local recovery point — a compile has exactly one FAIL `setjmp` (an optional
 * DFA build's DECLINE frame receives only that build's declines) and this is
 * how it is reused. `pcrec_compile` and `pcrec_emit_ir` are both thin
 * callers of this one function, differing in whether the emitted C is kept
 * or thrown away, per engine_m4.md §10's "a listing describes a compile
 * that really happened" guarantee.
 *
 * THE DESCRIBE STOP ([VLOOKBEHIND] stage 2, vlookbehind.md §6.2.4): a
 * non-NULL `describe_ncap` is `pcrec_count_groups`' route. The attempt runs
 * the compile's own passes through `pcrec_postresolve`, so its refusal set is
 * the compile's by construction (a deferred lookbehind is judged there), then
 * writes the parser's group count and returns, emitting nothing (`out` may
 * be NULL). Every pre-parse resolution still runs: each either can refuse a
 * pattern (and the describe contract is the compile's refusal set) or is
 * cheap and read only by emission, and splitting them would be a second
 * list of what a compile checks. Captures stay OFF on this route (the count
 * is the parser's either way, and `pcrec_bref_resolve` keeps every `A_CAP` a
 * reference or call names).
 *
 * IT STOPS EARLY, BEFORE `pcrec_callgraph_build`, WHEN NO LOOKBEHIND IS
 * DEFERRED (r146 COMPLEXITY-4: the call graph's n x n arrays made a
 * lookbehind-free `--count-groups` quadratic in its call targets, 0.3 s at
 * 6,000). THE PROOF THAT THE EARLY STOP LOSES NO REFUSAL, by grep of every
 * non-internal `pcrec_ctx_fail` in the passes it skips (src/opt, src/facts,
 * src/ir; r146 vlbfix report): the route's inputs are FIXED — default
 * options (engine auto, no flag bits), the byte encoding, no `.rxt`
 * definitions, no compose or derive hook — and under them
 *   - `pcrec_callgraph_build` refuses only a DELIVERING call, which names an
 *     `.rxt` definition (`(?&=n)` naming a group is refused at parse);
 *   - `pcrec_select_engine` refuses only an engine override, a prefilter
 *     flag, the `island` row, whose context set exceeds the encoding's
 *     one-byte range (impossible under `byte`), or a program with an `&`
 *     ([CHECKERS] U7b, `span_refuse`), which is why one takes the later stop.
 *     THE EXCEPTION there is the live capture: captures are off on this
 *     route, so `(a)&b` is judged as under `--no-captures` (cli.md §2.13);
 *   - the facts seal, possessify, revdet and mrl raise internal errors only;
 *   - `pcrec_postresolve` judges deferred lookbehinds, and there are none.
 * A pass added between parse and `pcrec_postresolve` that can refuse a
 * pattern under these inputs moves this stop or its condition.
 *
 * ONE RUN, EVERY ATTEMPT BOUNDED (K151, K196). A VM attempt stops once a lower
 * bound of its size is past three times a limit (`pcrec_size_floor`) or its
 * program is past the node limit (`pcrec_size_stop_nodes`), so what a limit
 * refuses is refused in memory the limit bounds. A stopped attempt has a
 * reason, a figure that is a lower bound, and its declared capacity; it never
 * has sizes, and nothing that ships is chosen by the ones it lacks.
 *
 * `this_run` says which run of the compile this is and is told how it ended
 * (`compile_fitted`, below, is the one caller). */
static int compile_driver(const char *pattern, const pcrec_options *opt,
                          pcrec_output *out, pcrec_error *err, char **ir_out,
                          const RxtDefs *defs, PcrecComposeFn compose,
                          PcrecFactsHook facts_hook,
                          const PcrecEmitIn *emit_in, int *describe_ncap,
                          CompileRun *this_run)
{
    cause_say(emit_in, PCREC_CAUSE_NONE);
    this_run->end = RUN_REFUSED;
    this_run->lost_match_here = this_run->match_here_searches = false;
    pcrec_options defo;
    pcrec_default_options(&defo);
    if (opt) defo = *opt;   /* local copy: keeps params setjmp-safe */
    /* [FLAG-DEMOTE] F18 (map 2): a bit with no lib/pcrec.h key (a FREED
     * position an old caller still sets) is ignored at intake, so it never
     * reaches a reader or `rx_info.flags`. A default word has only defined
     * bits, so this moves no default byte. */
    defo.flags = pcrec_flags_masked(defo.flags, PCREC_FLAGS_KNOWN);
    /* [FLAG-DEMOTE] THE ATTEMPT'S INTERNAL DENY KEYS (map 1.3), built here
     * beside `defo` and copied into every attempt's `Ctx`: the test lever
     * (`--harness=no-<axis>`), a compound part's carried set, then the dial
     * (below) and the size-cap ladder (the recovery point) add to it. */
    RowState *const volatile rs = &this_run->rows;   /* volatile: never written again, and -Wclobbered cannot see it */
    memset(rs, 0, sizeof *rs);
    if (emit_in) {
        rs->xdeny = pcrec_xset_or(rs->xdeny, emit_in->xdeny);
        if (emit_in->harness) rs->xdeny = pcrec_xset_or(rs->xdeny, emit_in->harness->xdeny);
    }
    if (out) memset(out, 0, sizeof(*out));
    if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }

    /* [OPT-DIAL] THE DIAL IS APPLIED ONCE, HERE, BEFORE ANY PASS RUNS.
     *
     * It is REFUSED rather than clamped: a clamp would let a caller believe
     * they had asked for a position the artifact does not have, and the
     * whole point of `<PREFIX>_TUNE` is that an artifact says how it was
     * built. The CLI refuses the same value with its own wording; this is
     * the LIBRARY's guard, and it exists because `pcrec_options.tune` is a
     * plain `int` that any caller can set to anything.
     *
     * THE DENY WRITE IS OR'D, NEVER ASSIGNED. A test lever's denial at
     * `+1` is kept — the dial sets a
     * policy and does not revoke an explicit request. The two VALUE cells
     * are NOT applied here: each is read at the site that spends it
     * (`size_term_choose`'s bar and the ladder's trigger below;
     * `emit_vm.c`'s entry-chain term), because that site is where the
     * built-in default the em-dash sentinel falls back to already lives. */
    if (!pcrec_tune_valid(defo.tune)) {
        if (err)
            snprintf(err->msg, sizeof(err->msg),
                     "invalid tune position %d (the dial is -2..2)", defo.tune);
        return -1;
    }
    {
        const PcrecDenyWrite tdw = pcrec_tune_deny(defo.tune);
        pcrec_deny_write_apply(&defo.flags, &rs->xdeny, &tdw);
    }
    /* [ENTRY-TABLE] E1 the part-layout controls are three closed value sets
     * (lib/pcrec.h); a value outside one is a malformed option, refused like
     * an out-of-range `tune`, never read as some layout. */
    if (defo.part_inline_rank < PCREC_PART_RANK_UNSET ||
        defo.part_inline_rank > PCREC_PART_RANK_MEASURED ||
        defo.part_residual < PCREC_PART_UNSET || defo.part_residual > PCREC_PART_INLINE ||
        (defo.part_layout >> (2u * PCREC_PART_NCLASS)) != 0) {
        if (err)
            snprintf(err->msg, sizeof(err->msg),
                     "invalid part-layout control (part_inline_rank %d, "
                     "part_residual %d, part_layout 0x%x)",
                     defo.part_inline_rank, defo.part_residual,
                     (unsigned)defo.part_layout);
        return -1;
    }
    /* [COVER-CAP] stage 2: the window search's width is 0 (the built-in
     * default) or a legal width; refused like an out-of-range `tune`, so
     * C15 (src/gen/known.c `cc_fits`) reads a legal value or 0. */
    if (defo.window_search_width < 0 ||
        defo.window_search_width > PCREC_ANCHORED_MAX_STATES - 1) {
        if (err)
            snprintf(err->msg, sizeof(err->msg),
                     "invalid window_search_width %d (1..%d, or 0 for the "
                     "built-in default)",
                     defo.window_search_width, PCREC_ANCHORED_MAX_STATES - 1);
        return -1;
    }
    /* RAISE-ONLY-FAMILY (r197 F1b): a raise-only `max_*` member below its
     * built-in is a malformed option for a library caller exactly as for the
     * CLI (one declaration, src/core/raise_only.def), so no caller can
     * manufacture a refusal or a fallback with one. */
    {
        char rmsg[sizeof err->msg];
        if (pcrec_raise_only_check(&defo, rmsg, sizeof rmsg)) {
            if (err) snprintf(err->msg, sizeof(err->msg), "%s", rmsg);
            return -1;
        }
    }

    /* [K79] THE EMITTERS SEE THE PLACEHOLDER, NEVER THE CALLER'S PREFIX
     * (core/internal.h, PCREC_PREFIX_PLACEHOLDER): every length measured
     * below — the entry-shape knee, the size term's trigger, ladder and
     * caps — is then the text at a canonical prefix length, so no selection
     * can depend on what the caller named the matcher. The real spelling is
     * put back on the finished text at the prefix render. Set once, before the
     * first `setjmp`, and never written again. */
    const char *const user_prefix = defo.prefix;
    defo.prefix = PCREC_PREFIX_PLACEHOLDER;
    /* [COMPOUND] PART MODE (compound.md §A.5): the emitters see the
     * placeholder plus `__<role>`, a fixed length, so K79's invariant holds
     * per part; the render then writes `<prefix>__<role>`. The role was
     * checked by `pcrec_compile_part` (`pcrec_comp_part_check`). */
    char part_prefix[sizeof PCREC_PREFIX_PLACEHOLDER + 2 + PCREC_PART_ROLE_MAX];
    if (emit_in && emit_in->part_role) {
        snprintf(part_prefix, sizeof part_prefix, "%s__%s",
                 PCREC_PREFIX_PLACEHOLDER, emit_in->part_role);
        defo.prefix = part_prefix;
    }
    /* [K100] the caller's `--unroll=K` (0: none), which the size term's
     * ladder and FINAL attempts overwrite in `defo.unroll_k` and a
     * restarting row's `sets` routine puts back. */
    const int user_unroll_k = defo.unroll_k;
    pcrec_options hopt;   /* the facts hook's real-prefix view, filled there */

    /* [REL-1.11] THE ENABLED FEATURE SET, RESOLVED ONCE, HERE — before the
     * retry loop, the same altitude as the tune validation just above.
     * `opt->features` is the same spec vocabulary the CLI's `--features`
     * accepts, applied via the PURE `pcrec_enabled_resolve_spec`
     * (src/parse/enabled.c) — no global write, which is the whole D19
     * argument: two concurrent `pcrec_compile()` calls asking for
     * different specs cannot race, because neither ever touches shared
     * state. The result is copied onto EVERY retry attempt's `Ctx` below
     * (`cx.enabled_features`/`enabled_label`/`enabled_modules`), never
     * re-resolved per attempt.
     *
     * NULL MEANS "NO REQUEST", NOT "std1" — a DELIBERATE NARROWING of the
     * plan row's own text ("NULL = the default resolution [std1], exactly
     * as a bare CLI invocation"), recorded here because it is a real
     * deviation with real evidence, not an oversight. D37's own addendum
     * (docs/dev/decisions.md) states as settled fact that "a library
     * caller ... runs at the raw enabled mask, which is EMPTY ... and
     * tests/registry RELIES ON THIS (pcre2_check.c compiles at the empty
     * set by construction and is FLIP-IMMUNE)". Measured: dozens of call
     * sites across tests/registry/{pcre2_check,registry_check}.c and
     * tests/registry/definitions_{check,oracle_gen}.c call
     * `pcrec_compile()`/build a `Ctx` directly with default (NULL)
     * options and depend on an EMPTY gate — several of them installing a
     * DIFFERENT non-empty set into the (still-live, for OTHER consumers)
     * process-global first and asserting the compile reflects it. Making
     * NULL resolve to "std1" here would silently flip every one of those
     * closed-gate assumptions (`\d` stops being refused, etc.) with no
     * way to find every affected call site short of migrating the whole
     * suite off the global-install idiom — exactly what D37's addendum
     * flags as the re-opened question this promotion answers. The CLI
     * achieves full bare-invocation parity WITHOUT this: it resolves
     * `features ? features : pcrec_default_features` itself and always
     * assigns the resolved value to `opt.features` (cli/main.c) — it
     * never leaves the field NULL — so `pcrec_compile()`'s NULL branch is
     * reached only by a DIRECT library/test caller, where "no request"
     * preserving today's raw default is the conservative, backward-
     * compatible answer. A caller that explicitly wants the CLI's
     * bare-invocation default passes `pcrec_default_features` (or
     * `"std1"`) as `opt.features` itself — one line, not a trap. See
     * docs/dev/lanes/libfeat_report.md for the full evidence. */
    unsigned feat_mask = 0;
    char feat_label[24] = "none";
    char feat_modules[512] = "";
    if (defo.features) {
        char ferr[256];
        if (pcrec_enabled_resolve_spec(defo.features, &feat_mask, feat_label,
                                        sizeof feat_label, feat_modules,
                                        sizeof feat_modules, ferr,
                                        sizeof ferr) != 0) {
            if (err)
                snprintf(err->msg, sizeof(err->msg), "%s", ferr);
            return -1;
        }
    }
    /* [INLINE-C] stage 2 THE INVOKER'S CODE GRANT (inline_c.md §5.1): the
     * `code-<lang>` modules `allow_code` names join the MASK only, through
     * a resolver the `features` vocabulary cannot reach, so the label and
     * the rendered module list (`PCREC_FEATURE_SET`/`_MODULES`) stay the
     * requested features and move for no artifact. */
    {
        unsigned grant = 0;
        char gerr[256];
        if (pcrec_code_grant_resolve(defo.allow_code, &grant, gerr,
                                     sizeof gerr) != 0) {
            if (err) snprintf(err->msg, sizeof(err->msg), "%s", gerr);
            return -1;
        }
        feat_mask |= grant;
        /* A `code-header` line is code (§3.3): its language must be granted
         * as a segment's must, segment or no segment. */
        for (int i = 0; emit_in && i < emit_in->ncode_headers; i++) {
            const PcrecCodeHeader *h = &emit_in->code_headers[i];
            const PcrecCodeLang *L = pcrec_code_lang_by_tag(h->lang,
                                                            strlen(h->lang));
            if (!L || !(grant & L->feature)) {
                if (err) pcrec_message_fit(err->msg, sizeof(err->msg),
                                  "code-header %s %s requires module "
                                  "'code-%s', which only the command-line "
                                  "option --allow-code=%s (or the library's "
                                  "allow_code member) enables",
                                  h->lang, h->header, h->lang, h->lang);
                return -1;
            }
        }
    }
    /* [XARCH-DEV] P1 THE CPU TARGET SET: every token through the kit's
     * parser, before any pass runs; the kit's refusal text, unchanged. */
    {
        char terr[256];
        if (pcrec_memfn_simd_check(defo.flags, defo.memfn_simd, terr,
                                   sizeof terr) != 0) {
            if (err) snprintf(err->msg, sizeof(err->msg), "%s", terr);
            return -1;
        }
    }
    /* [UCP] O-71: the encoding's implied modules join the MASK only. The
     * label and the rendered module list stay the REQUESTED set, which is what
     * `PCREC_FEATURE_SET`/`PCREC_FEATURE_MODULES` stamp — so no artifact moves;
     * the implication is a function of `rx_info.encoding`, stamped already.
     * An unknown encoding is refused later, by name, where it always was. */
    {
        const PcrecEnc *fe = pcrec_enc_by_id(defo.encoding);
        if (fe) feat_mask |= fe->implied_features;
    }

    rs->flags = defo.flags;
    rs->comp_state = (emit_in && (emit_in->part_role || emit_in->req)) || ir_out
                         ? COMP_OFF : COMP_WALK;
    /* [OPT-RETRY-REUSE] THE MACHINE MEMO, one per compile and lent to every
     * attempt (src/opt/dfamemo.c): a rung that changes nothing a machine is
     * built from gets the machine back instead of rebuilding it. Freed at
     * every exit below this line. Not `volatile` for `st_k[]`'s reason: an aggregate whose address is taken lives in memory,
     * and nothing here is cached in a register across the `setjmp`. */
    DfaMemo dmemo;
    memset(&dmemo, 0, sizeof dmemo);
    /* [WINDOW-E1] F-5 the queries every finished attempt consulted
       (`Ctx.find_union`): the knowledge stamp is their union */
    unsigned find_union = 0;
    /* [MEASURE-SET] M0 the same union for the measurement set (§3.5) */
    bool meas_union = false;

    /* [ART-SIZE] The size term's own cross-attempt state, carried exactly the
     * way `overflow_why` is and for exactly the same reason: `job_cleanup`
     * has already run `pcrec_arena_free` on the attempt that produced these numbers,
     * so a later attempt cannot read them off the dead one. Scalars that cross
     * the `setjmp`/`longjmp` boundary are `volatile` (`-Wclobbered`, which
     * `make strict` promotes, flags them otherwise); the arrays are not, since
     * an array is never register-allocated.
     *
     * `st_k[i]`/`st_ok[i]`/`st_code[i]`/`st_total[i]` are the ladder's record,
     * index 0 being the DEFAULT attempt's K and figures. */
    /* [OPT-DIAL] the ladder's TWO parameters, resolved ONCE from the dial's
     * pinned row. The em-dash sentinel (0) means the dial does not touch this
     * axis at this position, and each falls back to the built-in default that
     * already lives at this site — `src/core/tune.c` deliberately holds no
     * copy of either. They are `const` locals rather than `Ctx` fields
     * because the ladder is `compile_driver`'s own machinery and nothing
     * downstream of it reads them. */
    const int bar0 = pcrec_tune_size_term_bar(defo.tune);
    const int size_term_bar = bar0 ? bar0 : PCREC_SIZE_TERM_BAR;
    const long long thr0 = pcrec_tune_size_term_threshold(defo.tune);
    const long long size_term_threshold =
        thr0 ? thr0 : (long long)PCREC_SIZE_TERM_THRESHOLD;
    /* [PF-DROP] whether the caller allows the unroll ladder's cap rescue,
     * asked of the ladder table once (`fit_rung_denied`). */
    const bool st_rescue_ok =
        !fit_rung_denied(fit_rung_of(FIT_UNROLL_RESCUE), defo.flags);

    volatile SizeTermPhase st_phase = ST_DEFAULT;
    volatile int  st_idx = 0;          /* next ladder rung to try */
    volatile int  st_final_k = 0;      /* the K the FINAL attempt re-emits */
    /* a rung of this ladder run completed, or failed on anything but nodes */
    volatile bool st_past_nodes = false;
    volatile bool st_rescue = false;   /* the bar declined it; a cap took it */
    /* [ART-SIZE] at least one rung was EXCLUDED BY THE CAPACITY FLOOR (§3.3a).
     * Read only when the term ended on the default K, to tell "the bar said
     * the saving was not worth it" from "every smaller K would have shortened
     * the subject this artifact can carry" — two different declines that the
     * one `size-model-declined` value used to spell identically. */
    volatile bool st_capexcl = false;
    int    st_k[SIZE_TERM_LADDER_N + 1];
    bool   st_ok[SIZE_TERM_LADDER_N + 1];
    size_t st_code[SIZE_TERM_LADDER_N + 1], st_total[SIZE_TERM_LADDER_N + 1];
    size_t st_nodes[SIZE_TERM_LADDER_N + 1];
    /* [ART-SIZE] the declared-capacity facts per attempt, the floor
     * `size_term_choose` applies before anything else looks at size. */
    long long st_fc[SIZE_TERM_LADDER_N + 1];
    SubjectReach st_sc[SIZE_TERM_LADDER_N + 1];
    /* [ART-SIZE] The length of the `_UNROLL_K_WHY` string THIS attempt
     * stamped. The size term's own verdict is part of the artifact (D81), so
     * an attempt that has not yet made the decision stamps a different value —
     * and therefore a different NUMBER OF BYTES — from the final one. That is
     * the single legitimate way a re-emission at the same K can differ, and
     * subtracting it is what keeps the identity check below EXACT rather than
     * giving it a tolerance that would also hide a real leak. */
    size_t st_whylen[SIZE_TERM_LADDER_N + 1];
    memset(st_k, 0, sizeof st_k);
    memset(st_ok, 0, sizeof st_ok);
    memset(st_code, 0, sizeof st_code);
    memset(st_total, 0, sizeof st_total);
    memset(st_nodes, 0, sizeof st_nodes);
    memset(st_whylen, 0, sizeof st_whylen);
    /* K207 the late ladder: its starting state, whether it was entered, and
     * what the final diagnostic may advise. `late_ref`/`late_own`: the refusal
     * a probe must not replace. */
    LateLadder    late;
    SizeRaise     raise_any = { false, false };
    SizeRefusal   late_ref;
    volatile bool late_on = false, late_own = false;
    memset(&late, 0, sizeof late);
    memset(&late_ref, 0, sizeof late_ref);
    pcrec_error   late_err;
    memset(&late_err, 0, sizeof late_err);

    /* [ENG-TDFA] U4d a split of this compile failed, or the size term would
     * have answered it: no attempt from here on is one (`decline-split`). */
    volatile bool split_denied = false;

    /* K288 the second probe (`probe_owed`), and the rows' state it starts
     * from: the one every run of this compile starts from. */
    volatile bool  probe_one_pass = false;
    const RowState first_rows = *rs;

    for (volatile int attempt = 0; attempt < COMPILE_MAX_ATTEMPTS; attempt++) {
        Ctx cx;
        memset(&cx, 0, sizeof(cx));
        defo.flags = rs->flags;
        pcrec_build_trace_attempt((int)attempt);   /* [CHECKERS] U3 the trace's attempt marker */
        cx.pat = pattern;
        cx.patlen = pattern ? strlen(pattern) : 0;
        cx.err = err;
        cx.opt = &defo;
        cx.xdeny = rs->xdeny;
        cx.tune_asked = this_run->tune_returned ? this_run->asked : defo.tune;
        cx.tune_returned = this_run->tune_returned;
        cx.one_pass_denied = this_run->one_pass_denied && !probe_one_pass;
        cx.may_hold = this_run->may_hold;
        cx.says = &this_run->says;
        cx.user_prefix = user_prefix;
        /* [EMIT-ENTRIES] the driver-tier emission input (NULL: the default
         * request), the same on every attempt of this compile. */
        cx.emit_in = emit_in;
        /* [COMPOUND] the stamp's value where no row is shipped on this
         * attempt; the walk below names the row where one is. */
        cx.comp_stamp = rs->comp_state == COMP_FORCED ? "forced-off" : NULL;
        /* [REL-1.11] copied from the ONE resolution above — every retry
         * attempt of this same compile gets the identical resolved values,
         * never a re-resolve, and nothing here touches src/parse/enabled.c's
         * global. */
        cx.enabled_features = feat_mask;
        memcpy(cx.enabled_label, feat_label, sizeof cx.enabled_label);
        memcpy(cx.enabled_modules, feat_modules, sizeof cx.enabled_modules);
        /* PARSE-1: the CLI option is the SEED for the parse state, not the state
         * itself. `opt` stays const and caller-owned; `cx.mods` is what the
         * parser reads and what a scoped `(?i:...)` saves/sets/restores
         * (MOD-0.5c). Seeding through ONE entry point rather than at each read
         * site is what stops there being two homes for the same fact.
         *
         * [M6.2 wave A] The seeding MOVED into src/parse/ (assertions_design.md
         * §8.6): `ParseMods` is an incomplete type here, so this file can no
         * longer build one — which is the point. `pcrec_parse_mods_init` is
         * called below, once the arena has a Ctx to diagnose through. */
        /* [M4.5b] (D42.1): captures are ON BY DEFAULT — PCRE2's own default and
         * the principle of least surprise — and --no-captures (PCREC_NO_CAPTURES)
         * is the generation axis that recovers the pre-M4.5 pure-DFA artifact.
         * This one bool is read at exactly one place (parse.c's capturing-`(`
         * hook) and is what makes "--no-captures reproduces today's AST, and
         * therefore today's bytes" true by construction rather than by audit. */
        cx.want_caps = !describe_ncap && !pcrec_flags_has(defo.flags, PCREC_NO_CAPTURES);
        /* [DD-13b.W1.3] THE DEFINITION SET, and the ONE flag read from it.
         * NULL on every entry but `pcrec_compile_defs`, so the composer call
         * below is one pointer test and every artifact a non-`--source`
         * compile emits is byte-identical to before the composer existed —
         * which is what makes identity gate (A) a real check of this change.
         * `defer_file_refs` is derived here and never set independently, so
         * "the parser defers" and "a composer will resolve" cannot get out of
         * step. */
        cx.defs = defs;
        /* [REVW.3] THE COMPOSER HOOK, set beside the definition set it
         * belongs with. NULL on every entry but `pcrec_compile_defs`, which
         * is the same condition `defs` already carried — the hook moves WHO
         * NAMES the composer out of this file, not WHEN it runs. */
        cx.compose = compose;
        cx.defer_file_refs = (defs != NULL && defs->n > 0);
        cx.first_cap_pos = (size_t)-1;
        cx.want_ir = ir_out != NULL;
        /* [SEL-1] Seeded from the OUTER retry state, not from anything this
         * attempt has discovered yet — `dfa_disabled` is only ever true when
         * this IS the retry, and `overflow_why` (below, only when
         * `dfa_disabled`) is that retry's substitute for the DFA build it
         * will not attempt (compile.c's build gate and select_engine.c's
         * prefilter derivation both skip it — see `forces_dfa_overflow`). */
        cx.dfa_disabled = rs->dfa_disabled;
        /* [OPT-4] WHICH collapse rung this attempt is (CR_NONE on the
         * default one). `CR_SEL1` is never set without `dfa_disabled`; the
         * ladder below sets them together. */
        cx.collapse_reason = rs->collapse_reason;
        /* [K53-SELRETRY] the drop ladder's rung, seeded from the OUTER retry
         * state exactly as `collapse_reason` is — nothing this attempt
         * discovers can raise it, and `build_anchored_dfa` is its one
         * reader. */
        cx.size_drop_rung = rs->size_drop_rung;
        cx.anchored_dropped =
            (rs->fit_fired >> (fit_rung_of(FIT_DROP_ANCHORED) - fit_rungs)) & 1u;
        cx.end_mark_dropped =
            (rs->fit_fired >> (fit_rung_of(FIT_DROP_END_MARK) - fit_rungs)) & 1u;
        cx.req_handoff_dropped =
            (rs->fit_fired >> (fit_rung_of(FIT_DROP_HANDOFF) - fit_rungs)) & 1u;
        cx.dfa_size_declined =
            (rs->fit_fired >> (fit_rung_of(FIT_DECLINE_DFA) - fit_rungs)) & 1u;
        /* [CHECKERS] U3 step 3 the declined lookaround DFA's WHY, keyed on
         * `decline-product`'s fired bit (no `dfa_disabled` dependency: the
         * row keeps the DFA in selection) */
        if ((rs->fit_fired >> (fit_rung_of(FIT_DECLINE_PRODUCT) - fit_rungs)) & 1u)
            memcpy(cx.look_decline_why, rs->look_why, sizeof rs->look_why);
        cx.size_cap_bytes = rs->size_cap_bytes;
        cx.size_cap_limit = rs->size_cap_limit;
        cx.dfa_was_engine = rs->dfa_was_engine;
        cx.dfa_overflow_nfa_cap = rs->nfa_cap_arrival;
        cx.fit_seq = rs->fit_seq_cells;
        cx.fit_nseq = rs->fit_nseq;
        cx.dfa_memo = &dmemo;
        cx.find_union = &find_union;
        cx.meas_union = &meas_union;
        if (rs->dfa_disabled)
            memcpy(cx.dfa_overflow_why, rs->overflow_why, sizeof rs->overflow_why);
        /* [M4.7b/K7] Attach the compile's error channel to its allocators, so a
         * failed malloc anywhere below is a diagnosed refusal instead of an
         * abort() that would take the CALLER's process down with it. The arena is
         * attached before anything allocates from it; the RULE is that every
         * StrBuf the Job owns gets its .cx back-pointer as soon as the Job
         * exists, not "these four" — L8-F1 (2026-09-17 code review) found
         * scr_test/scr_desc missing it, a live caller-abort() on OOM. */
        cx.arena.cx = &cx;
        cx.job = calloc(1, sizeof(Job));
        if (cx.job) {
            cx.job->csb.cx = cx.job->hsb.cx = &cx;
            cx.job->vmsb.cx = cx.job->irsb.cx = &cx;
            cx.job->scr_test.cx = cx.job->scr_desc.cx = &cx;
            /* [EMIT-VERB] (D112) THE RENDER POLICY, resolved once and set on
             * the ARTIFACT's buffers only. `irsb` is deliberately absent:
             * `--emit-ir`'s listing is a debug surface with its own format
             * contract (docs/spec/ir_listing.md), not emitted C, and a
             * verbosity axis over the artifact must leave it alone — which is
             * also what makes the listing an independent stream to check the
             * flip against. `scr_test`/`scr_desc` are spliced into the
             * program and the listing respectively, so `scr_test` follows the
             * artifact and `scr_desc` does not.
             *
             * `defo` is the options struct the whole attempt runs under
             * (config/target rows already folded in by the CLI, so a `config`
             * block that asks for comments is honoured here). */
            {
                const bool cmt = pcrec_axis_on(defo.flags, PCREC_NO_COMMENTS,
                                               PCREC_FORCE_COMMENTS);
                pcrec_sb_comments(&cx.job->csb, cmt);
                pcrec_sb_comments(&cx.job->hsb, cmt);
                pcrec_sb_comments(&cx.job->vmsb, cmt);
                pcrec_sb_comments(&cx.job->scr_test, cmt);
            }
        }
        if (!cx.job || (!out && !describe_ncap) || !pattern) {
            /* no Job, no recovery frame yet: the one allocation failure that
             * cannot go through `pcrec_ctx_nomem` */
            const bool nomem = !cx.job;
            job_cleanup(&cx);
            cause_say(emit_in, nomem ? PCREC_CAUSE_NOMEM : PCREC_CAUSE_REFUSED);
            if (nomem) this_run->end = RUN_BROKEN;
            if (err) snprintf(err->msg, sizeof(err->msg), "%s",
                              nomem ? NOMEM_TEXT : "invalid arguments");
            pcrec_dfa_memo_free(&dmemo);
            return -1;
        }

        /* [ART-SIZE] The K this attempt runs at (a ladder trial's, or the
         * final choice), and THE STOP every attempt carries: three times each
         * emitted-size limit, on a lower bound of the finished text in the
         * limit's own measure (`pcrec_size_floor`). Three, so that an attempt
         * a little past a limit is still measured and its exact size quoted;
         * past it, only the fact that it cannot ship is wanted. */
#ifndef PCREC_SIZE_FLOOR_CHECK   /* the check build completes every attempt, so it has a finished size to hold the floor to */
        cx.size_stop_code = size_stop_bound(
            pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES)));
        cx.size_stop_total = size_stop_bound(
            pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES)));
#endif
        cx.size_rung_past_nodes = st_past_nodes;
        cx.size_ask_nodes = !st_rescue_ok && st_phase == ST_DEFAULT &&
                            defo.unroll_k == 0 &&
                            !pcrec_flags_has(defo.flags, PCREC_NO_SIZE_TERM);
        if (st_phase == ST_LADDER) defo.unroll_k = SIZE_TERM_LADDER[st_idx];
        else if (st_phase == ST_PROBE) defo.unroll_k = 1;
        else if (st_phase == ST_FINAL) defo.unroll_k = st_final_k;

        /* [CHECKERS] U2c-2 THE ATTEMPT'S RECOVERY FRAME (src/core/frame.c):
         * the FAIL frame every `pcrec_ctx_fail`/`pcrec_ctx_nomem` lands in
         * (through `cx.jb`), armed with the marks of every per-attempt
         * registry, all empty here (a fresh Ctx). An optional DFA build's
         * DECLINE frame is pushed above it while that build runs. */
        PcrecFrame top;
        pcrec_frame_arm(&cx, &top, &cx.jb, PCREC_FRAME_FAIL);
        if (setjmp(cx.jb)) {
            /* [ARENA-SCOPES] D-4, through the ONE landing: every registry
             * back to the frame's marks before any row runs (every scope the
             * longjmp skipped is closed; the trace build's predicate stack is
             * restored), and this frame innermost again, so a frame a
             * refusal unwound past is discarded, never left stale. Every
             * arrival here ends the attempt: the one landing inside an
             * attempt that resumes is `--emit-facts`' per-ask frame
             * (src/facts/facts.c), which a forced ask's failure reaches
             * first (r163 R-7). No Ctx or Job field points into a scope
             * (L4), so nothing read below moves. */
            pcrec_frame_land(&cx, &top);
            /* AN ARRIVAL THAT SAYS NOTHING ABOUT THE PATTERN'S SIZE (an
             * allocation that failed, a broken invariant of ours) is the
             * compile's answer in every phase, so it is asked for HERE, before
             * any landing below reads the attempt: the probe's, the late
             * ladder's and the trial catch each took it for "does not fit"
             * (r304 UNROLL-1). It is row 0 of `fit_rungs[]`; a new landing
             * goes below this block. */
            const unsigned labels = fit_labels(&cx);
            if (labels & FIT_L_BROKEN) {
                /* [K60] A GENUINE ALLOCATION FAILURE PROPAGATES IMMEDIATELY,
                 * ahead of every rung's own eligibility test AND ahead of the
                 * `[ART-SIZE]` ladder's blanket "this K is out" catch — a `pcrec_ctx_nomem` arrival is EXEMPT from that
                 * catch, because "this K did not fit" and "the allocator is out
                 * of memory" are different events the ladder's own recovery
                 * point cannot otherwise tell apart, and absorbing the second as
                 * the first is a masked diagnostic on a library (K7's rule, one
                 * layer up from `abort()`) — see `docs/dev/known_issues.md` K60
                 * and `docs/dev/k60_measurement.md` §4 for the measurement
                 * (108/108 ladder absorptions eliminated, 0/40 legend
                 * absorptions reached — a structurally different mechanism this
                 * arrival cannot see, since it never called `pcrec_ctx_nomem` and so
                 * never arrived here at all. That one was closed separately and
                 * by DELETION, in `emit_state_legend`, src/gen/emit_dfa.c: D105,
                 * landed the same day. Between the two, K60 is closed).
                 * No stored state:
                 * `cx.cause` is per-arrival by construction (its own
                 * comment, internal.h). */
                this_run->end = RUN_BROKEN;
                FIT_TRACE(&cx, fit_rung_of(FIT_PROPAGATE)->name, 0, "fb-nomem");
                cause_say(emit_in, cx.cause);
                job_cleanup(&cx);
                pcrec_dfa_memo_free(&dmemo);
                return -1;
            }
            /* [ENG-TDFA] U4d THE SPLIT DECLINED (`decline-split`): today's
             * compile starts here, so nothing below may see this attempt.
             * Whatever refused it, a limit or a rule of today's compile, is
             * met again there and answered as today. */
            if (split_declines(&cx, labels)) {
                FIT_TRACE(&cx, fit_rung_of(FIT_DECLINE_SPLIT)->name, 0, "fb-split");
                split_drop(&cx, &split_denied);
                if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
                continue;
            }
            /* K207 A PROBE has given its answer: `K` = 1 does not fit as it is. */
            if (st_phase == ST_PROBE) {
                if (!probe_one_pass && probe_owed(this_run, user_unroll_k)) {
                    probe_one_pass = true;
                    *rs = first_rows;
                    job_cleanup(&cx);
                    if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
                    continue;
                }
                if (err) *err = late_err;
                size_refusal_final(err, &late_ref, late_own, &raise_any, this_run->unroll_seen);
                job_cleanup(&cx);
                pcrec_dfa_memo_free(&dmemo);
                return -1;
            }
            if (st_phase == ST_LADDER && cx.job) {
                st_fc[st_idx + 1] = cx.job->vm_frame_capacity;
                st_sc[st_idx + 1] = cx.job->vm_subject_ceiling;
            }
            size_raise_note(&raise_any, &cx, st_phase != ST_LADDER ||
                            size_term_capacity_holds(st_fc, st_sc, st_idx + 1));
            this_run->end = size_run_end(&raise_any);
            /* K196: a DEFAULT attempt stopped for its size cannot ship, so
             * where the unroll ladder applies it runs, whatever the size
             * term's threshold. EXCEPT past the NODE limit under
             * `--size-cap=refuse`: a smaller factor only makes that program
             * fit, which is what the switch refuses; past a byte limit the
             * size term's choice stands (r294 F3). NOR on a one-pass run: a
             * smaller factor costs the VM more than that search is worth, so
             * the attempt goes to the table below, whose row ends the run. */
            const bool one_pass = run_is_one_pass(&cx);   /* read before the Job goes */
            parts_unsay(&cx);
            bool to_ladder = false;
            if (!one_pass && cx.size_stopped && st_phase == ST_DEFAULT &&
                (st_rescue_ok || !cx.size_stopped_nodes) &&
                size_term_applies(&cx, &defo)) {
                to_ladder = true;
            }
            /* K207 ONCE THE LATE LADDER HAS BEEN ENTERED a refused default
             * attempt is answered by the ladder wherever a smaller factor
             * writes less, a counter loop live or not, complete or stopped. */
            const bool unroll_fits = st_phase == ST_DEFAULT &&
                unroll_could_fit(&cx, &defo, st_code[0], st_total[0]);
            if (to_ladder || (late_on && unroll_fits)) {
                st_k[0] = PCREC_DEFAULT_UNROLL_K;
                st_fc[0] = cx.job->vm_frame_capacity;
                st_sc[0] = cx.job->vm_subject_ceiling;
                st_phase = ST_LADDER;
                st_idx = size_ladder_skip(st_k, st_ok, size_ladder_first(&cx));
                job_cleanup(&cx);
                if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
                continue;
            }
            if (unroll_fits && !late_on && !late.armed) {
                late.armed = true;
                late.rows = *rs;
                late.ok = st_ok[0];
                late.code = st_code[0]; late.total = st_total[0];
                late.nodes = st_nodes[0]; late.whylen = st_whylen[0];
                late.fc = cx.job->vm_frame_capacity;
                late.sc = cx.job->vm_subject_ceiling;
                late.first = size_ladder_first(&cx);
            }
            /* [DEC-FALLBACK] B3 THE ONE DISPATCH (docs/design/dec_fallback.md
             * §1.3, §4.2 B3): an arrival takes the first row of `fit_rungs[]`
             * that is asked on its label set (`fit_labels`, §1.1), applies, and
             * is not denied (`fit_walk`; `refuse` applies to every label, so the
             * walk is total). The rows whose action is CODE are the cases of the
             * switch below; every other row RETRIES, and what it writes for the
             * next attempt is its `sets` cell, applied by the one routine after
             * the switch. The rows, their order and their predicates are the five
             * tests this branch made until B3, restated (B2's both-derivations
             * oracle held the two equal over the corpus mirror, in both orders
             * and every limit variant); each row's reason stays beside the code
             * that carries it out. */
            const FitSel fs = { .cx = &cx, .flags = defo.flags, .xdeny = rs->xdeny,
                                .collapse_reason = rs->collapse_reason,
                                .size_drop_rung = rs->size_drop_rung,
                                .dfa_disabled = rs->dfa_disabled,
                                .dial_spent = this_run->dial_spent, .st_phase = st_phase,
                                .comp_assembled = cx.comp_assembled };
            const FitRung *rung = fit_walk(&fs, labels);
            if (one_pass && row_ends_one_pass(rung, this_run->may_hold))
                return one_pass_over(&cx, &dmemo, this_run,
                                     !cx.may_hold && cx.job && cx.job->adfa.overflowed
                                     ? "match-here-limit" : rung->name);
            if (fit_row_waits(&fs, labels, rung)) this_run->row_waits = true;
            switch (rung->act) {
            case FIT_TERM_NEXT: {
                /* [ART-SIZE] A LADDER attempt's failure — for ANY reason: the
                 * node cap, the replication product, a repeat-copies refusal, the
                 * size stop, anything — means "this K is out", never the
                 * compile's answer, EXCEPT a genuine allocation failure, which
                 * the check above has already propagated before this branch is
                 * ever reached (K60). That is the whole of R1's blocker: the first
                 * design said a failing trial could be "discarded", which is false
                 * when `pcrec_ctx_fail` is a `longjmp` to the one recovery point. It is
                 * discarded HERE, at that recovery point, which is the only place
                 * that can discard it. Measured witness, and now a test cell:
                 * `(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}` compiles at
                 * K=8 and refuses at K=6, so a ladder that let a trial's refusal
                 * escape would break a pattern that compiles today. */
                int final_k = 0; bool rescue = false, capexcl = false;
                st_ok[st_idx + 1] = false;
                if (!cx.size_stopped_nodes) st_past_nodes = true;
                st_k[st_idx + 1] = SIZE_TERM_LADDER[st_idx];
                st_idx++;
                job_cleanup(&cx);
                if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
                if (st_idx >= SIZE_TERM_LADDER_N) {
                    size_term_choose(st_k, st_ok, st_nodes, st_code, st_total,
                                     st_fc, st_sc, SIZE_TERM_LADDER_N + 1,
                                     pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES)),
                                     pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES)),
                                     size_term_bar, st_rescue_ok,
                                     &final_k, &rescue, &capexcl);
                    size_ladder_seen(this_run, st_k, st_ok, st_code, st_total,
                                     st_fc, st_sc, SIZE_TERM_LADDER_N + 1,
                                     pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES)),
                                     pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES)));
                    if (one_pass && rescue && row_ends_one_pass(fit_rung_of(FIT_UNROLL_RESCUE), this_run->may_hold))
                        return one_pass_over(&cx, &dmemo, this_run, fit_rung_of(FIT_UNROLL_RESCUE)->name);
                    st_final_k = final_k; st_rescue = rescue; st_capexcl = capexcl;
                    st_phase = ST_FINAL;
                }
                FIT_TRACE(&cx, rung->name, 0, "fb-trial");
                continue;
            }
            case FIT_PROPAGATE:       /* taken at the top of this landing */
            case FIT_DECLINE_SPLIT:   /* taken there too */
            case FIT_UNROLL_RESCUE:   /* chosen inside `size_term_choose`, never by an arrival */
            case FIT_REFUSE: {
                /* Written before the late ladder below: a probe that follows
                 * ends the run on this refusal, not on its own. */
                cause_say(emit_in, cx.cause);
                const bool own = cx.job && (cx.job->fit.chosen != ENGM_VM || cx.job->vm_nodes_fit) &&
                                 (cx.size_ref.code || cx.size_ref.source);
                /* K207 NOTHING THAT KEEPS THE DEFAULT FACTOR FITS, and no
                 * ladder was asked: go back to the attempt it could have
                 * answered and run it (`unroll-rescue`, late). Where the caller
                 * chose the factor or denied the choice, one probe at `K` = 1
                 * says whether to name the option. */
                if (late.armed && !late_on) {
                    late_on = true;
                    late_ref = cx.size_ref;
                    late_own = own;
                    if (err) late_err = *err;
                    *rs = late.rows;
                    st_k[0] = PCREC_DEFAULT_UNROLL_K;
                    st_ok[0] = late.ok;
                    st_code[0] = late.code; st_total[0] = late.total;
                    st_nodes[0] = late.nodes; st_whylen[0] = late.whylen;
                    st_fc[0] = late.fc; st_sc[0] = late.sc;
                    st_idx = size_ladder_skip(st_k, st_ok, late.first);
                    st_past_nodes = false;
                    st_phase = st_rescue_ok && user_unroll_k == 0 &&
                               !pcrec_flags_has(rs->flags, PCREC_NO_SIZE_TERM)
                               ? ST_LADDER : ST_PROBE;
                    FIT_TRACE(&cx, fit_rung_of(FIT_UNROLL_RESCUE)->name, 1, "fb-late");
                    job_cleanup(&cx);
                    if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
                    continue;
                }
                FIT_TRACE(&cx, rung->name, 0, "fb-refuse");
                const int fits = st_phase != ST_FINAL ? 0
                    : size_ladder_advice(st_k, st_ok, st_code, st_total, st_fc, st_sc,
                          SIZE_TERM_LADDER_N + 1,
                          pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES)),
                          pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES)), &raise_any);
                this_run->end = size_run_end(&raise_any);
                if (!fits && probe_owed(this_run, user_unroll_k) &&
                    unroll_could_fit(&cx, &defo, 0, 0)) {
                    late_ref = cx.size_ref;
                    late_own = own;
                    if (err) late_err = *err;
                    st_phase = ST_PROBE;
                    probe_one_pass = true;
                    *rs = first_rows;
                    job_cleanup(&cx);
                    if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
                    continue;
                }
                size_refusal_final(err, &cx.size_ref, own, &raise_any,
                                   fits ? fits : this_run->unroll_seen);
                job_cleanup(&cx);
                pcrec_dfa_memo_free(&dmemo);
                return -1;
            }
            case FIT_SEL1_COLLAPSE: case FIT_SEL1_DROP: case FIT_COLLAPSE:
            case FIT_DROP_ANCHORED: case FIT_DROP_PREMUL: case FIT_DROP_PREFILTER:
            case FIT_DROP_COMPOUND:
            case FIT_DROP_END_MARK: case FIT_DROP_HANDOFF: case FIT_DROP_LANDMARK_WALK:
            case FIT_DROP_ISLANDS: case FIT_DECLINE_DFA: case FIT_DECLINE_PRODUCT:
                break;   /* the retrying rows: their `sets` cell, below */
            }
            fit_row_write(rung, &cx, rs);
            job_cleanup(&cx);
#ifdef PCREC_CAND_TRACE
            const bool restart_term = rung->sets.restart;
            if (st_phase == ST_FINAL && !restart_term)
                pcrec_fit_invariant_fail("fit-restart", rung->name, "after a ladder", "compile_driver");
#endif
            /* [K286] EVERY row starts the size term over, whichever it is and
             * whatever its cells say: the retry is another artifact, and what
             * the term knows (its phase, its record, the factor it chose) was
             * measured on the refused one. A factor kept across a row refused
             * patterns that a smaller one fits. Before a ladder run this
             * changes nothing but the refused attempt's own entry.
             * [K100] the restart includes the K the ladder wrote: left
             * in place, the "default" attempt ran at the leaked K, its
             * term read `option` and the ladder never ran again. */
            defo.unroll_k = user_unroll_k;
            st_phase = ST_DEFAULT; st_idx = 0; st_final_k = 0;
            st_rescue = false; st_capexcl = false; st_past_nodes = false;
            memset(st_k, 0, sizeof st_k);
            memset(st_ok, 0, sizeof st_ok);
            memset(st_code, 0, sizeof st_code);
            memset(st_total, 0, sizeof st_total);
            memset(st_nodes, 0, sizeof st_nodes);
            memset(st_whylen, 0, sizeof st_whylen);
            /* The refused build wrote its diagnostic into `err`; the
             * retry is a fresh compile and must start with the same
             * clean channel the first attempt had, or a successful
             * fallback returns 0 beside a stale "too complex" message
             * (manager's landing fix, merge review 2026-08-28). */
            if (err) { err->msg[0] = 0; err->pos = 0; err->input = PCREC_ERR_INPUT_PATTERN; }
            /* The record's site key names the arrival family: the [SEL-1] rows
             * are the retrying rows asked on `overflow`. */
            if (rung->on & FIT_L_OVERFLOW) {
                FIT_TRACE(&cx, rung->name, restart_term, "fb-sel1");
                continue;
            }
            FIT_TRACE(&cx, rung->name, restart_term, "fb-size");
            continue;
        }

        /* [M6.2 wave A] After the setjmp, because it allocates: an arena failure
         * here must be a diagnosed refusal, not an abort. */
        pcrec_parse_mods_init(&cx);
#ifdef PCREC_CAND_TRACE
        /* [DEC-FALLBACK] B2 §1.9: the tables' self-check, once per compile,
         * and the OBSERVED attempt count held to the table's bound (the
         * independent half of the bound check). */
        if (attempt == 0) fit_tables_selfcheck(&cx);
        if (attempt >= fit_attempt_bound())
            pcrec_fit_invariant_fail("fit-attempts", "bound", "exceeded", "compile_driver");
#endif

        /* [COMPOUND] a part's text is spliced into its compound's, which
         * validated the caller's prefix and renders the placeholder this
         * compile keeps (`PcrecEmitIn.unrendered`). */
        if (!(emit_in && emit_in->unrendered)) {
            char why[256];
            if (!pcrec_prefix_acceptable(user_prefix, why, sizeof why) ||
                !pcrec_header_name_acceptable(defo.header_name, why, sizeof why))
                pcrec_ctx_fail(&cx, 0, "%s", why);
        }
        if (!describe_ncap) refuse_long_text(&cx);
        /* K14's shape on the ENCODING gate (R20, the D27 writer's divergence 5;
         * fixed MOD-0.8c slice 3). This said "requires module 'utf8' (milestone
         * M5)" — and there is no module 'utf8'. `--features` is the only surface
         * that consumes a module name, and it answers "unknown module 'utf8'",
         * so the diagnostic's one actionable noun sent the reader to a dead end.
         * That is exactly K14: promising a module the namespace does not contain.
         *
         * REGISTERING the name was the other option and is the wrong one. M5's
         * plan row promises "byte-wise UTF-8 automata", and OS-2 records the
         * design commitment that ASCII and UTF-8 share ONE DFA emitter with no
         * hot-path decode — so UTF-8 is an axis of the ENGINE, not a drop-in
         * construct with a parser hook and a registry row. A module name would
         * have to be invented here and would then need a row that describes no
         * construct. (The `\p{...}` half of M5 already has its module, and it is
         * called `unicode-props`.) So the promise names the MILESTONE, and says
         * plainly that no --features name will turn it on — pre-empting the
         * question the old wording invited. */
        /* [M5-SEAM] BOTH refusals now read the ENCODING REGISTRY (src/enc/)
         * rather than testing PCREC_ENC_* values and naming them in literals:
         * a member with no backend is refused BY ITS OWN NAME, and a value that
         * is not a member at all is refused with the table's rendered menu. That
         * is [SR-10]'s single-namespace rule applied to the half this gate owns
         * — its motivating instance was this diagnostic and cli/main.c's name
         * mapping drifting apart. */
        {
            const PcrecEnc *enc = pcrec_enc_by_id(defo.encoding);
            if (!enc) {
                char names[128];
                pcrec_enc_names(names, sizeof names);
                pcrec_ctx_fail(&cx, 0, "unknown encoding (want %s)", names);
            }
            if (!pcrec_enc_ready(enc))
                pcrec_ctx_fail(&cx, 0, "encoding '%s' arrives with milestone M5 "
                                 "(an engine axis, not a module: no --features "
                                 "name enables it)", enc->name);
        }
        /* [UTF-VALID] (D133) THE STARTPOS-GUARD AXIS HAS THREE VALUES AND A
         * REQUEST NAMES ONE. `-fno-startpos-guard` (honour a mid-character
         * startpos) and `-fstartpos-guard=align` (skip it forward) are two
         * different answers for the same input, so asking for both is
         * refused rather than resolved to either — `-fprefilter`'s own rule
         * for a contradictory pair (src/opt/select_engine.c). Here, before
         * the parse and whatever the encoding, because it is a fact about the
         * REQUEST: the same two bits are contradictory on a `byte` artifact,
         * where both happen to be inert. */
        if (pcrec_flags_has(defo.flags, PCREC_NO_STARTPOS_GUARD) &&
            pcrec_flags_has(defo.flags, PCREC_FORCE_STARTPOS_ALIGN))
            pcrec_ctx_fail(&cx, 0, "-fstartpos-guard=align and "
                           "-fno-startpos-guard cannot both be requested");

        /* [MEMFN] RQ-1 the `--memfn=` string, validated ONCE per compile by
         * the kit (every attempt carries the same string). */
        if (attempt == 0) pcrec_memfn_opts_check(&cx);
        pcrec_memfn_price_derive(&cx);
        /* [XARCH-DEV] U3 the CPU target, derived once per attempt (it lives
         * in this attempt's arena) from the set the check above refused or
         * passed before any pass; every reader reads this one value. */
        pcrec_memfn_target_derive(&cx);

        /* [FINDINGS] B2 THE ANALYSIS CHAIN, resolved here — before the
         * parse, so a bad analysis name refuses even a pattern that would
         * never ask a query (design §4.3's "eager"), and after the encoding
         * gate, whose name the no-query note quotes. Per attempt because the
         * chain lives in this attempt's arena; its notes print on the
         * first attempt of the first run only, since every attempt resolves
         * the same inputs to the same chain. */
        pcrec_find_resolve(&cx, attempt == 0 && !this_run->notes_said);
        /* [MEASURE-SET] M0 THE MEASUREMENT SET, resolved beside the analysis
         * and for the same reason (a bad `--measures` refuses before the
         * parse): the named set, else the build's default (the LATEST set,
         * §3.4). Per attempt because it lives in this attempt's arena. */
        pcrec_meas_resolve(&cx);
        pcrec_memfn_measures_build(&cx);
        /* [WINDOW-E1] THE ANALYSIS OBJECT, built here and nowhere else: once
         * per attempt, EAGERLY, from the chain just resolved, so its build
         * point does not depend on which kit call comes first
         * (window_contract.md §3.7.1, §3.3 rule 3). It is an OFFER, never an
         * ask: no stamp item and no refusal follows from it. */
        pcrec_memfn_analysis_build(&cx);

        Ast *root = pcrec_parse(&cx);

        /* [OPT-ALTCLS] runs FIRST, immediately after parse and before every other
         * pass -- select_engine's forcing analyses, possessify/revdet/mrl, both
         * machine builds, both emitters all see the merged/factored shape rather
         * than the alternation spelling (docs/dev/plan.md's interaction note).
         * Self-gated on PCREC_NO_ALTCLS_MERGE/PCREC_NO_ALTCLS_FACTOR; see
         * src/opt/altcls.c. */
        /* [DD-13b.W1.3] THE COMPOSER, and its position is forced from BOTH
         * sides (w1_impl §2.1). AFTER `pcrec_parse` because it needs the
         * caller's `ncap`, `named_groups` and resolved references; BEFORE
         * `pcrec_callgraph_build` absolutely, because that pass is the only
         * writer of `u.call.body`, is driven from `u.call.target` over the
         * FINAL tree, and its own header records why a `.body` captured
         * earlier names a subtree a later pass has rebuilt ("TWO DIFFERENT
         * PROGRAMS FOR ONE GROUP"); and BEFORE `pcrec_altcls` so an injected
         * definition gets the same optimization every other subtree gets.
         *
         * [REVW.3] IT IS REACHED THROUGH A HOOK, not by name. This file does
         * not mention `pcrec_rxt_compose` anywhere any more, which is the
         * whole cut: `compile.o` names no `rxt_*` symbol, so a matcher-only
         * consumer of `libpcrec.a` does not pull the `.rxt` tier in through
         * the pipeline driver. The position and the arguments are exactly
         * what they were.
         *
         * `ncap_primary` is seeded here and not inside the composer, so it
         * is right on EVERY compile — including the ones the composer
         * returns from immediately — which is what lets `emit_dfa.c` read it
         * unconditionally instead of asking whether composition happened. */
        cx.ncap_primary = cx.ncap;
        /* [COMPOUND] THE TREE-HOOK LIST, in order: the composer, then the
         * derivation (compound.md §B.1). One position for both, for the
         * composer's reasons above: the group numbers are the parse's and
         * the rewritten tree gets every pass after. [CHECKERS] U7b: the `&`
         * checks stand between them (src/opt/span.c's header says why). */
        {
            const PcrecComposeFn hooks[] = {
                cx.compose, pcrec_span_tree, emit_in ? emit_in->derive : NULL,
            };
            for (size_t h = 0; h < sizeof hooks / sizeof *hooks; h++)
                if (hooks[h]) root = hooks[h](&cx, root);
        }

        /* [INLINE-C] 1b THE CALLOUT SITES PASS (src/opt/callout.c): on the
         * tree as written and composed, before any optimization pass reads
         * a site's row — the numbered declarations set a site's width class
         * — and before any pass could change the structure its firing class
         * is read from (inline_c.md §1.10). A no-op with no site. */
        pcrec_callout_sites(&cx, root);

        root = pcrec_altcls(&cx, root);
        pcrec_cpset_work(&cx);   /* the sets built so far in this compile */

        /* [M6.4.2] THE FREE DISCHARGE: delete every `A_ATOMIC` whose cut
         * possessify's §2.2 verdict proves is a no-op (src/opt/atomic.c). It is a
         * NO-OP for a pattern with no cut, by an early return rather than by the
         * survey happening to change nothing.
         *
         * [DD-14 wave G] IT IS COMPILE.C'S LINE NOW, hoisted out of
         * `pcrec_select_engine`, and the hoist is what makes the two ordering
         * constraints below satisfiable at once: the CALL GRAPH must run after
         * every pass that REBUILDS a node (this is the last one), and ENGINE
         * SELECTION must run after the CALL GRAPH (§6.3's linkage decides whether
         * a call is structurally VM-only). It still runs before selection's first
         * analysis round, which is the only property that pass claimed. It also
         * now PUBLISHES the rewritten root — inside select_engine the assignment
         * was to a local, so a discharge at the very root was discarded. */
        root = pcrec_discharge_atomic(&cx, root);
        /* [CHECKERS] U7b the `&` record against the tree, behind the last
         * pass that may copy or drop a node and before its readers. */
        if (pcrec_bool_on(&cx)) pcrec_span_verify(&cx, root);

        /* [DD-14 wave B+C] THE CALL GRAPH, and its POSITION IS THE DESIGN rather
         * than a convenience (src/opt/callgraph.c's header, and wave A2's finding
         * at commit 513de65).
         *
         * It is the only writer of `Ast.u.call.body`, and `.body` is a CACHE of
         * "which subtree is that group's, IN THE TREE THE EMITTER WILL WALK". Two
         * passes above rebuild nodes rather than mutating them — `pcrec_altcls`
         * allocates a fresh `A_CAP` over a merged class, and
         * `pcrec_select_engine`'s free discharge splices an `A_ATOMIC` out — so a
         * `.body` captured at end of parse (where the design put it) can name a
         * subtree that is no longer here. Under `CALL_LINKAGE` that emits the
         * callee REGION from the stale subtree and the LEXICAL occurrence from the
         * new one: two programs for one group.
         *
         * IT RUNS BEFORE THE MACHINE BUILDS AND BEFORE EMISSION. A pattern with
         * no call and no deferred lookbehind returns from it having walked the
         * tree once — `cx.callgraph` and `cx.grouptab` stay NULL and nothing
         * downstream changes. A call-free pattern WITH a deferred lookbehind
         * (`(a)(?<=\1)x`) gets the group table and no call graph
         * ([VLOOKBEHIND] stage 2). */
        /* THE DESCRIBE STOP, EARLY (r146 COMPLEXITY-4, header): with no
         * deferred lookbehind, no pass from here to `pcrec_postresolve` can
         * refuse a pattern on the describe route, so the route stops before
         * the call graph is built instead of after it.
         * [CHECKERS] U7b: engine selection refuses a program with an `&`
         * (`span_refuse`), so one takes the later stop. */
        if (describe_ncap && !cx.span && !pcrec_lookaround_any_pending(root)) {
            *describe_ncap = (int)cx.ncap;
            job_cleanup(&cx);
            pcrec_dfa_memo_free(&dmemo);
            return 0;
        }
        pcrec_callgraph_build(&cx, root);

        /* [PATFACTS] THE E1 SEAL: the structural facts (the kind mask,
         * nullability) are derived HERE, on this tree, and stored. After the
         * call graph, because a linked call's kind and a call's width are its
         * answers; before engine selection, their first reader. FORCED rather
         * than derived on first ask because `pcrec_lower_enc` below rewrites
         * this tree in place: a lazy answer would depend on which pass asked
         * first. The E2 seal re-derives both on the lowered tree and refuses
         * the compile if either moved (docs/design/patfacts/design.md §2-§3). */
        pcrec_facts_seal_e1(&cx, root);

        /* [M4.5b] Engine selection is a PASS (engine_m4.md §5.1), run after parse
         * and before machine construction. It also owns the §5.6 override's
         * refusals, which is why it runs before anything expensive: a caller who
         * asked for a combination pcrec cannot honour gets the diagnostic without
         * paying for an automaton first.
         *
         * [DD-14 wave G] IT RUNS AFTER THE CALL GRAPH, where it used to run
         * before. The graph is what decides §6.3's LINKAGE, and the linkage is
         * what selection has to read: a SPLICED call has an exact finite lowering
         * (`src/ir/nfa.c` inlines the callee, §8.3), so it is neither structurally
         * VM-only nor a bar to the prefilter, while a LINKED one is both. Asking
         * the question before the graph existed is what made wave E's answer
         * "every call-bearing pattern is VM-only with no prefilter", which §8.3
         * measured at 21x-350x. A CALL-FREE PATTERN IS UNAFFECTED BY THE MOVE:
         * `pcrec_callgraph_build` leaves `cx.callgraph` NULL and writes nothing
         * selection reads (a call-free pattern with a deferred lookbehind gets
         * only `cx.grouptab`, which nothing here reads), so selection sees the
         * identical tree it saw before — which is what keeps the identity
         * gate's call-free population byte-identical.
         *
         * [SEL-1] On the retry (`cx.dfa_disabled`), this is where the
         * overflow's own result is consumed: `forces_dfa_overflow`
         * (src/opt/select_engine.c) excludes ENGM_DFA from the very
         * fixpoint `forces_captures`/`forces_registry` already drive, so
         * `cx.job->fit.chosen` comes out ENGM_VM and `cx.job->fit.prefilter`
         * comes out false without either DFA build below ever running. */
        pcrec_select_engine(&cx, root);
#ifdef PCREC_CAND_TRACE
        /* [DEC-FALLBACK] B2 §1.9: a compile whose latest fired row is
         * `sel1-drop` has no surviving prefilter (§1.2, its `kept` cell). */
        if (rs->fit_nseq > 0 && rs->fit_seq_rows[rs->fit_nseq - 1]->act == FIT_SEL1_DROP &&
            cx.job->fit.prefilter)
            pcrec_fit_invariant_fail("fit-sel1-drop", "prefilter", "survived", "compile_driver");
        /* [CHECKERS] U3 step 3: once `decline-product` fired (its deny OR'd
         * in), no later attempt is product-bearing */
        if (((rs->fit_fired >> (fit_rung_of(FIT_DECLINE_PRODUCT) - fit_rungs)) & 1u) &&
            pcrec_look_product_bearing(&cx))
            pcrec_fit_invariant_fail("fit-decline-product", "product-bearing", "after the decline", "compile_driver");
#endif

        /* [DD-14.LB] THE POST-RESOLUTION CHECKS, and their position is the whole
         * mechanism: every rule that must refuse AT A PATTERN OFFSET and cannot be
         * decided until the graph exists is asked HERE, from the offsets the parse
         * hooks recorded on the nodes. Today the list is module `lookaround`'s
         * width rule for a lookbehind whose body carries a call or a
         * backreference ([VLOOKBEHIND] stage 2): its width reads the group
         * table, built by `pcrec_callgraph_build` above. It runs BEFORE the machine builds so
         * a refused pattern still costs no automaton, and it is a walk and an
         * early return for every pattern that recorded nothing. */
        pcrec_postresolve(&cx, root);

        /* THE DESCRIBE STOP (header): the compile's refusals have all been
         * asked; what follows only builds and emits. */
        if (describe_ncap) {
            *describe_ncap = (int)cx.ncap;
            job_cleanup(&cx);
            pcrec_dfa_memo_free(&dmemo);
            return 0;
        }

        /* [CHECKERS] U7d no other engine carries a filter, so a program with
         * an `&` on one would lose it in silence. It reads the count,
         * selection reads `cx.span`; `pcrec_span_verify` held both to the
         * tree. */
        if (cx.nbools && cx.job->fit.chosen != ENGM_DFA)
            pcrec_ctx_fail(&cx, 0, "internal error: a program with '&' passed "
                           "engine selection without the DFA engine");

        /* [M5.0] THE ENCODING LOWERING, and its POSITION IS THE DESIGN rather
         * than a convenience (docs/design/utf8_design.md §2.1.2; the full
         * derivation is at src/opt/lower_enc.c's header). Three ordering
         * constraints, each read off this very pass chain, together admit
         * EXACTLY THIS LINE:
         *
         *   BEFORE `pcrec_build_nfa` (below) and before `pcrec_emit_vm`
         *   (further below, and note it is handed `root` — the AST, not the
         *   IR), because those are the two consumers that can only express
         *   BYTES. A lowering placed after either is r54 E1: `vm_cls` interns
         *   the first 32 bytes of whatever it is handed, so a code-point
         *   interval list would compile to a silent miscompile rather than a
         *   refusal.
         *
         *   AND IT MAY SIT BELOW `pcrec_callgraph_build` (above) BECAUSE OF
         *   WHAT THE PASS IS, NOT WHERE IT IS. That pass caches
         *   `u.call.body`, which names a subtree IN THE TREE THE EMITTER WILL
         *   WALK, so a pass that REBUILDS nodes must run above it — and the
         *   design (utf8_design.md §2.1.2) drew the opposite conclusion from
         *   that same rule and put the lowering here anyway, which is a
         *   collision: a rebuilding pass cannot be both above :961 and below
         *   :999. MEASURED (docs/dev/lanes/utf8s1_report.md §4): a scratch
         *   REBUILDING lowering at this line moves 45 of tests/recursion's
         *   179 artifacts, emitting an EMPTY activation-private save set at
         *   every call site, and moves none above the graph.
         *
         *   RULED (manager R2): the cure is the pass's SHAPE.
         *   `pcrec_lower_enc` SPLICES IN PLACE — it replaces a leaf
         *   `A_CLASS` by mutating the parent's child pointer, and never
         *   reallocates a node that IS or CONTAINS a group root. Leaves are
         *   not group roots, so every pointer the graph captured still names
         *   the subtree the emitter walks, and the ordering question does not
         *   arise. See that file's header for the invariant and the walk that
         *   makes it structural; stage 2 owes a check that no group root's
         *   node ADDRESS moves across this call.
         *
         *   AFTER `pcrec_postresolve` (immediately above), which asks module
         *   `lookaround`'s fixed-width rule in CHARACTERS: after this line a
         *   two-byte character is an `A_CAT` of two byte classes, and a
         *   character-width walk over a lowered tree would answer 2 where the
         *   truth is 1.
         *
         * AND THE ASSIGNMENT IS TO `root`, NOT TO A LOCAL — `pcrec_discharge_
         * atomic`'s own comment above records the bug that makes that worth
         * spelling out, and here the consequence would be `pcrec_emit_vm`
         * walking the UN-lowered tree, which is E1 arriving by a second route.
         *
         * A CHANGE THAT MOVES THIS LINE, or that makes the pass rebuild
         * rather than splice, owes the measurement in report §4 a new answer
         * — the two are the same question now, which is the point of stating
         * the invariant instead of the position. */
        root = pcrec_lower_enc(&cx, root);

        /* [PATFACTS] THE E2 SEAL: the pattern-facts record may now answer the
         * whole-window pre-check facts (the start anchor, the end window, the
         * necessary set/run/byte). After the encoding lowering, so every
         * `A_CLASS` a derivation sees is a BYTE class and the answers are in
         * the artifact's own units, and before either emitter, so both read
         * one derivation rather than two. The record is the carrier because
         * `pcrec_emit_dfa` takes no root — the DFA emitter is handed a
         * machine, not a tree.
         *
         * NOTHING IS COMPUTED HERE any more: each fact is derived on its first
         * ask, and a fact deny is applied INSIDE the fact's accessor
         * (src/facts/facts.c), where a denied build is indistinguishable from
         * a pattern with nothing to find — `src/opt/possessify.c`'s no-trace
         * rule, which this site applied inline until [PATFACTS] step 3.0. */
        pcrec_facts_seal_e2(&cx, root);

        /* The DFA pair is built when the DFA IS the engine, and also when the VM
         * wants it as its prefilter (§6.1) — but NOT for `--engine=vm`, where the
         * prefilter is deliberately off (D44/R21 E-6) and so nothing needs an
         * automaton at all. That is what makes `--engine=vm` a genuinely
         * independent second derivation of the match span rather than an echo of
         * the DFA's: it is not merely told to ignore the DFA's answer, the DFA is
         * never constructed.
         *
         * [SEL-1] On the retry this condition is false by construction —
         * `fit.chosen != ENGM_DFA` and `fit.prefilter == false`, both set by
         * `forces_dfa_overflow`'s exclusion above — so this attempt never
         * repeats the construction that just overflowed: the plan row's cost
         * bound (at most one refused build dearer than `--engine=vm`) holds
         * because there is no SECOND attempt at the same automaton, only a
         * second attempt at the PIPELINE with that automaton already known
         * to be unbuildable. */
        /* [OPT-REVEND] L0 the path derivation's `body` bit, spelled once in
         * src/gen/emit_dfa.c (`pcrec_artifact_has_dfa_scan`): a DFA-shaped
         * body is emitted iff the DFA wins or the VM gets a prefilter. */
        if (pcrec_artifact_has_dfa_scan(&cx)) {
            /* [UCP] U3 T4 row 1: a context set this encoding cannot express
             * byte by byte has no all-byte machine, so both NFAs are ISLAND
             * builds (character edges, `Nfa.lower.island`). Selection's `island`
             * row decided it (`Ctx.island_route`, src/opt/select_engine.c)
             * and made the pattern DFA-only, so there is no prefilter
             * customer and the collapse below never fires. */
            const bool island = cx.island_route;
            /* [OPT-4] THE PREFILTER'S LANGUAGE (K39; docs/design/
             * prefilter_count_independence.md §4, as re-ruled). The decision
             * sits HERE, above the choice of the exact NFA's lowering and its
             * build ([ENG-TDFA] U4d-ii, fixcap_design.md §4.2): every input
             * exists before any machine does, and whether the prefilter's
             * language is exact is itself an input of which engine may finish
             * the search. The machines it asks for are built below, and
             * nothing after that build may see two.
             *
             * FRANK'S RULING B (2026-08-29): THE DEFAULT IS THE EXACT
             * LANGUAGE. There is no state-count knee any more — the collapsed
             * prefilter is a LADDER ATTEMPT, taken only when `compile_driver`
             * has already watched something fail and set `collapse_reason`
             * (a DFA state cap overflowing, or an emitted-size cap refusing
             * the exact artifact). The knee was ruled out on a MEASURED
             * regression rather than on taste: `(a{1,3}){65}` in
             * tests/base/d27_k23_ambiguous_decomposition.rxt collapsed at 392
             * exact NFA states and went from answering in 0.00 s to
             * exhausting the step budget after 13.34 s on its broken-run
             * subjects, because a superset prefilter cannot supply the
             * `prefilter-window` ceiling those cases depend on.
             *
             * THE FIRST CONJUNCT IS THE WHOLE SAFETY ARGUMENT. `chosen !=
             * ENGM_DFA` means these machines' ONLY customer is the VM's
             * prefilter — a filter, which owes a sound rejection and a lower
             * bound on the start and nothing else (§2 H1/H2). When the DFA is
             * the ENGINE its machine IS the answer and a superset would be a
             * miscompile; that case never reaches this branch.
             *
             * THE SECOND ASKS WHETHER THERE IS ANYTHING TO COLLAPSE, so a
             * pattern with no counted repeat never pays for a second build
             * that would produce the identical machine.
             *
             * THE THIRD IS THE SELECTOR, and it is now entirely
             * caller-or-driver driven: `PCREC_FORCE_PREFILTER_COLLAPSE` (the
             * only route to literal count-INDEPENDENCE), or a rung the driver
             * decided to try. `PCREC_NO_PREFILTER_COLLAPSE` denies both.
             *
             * The rebuild is into the SAME `Nfa`: `pcrec_build_nfa` resets `n`
             * and `nst` reuses the Job-owned array, so the discarded exact
             * machine costs no allocation and — the expensive half —
             * determinization never runs on it. */
            const uint64_t pfc_flags = cx.opt->flags;
            const bool pfc_deny  = pcrec_flags_has(pfc_flags, PCREC_NO_PREFILTER_COLLAPSE);
            const bool pfc_force = pcrec_flags_has(pfc_flags, PCREC_FORCE_PREFILTER_COLLAPSE);
            /* [OPT-4.1] READ, NOT RE-CALLED: the E1 kind mask is the one
             * derivation, and T2's `nullable-collapsed` row (src/opt/
             * select_engine.c) reads the same bit, so the two conjuncts
             * cannot drift (they did — r47sel finding 1). */
            const bool pfc_rep   =
                (pcrec_fact_kinds(&cx) & PF_KIND_COLLAPSIBLE_REP) != 0;
            const bool pfc_rung  = cx.collapse_reason != CR_NONE;
            /* [OPT-4.1] THE FOURTH CONJUNCT IS SPLIT OFF so the DECISION and
             * the DECLINE are the same expression with one term negated, and
             * the `_WHY` ladder below can branch on which of the two happened
             * without re-walking anything (D81).
             *
             * A NULLABLE COLLAPSED LANGUAGE IS NOT WORTH BUILDING: it admits a
             * zero-length match at every position, so the filter can never
             * dismiss one (pcrec-bench O-10 item 3 measured 1.2-9.9x slower
             * than no prefilter at all). `select_engine.c`'s own conjunct is
             * what handles the RUNGS — there the decline drops the prefilter
             * entirely, because the exact machine is what failed — so what
             * reaches THIS line nullable is `-fprefilter-collapse` on a
             * pattern that already has a working exact prefilter, and the
             * right answer there is to keep it. */
            const bool pfc_wanted = cx.job->fit.chosen != ENGM_DFA
                                 && !pfc_deny
                                 && pfc_rep
                                 && (pfc_force || pfc_rung);
            /* [OPT-4.1] `-fprefilter` OVERRIDES THE DECLINE HERE TOO, and this
             * conjunct is what makes `limits.md` §3.3's promise true rather
             * than nearly true: without it, `-fprefilter` on a pattern the
             * SIZE rung is rescuing would decline the collapse, keep the exact
             * prefilter that the cap already refused, and REFUSE a pattern
             * that compiles today. `select_engine.c` states the rule (do-or-
             * die: the decline's alternative is no prefilter, which is exactly
             * what an explicit `-fprefilter` forbids); this is its second
             * site, because the two sites decline different things — a
             * PREFILTER there, a LANGUAGE here — and a request for a prefilter
             * that only the collapsed language can supply is honoured, not
             * silently answered with a refusal. */
            const bool pfc_prefilter_forced =
                pcrec_flags_has(pfc_flags, PCREC_FORCE_PREFILTER);
            /* [OPT-4] THE DECISION AND ITS REASON ARE WRITTEN TOGETHER, from
             * ONE row of T3 (`pflw_rows[]`, [DEC-FALLBACK] §1.5, D81's
             * "decision and reason together" as a table): the row that
             * applies gives both the collapse and `VM_PREFILTER_LANG_WHY`,
             * which is what makes `prefilter_lang_why >= PFLW_FORCED` iff
             * `prefilter_collapsed` a structural fact on an attempt whose
             * machines were built. It covers the
             * `chosen != ENGM_DFA` conjunct for free: a DFA artifact takes no
             * VM prefilter decision, emits no stamp, and lands in the
             * non-collapsing rows.
             *
             * A RUNG BEATS THE FLAG when both apply (T3's row 1 before row 2),
             * because the rung is the more specific fact: a caller who passed
             * `-fprefilter-collapse` AND hit the size cap is better served by
             * "the cap refused the exact artifact" than by "you asked for it". */
            const PflwSel pfls = { &cx, pfc_wanted, pfc_prefilter_forced, pfc_rep,
                                   cx.collapse_reason };
            const PflwRow *pflw = pflw_walk(&pfls);
            const bool collapse = pflw->collapse;
            cx.job->fit.prefilter_lang_why = pflw_value(pflw, cx.collapse_reason);
            /* [ENG-TDFA] U4d WHO FINISHES THE SEARCH, written before any
             * machine because it picks the lowering below: the DFA, where
             * selection left the split open, the row above keeps the
             * pattern's own language and no split of this compile was
             * declined (fixcap_design.md section 4.1, conditions 4 and 6; its
             * condition 3, a prefilter is built, is this block's own). */
            if (cx.job->fit.split_open && !collapse && !split_denied) {
                cx.job->fit.search = ENGM_DFA;
                cx.product.dfa = true;   /* the search is built from the product */
            }
            /* [CHECKERS] U2 the exact pair's lowering record (checkers.md
             * §3.1's build-site table): PRODUCT where the DFA finishes the
             * search (the search, and the match-here and retry machines built
             * over the same NFA), ERASE where the pair is only the VM's
             * prefilter (a superset, today's). The island builds keep
             * today's lowering: 6.1's island row excludes the product. */
            const NfaLower *exact_lo = cx.job->fit.search == ENGM_DFA
                                       ? &pcrec_nfa_lower_product
                                       : &pcrec_nfa_lower_erase;
            /* K179 THE EXACT NFA IS THE MACHINE THAT CROSSED THE NFA CAP: on a
             * [SEL-1] retry whose arrival was that cap (`dfa_overflow_nfa_cap`,
             * latched from the first overflow) it is not rebuilt first, since
             * it could only cross again; the collapse below builds the
             * count-collapsed one directly, and `prefilter_nfa_states` then
             * reads the cap, a lower bound (`prefilter_nfa_over`). A retry
             * whose collapse gate declines still builds the exact NFA. */
            const bool exact_unbuilt = cx.dfa_overflow_nfa_cap != 0 &&
                                       cx.collapse_reason == CR_SEL1;
            /* A limit crossed in the builds below comes before the fork: the
             * forecast then says whether this is a one-pass run. */
            cx.one_pass_foreseen = cx.scan_bound.takes->present;
            if (!exact_unbuilt)
                pcrec_build_nfa(&cx, root, &cx.job->nfa, false, false,
                                island ? &pcrec_nfa_lower_island : exact_lo, false);
            /* The exact NFA size is recorded on every path, including the ones
             * that never consult it, because a stamp that omits the number
             * where it did not fire cannot be told from one where the
             * measurement never happened. `prefilter_collapsed` below is a
             * fact about the machines BUILT, so it is written with them: an
             * attempt whose exact build refuses was never collapsed, which
             * the ladder's collapse rung reads (`fit_collapse_applies`). */
            cx.job->fit.prefilter_nfa_over = exact_unbuilt;
            cx.job->fit.prefilter_nfa_states = exact_unbuilt
                ? (unsigned)cx.dfa_overflow_nfa_cap : (unsigned)cx.job->nfa.n;
            cx.job->fit.prefilter_sizecap_bytes = cx.size_cap_bytes;
            cx.job->fit.prefilter_sizecap_limit = cx.size_cap_limit;
            /* [DEC-FALLBACK] B1: the `gate` record, T3's row (§1.5) and the
             * PFLW it wrote; route = the collapse reason. Until B5 the row
             * was read off the PFLW, so the trace compare against a pre-B5
             * parent is what held T3 to the ternary it replaced. */
            PCREC_CAND_TRACE_RECF("gate",
                pcrec_cr_trace_name(cx.collapse_reason), "gate", "%s pflw=%s",
                pflw->name,
                (const char *const[]){ "exact", "no-rep", "nullable", "forced",
                                       "sel1", "sizecap" }[cx.job->fit.prefilter_lang_why]);
            if (collapse)
                pcrec_build_nfa(&cx, root, &cx.job->nfa, false, true,
                                &pcrec_nfa_lower_erase, false);
            else if (exact_unbuilt)   /* the gate declined: the exact one it is */
                pcrec_build_nfa(&cx, root, &cx.job->nfa, false, false,
                                island ? &pcrec_nfa_lower_island : exact_lo, false);
            cx.job->fit.prefilter_collapsed = collapse;
            /* WHICH SCAN: the scan-choice table's row (src/opt/scan_choice.c),
             * recorded here once an attempt; the shape follows from it. */
            pcrec_scan_choice_record(&cx, root);
            const PcrecScanRow *const scan = pcrec_scan_choice_of(&cx);
            cx.job->engine = scan->scan;
            /* the forward NFA is built, and its machines are not: the row's
             * `present` reaches them, and every later build, from here */
            cx.job->nfa.lower.present = scan->present;
            if (cx.job->engine == PCREC_ENG_UNANCH) {
                /* D7 fast path: O(n) unanchored forward + reverse machines */
                pcrec_nfa_wrap_unanchored(&cx, &cx.job->nfa, PCREC_WRAP_GATE_COMPILE);
                /* [PATFACTS] E3: the wrapped forward NFA is final here and
                 * nowhere else (design §3) — the ENG_ATTEMPT arm below never
                 * seals it. The first E3 ask is scanedge's, just below. */
                pcrec_facts_seal_e3(&cx);
                NfaLower rev_lo = island ? pcrec_nfa_lower_island
                                  : collapse ? pcrec_nfa_lower_erase : *exact_lo;
                rev_lo.present = scan->present;
                pcrec_build_nfa(&cx, root, &cx.job->rnfa, true,
                                island ? false : collapse, &rev_lo, false);
                pcrec_build_min_dfa(&cx, &pcrec_bs_search, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
                pcrec_facts_seal_e4(&cx);
                /* One attempt answers this pattern, which only the machine
                 * could tell (`^abc|(?!)x`): today's search stays (r383 F2). */
                if (scan->present &&
                    pcrec_dfa_starts_only_at_0(&cx, &cx.job->dfa, cx.job->nfa.prime))
                    return one_pass_over(&cx, &dmemo, this_run, "one-attempt");
                pcrec_build_min_dfa(&cx, &pcrec_bs_reverse, &cx.job->rnfa,
                                    &cx.job->rdfa, cx.job->rnfa.start);
                /* [OPT-5] The scan edge is a property of the FINAL transition
                 * table, so it runs after minimization on each machine and
                 * before anything reads one. The reverse pass gets it on the
                 * same line as the forward one, which is the whole point of
                 * its being a table property rather than a pattern one
                 * (docs/dev/opt5_step0_profile.md §3.1: the reverse walk is
                 * the identical dependent-load shape). */
                /* [OPT-EDGE] STEP 1.1 — precondition (8)'s input is the
                 * EMITTER's axis-B answer for this machine, asked here
                 * because the pass runs before any form is derived and
                 * `unanch_start` is invariant under it (the predicate's own
                 * header carries that argument, and `dfa_form_derive` checks
                 * the agreement from the other side). The reverse machine
                 * carries no prefilter — every axis-B candidate requires
                 * `s->forward` — so it answers false through the axis rather
                 * than through a constant written here. */
                /* [OPT-VEDGE] the last argument is each walk's direction:
                 * the forward scan ends at `n`, the reverse one starts
                 * there (src/opt/scanedge.c, precondition (3)). */
                /* [UCP] U3 an island machine gets NO scan edge (hazard H2,
                 * ucp_design.md §3.8: a skip would step a character's bytes
                 * one at a time) and none of the optional machines below,
                 * each of which steps bytes: its one walk is the `island`
                 * LOCATE row's (src/gen/emit_dfa.c). The iterator's retry
                 * machine is the one kept: built from the same island NFA,
                 * it is an island machine, walked by the island retry. */
                if (island) {
                    build_notempty_dfa(&cx);
                } else {
                    pcrec_scanedge_dfa(&cx, &cx.job->dfa,
                                       pcrec_dfa_scan_state_written(&cx, &cx.job->dfa), true);
                    pcrec_scanedge_dfa(&cx, &cx.job->rdfa,
                                       pcrec_dfa_scan_state_written(&cx, &cx.job->rdfa), false);
                    build_notempty_dfa(&cx);
                    build_anchored_dfa(&cx);
                    /* D164 B3 the `rev-end` walk's form, once the three machines
                     * exist (endmark.md §R.2.1's order). */
                    if (pcrec_revend_form_asked(&cx)) revend_choose_form(&cx, root);
                    /* [LANDWALK] ML, once the three machines are final (a
                     * `tagged` form may have swapped the forward one). */
                    lmwalk_build(&cx, root);
                }
            } else {
                /* [UCP] U3 the attempt engine's island is a follow-up
                 * (ucpu3b_report.md §0): selection's `island` row refuses a
                 * start anchor beside the set (`pcrec_start_anchor_of`, the
                 * AST form of the test just above), so none arrives here. */
                if (island)
                    pcrec_ctx_fail(&cx, 0, "internal error: a start anchor "
                                   "reached the character-stepped DFA past "
                                   "selection's `island` row");
                /* [LIM-2] N1: the cap is the GOTO row's, with the
                 * raise-only per-compile override (`pcrec_limit_value`). */
                pcrec_build_min_dfa(&cx, &pcrec_bs_attempt, &cx.job->nfa,
                                    &cx.job->dfa, cx.job->nfa.start);
                pcrec_facts_seal_e4(&cx);
                /* The "every way passes a start anchor" walk against the
                 * machine: a yes of the walk means no attempt past the first
                 * can match. The converse is not claimed (the machine also
                 * drops branches that cannot match), as with the one-position
                 * reading, which `emit_attempt` holds to the machine. */
                if (pcrec_start_anchor_all(root) &&
                    !pcrec_dfa_interior_dead(&cx.job->dfa))
                    pcrec_ctx_fail(&cx, 0, "internal error: the tree says every "
                                   "way to match passes a start anchor, but the "
                                   "machine can start past the first attempt");
                build_notempty_dfa(&cx);
                /* [OPT-5] NOT run on ENG_ATTEMPT's machine, and the reason is
                 * [OPT-3]'s own for exempting that engine one row earlier:
                 * its states are LABELS and a step is
                 * `goto *targets_K[byte_class[...]]`, so there is no
                 * loop-carried table load to shorten -- the cell already IS
                 * the thing the hardware consumes. Leaving the pass out here
                 * is also what keeps every `^`-anchored artifact in the tree
                 * byte-identical across this change. */
            }
        } else {
            pcrec_facts_seal_e4(&cx);   /* this attempt builds no machine */
        }
        pcrec_facts_seal_e5(&cx);
        if (pcrec_harness_lever_on(pcrec_harness_of(&cx), LEVER_FINISH_LISTING))
            pcrec_mark_finish_listing(&cx, root);
        if (cx.job->nfa.nchk && !pcrec_checker_bearing(&cx))
            pcrec_ctx_fail(&cx, 0, "internal error: the machines hold a checker "
                           "and the attempt records no lookaround product and "
                           "no '&'");

        /* [NEVER-MATCH] A VM HYBRID WHOSE MACHINES ADMIT NO MATCH IS THE DFA
         * ENGINE'S EMPTY ARTIFACT. The prefilter's language is a superset of
         * the pattern's (the hybrid's own soundness, which already answers
         * every search "no match" here), so its empty machines prove the
         * pattern matches nothing, and the DFA emitter's existing `empty`
         * LOCATE row writes the constant matcher off the same machines: one
         * empty mechanism, reached from a second route. Not under a forced
         * engine or `-fprefilter` (do-or-die: the caller named the VM or its
         * prefilter). `--emit-ir` runs this same compile, so it refuses
         * (`ir_refuse`) as on any DFA artifact. A callout pattern never has a prefilter, so
         * no callout is skipped. */
        if (cx.job->fit.chosen != ENGM_DFA && cx.job->fit.prefilter &&
            cx.opt->engine == PCREC_ENGINE_AUTO &&
            !pcrec_opt_has(cx.opt, PCREC_FORCE_PREFILTER) &&
            pcrec_fact_never_matches(&cx) == PF_NEVER_MACHINE) {
            cx.job->fit.chosen = cx.job->fit.search = ENGM_DFA;
            cx.job->fit.prefilter = false;
        }

        /* [ART-SIZE] The size term's verdict, for the artifact's own stamp
         * (D81). SEVEN values, because the first design's three hid four
         * reachable states behind "default" and a check could not tell "the
         * term was denied" from "it ran and the artifact was below the
         * threshold" from "it ran and the bar declined its K" (r40 S9, R5).
         * Read off T4 (`st_whys[]`, [DEC-FALLBACK] §1.6), whose row order is
         * the precedence; `cap-rescue` is T1's `unroll-rescue` cell. */
        const StWhySel stws = { defo.unroll_k, st_phase, defo.flags, st_rescue,
                                st_final_k != st_k[0], st_capexcl };
        cx.size_term_why = st_why_walk(&stws);

        /* [DEC-FALLBACK] B1: the `stwhy` record, T4's row (§1.6): the token. */
        PCREC_CAND_TRACE_REC("stwhy", "-", cx.size_term_why, "st-why");

        /* [COMPOUND] THE WALK (compound.md §A.3): on P's plain compile, its
         * machines built and nothing emitted, `compound_rows[]` decides
         * whether this attempt emits a compound (the shell) or the plain
         * artifact. Every engine walks: a row's own conjuncts decide (split's
         * A1 declines a VM P), so the engine test is not a second gate. */
        /* [UCP] U3 a compound's parts are byte machines: none for an
         * island artifact.
         * [K175] NO ENTRY-POINT TEST HERE, on purpose: the choice is the
         * PATTERN's. A part compiles the target's own text, so it takes the
         * parent's definition set and composer (the same two this compile
         * holds, `walk_part`), and a target calling a definition decides the
         * split as the inline `(?(DEFINE)...)` spelling does; a part compile
         * that DECLINES is the named decline A1b, and one that fails for any
         * other cause fails this compile (K235). */
        if (rs->comp_state == COMP_WALK && !cx.job->nfa.lower.island) {
            pcrec_compound_walk(&cx, root);
            if (cx.job->comp_shell) cx.comp_stamp = cx.job->comp_shell->row;
            else parts_unsay(&cx);
        }
        /* a compound's groups are its parts' to find, but for the retry's, which
         * is a machine of its own */
        if (!cx.job->comp_shell || pcrec_iter_retry_of(&cx)->needs)
            pcrec_mark_finish_attach(&cx, root);
        if (cx.job->fit.chosen == ENGM_VM) pcrec_emit_vm(&cx, root);
        else                               pcrec_emit_dfa(&cx);
        /* [INLINE-C] stage 2 the segment block, LAST in the `.c` and after
         * every engine's text (inline_c.md §3.1): nothing it writes can
         * reach the matcher, and no `#line` needs restoring after it. */
        pcrec_emit_code_block(&cx, &cx.job->csb);

        /* [EMIT-VERB] (D112) THE REGION BALANCE, checked at the one moment
         * every buffer is finished. An `pcrec_sb_cmt_open` with no matching close
         * mutes the rest of ITS buffer, so under `-fno-comments` the artifact
         * is silently TRUNCATED and under the default it is byte-identical —
         * the failure is invisible to every identity gate and shows up as a C
         * syntax error in somebody else's build. The measured instance: a
         * prefilter helper gained an open and no close, and four artifacts
         * ended mid-function. Checked unconditionally, because the cost is
         * four integer tests and the alternative is finding it downstream. */
        {
            const StrBuf *const bufs[] = { &cx.job->csb,  &cx.job->hsb,
                                           &cx.job->vmsb, &cx.job->scr_test };
            for (size_t bi = 0; bi < sizeof bufs / sizeof bufs[0]; bi++) {
                if (bufs[bi]->cmt_depth != 0)
                    pcrec_ctx_fail(&cx, 0, "internal error: the emitter left a "
                                     "comment region open (an pcrec_sb_cmt_open "
                                     "with no pcrec_sb_cmt_close)");
                /* [MEMFN] RQ-3 the same balance for the SIMD bracket: an open
                 * one would leave its bytes counted by no decision view. */
                if (bufs[bi]->simd_open)
                    pcrec_ctx_fail(&cx, 0, "internal error: a SIMD bracket was "
                                     "left open (a simd_open with no simd_close)");
            }
            /* [XARCH-DEV] U3 the CPU target's region likewise: an open one
             * would put `main` and the consumer's code after the artifact
             * under the target's features. */
            if (cx.job->region_open)
                pcrec_ctx_fail(&cx, 0, "internal error: the CPU target's region "
                               "was left open (no pcrec_emit_artifact_end)");
        }

        /* [MEMFN] R4a′: the kit's stamps over the engines' mark, from the
         * finished text (src/gen/memfn_stamps.c), so the size measured below
         * is the artifact shipped. */
        pcrec_memfn_stamps_render(&cx);

        /* [ART-SIZE] MEASURE, then let the phase machine decide (D84;
         * docs/design/artifact_size_term.md §3.3, §4.4). The measurement is
         * the same on every attempt; what differs is whether this attempt is
         * allowed to ANSWER — a ladder rung's figures are a datum, never a
         * refusal and never an artifact. */
        size_t emit_tot, emit_code;
        {
            /* [MEMFN] RQ-3 the DECISION view: the text's measure minus the
             * CPU-guarded text's (D155 item 9, Q-R9-9: the caps exclude guarded
             * SIMD bytes), so the size term, the ladder, the caps and every
             * figure a refusal or warning quotes read the SIMD-off size. */
            PcrecEmitSize zc = pcrec_sb_size_decide(&cx.job->csb);
            if (defo.header_name && cx.job->hsb.len) {
                PcrecEmitSize zh = pcrec_sb_size_decide(&cx.job->hsb);
                zc.total += zh.total; zc.prose += zh.prose; zc.tables += zh.tables;
            }
            emit_tot = emit_size_total(&zc);
            emit_code = emit_size_code(&zc);
        }
#ifdef PCREC_SIZE_FLOOR_CHECK
        /* K151 THE EARLY STOP's TWO PREMISES, held on every complete attempt
         * (tests/codegen/run_size_term.sh section 11 builds this): the floor
         * never passes the finished code, and the handoff answer asked at the
         * first floor is what the emitter then wrote. */
        if (cx.size_floor_max > emit_code || cx.size_floor_total_max > emit_tot)
            pcrec_ctx_fail(&cx, 0, "internal error: early size floor %llu/%llu is past "
                           "the finished code/source, %zu/%zu bytes", cx.size_floor_max,
                           cx.size_floor_total_max, emit_code, emit_tot);
        if (cx.size_floor_asked && cx.size_floor_handoff != cx.job->req_handoff_vm)
            pcrec_ctx_fail(&cx, 0, "internal error: the early handoff answer is %d "
                           "and the emitter wrote %d", (int)cx.size_floor_handoff,
                           (int)cx.job->req_handoff_vm);
#endif
        const unsigned long long cap_code =
            pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_VM_EMIT_CODE_BYTES));
        const unsigned long long cap_tot  =
            pcrec_limit_value(&cx, PCREC_LIMIT_ID(PCREC_MAX_EMIT_BYTES));

        /* [ENG-TDFA] U4d A SPLIT THE SIZE TERM WOULD ANSWER IS DROPPED
         * (fixcap_design.md section 4.1, condition 7), before the term notes
         * it: the term chooses `K` from the figures of artifacts of ONE shape,
         * and the match-here text must be today's, whose `K` today's figures
         * choose. Asked of every such split, below the threshold too: today's
         * artifact is the larger one and may be past it. */
        if (pcrec_fit_split(&cx.job->fit) && size_term_applies(&cx, &defo)) {
            FIT_TRACE(&cx, fit_rung_of(FIT_DECLINE_SPLIT)->name, 0, "fb-split-term");
            split_drop(&cx, &split_denied);
            continue;
        }
        if (st_phase == ST_DEFAULT) {
            st_k[0] = defo.unroll_k > 0 ? defo.unroll_k : PCREC_DEFAULT_UNROLL_K;
            st_ok[0] = true; st_code[0] = emit_code; st_total[0] = emit_tot;
            st_nodes[0] = cx.job->vm_emitted_nodes;
            st_fc[0] = cx.job->vm_frame_capacity;
            st_sc[0] = cx.job->vm_subject_ceiling;
            st_whylen[0] = strlen(cx.size_term_why);
            /* DOES THE TERM RUN? Every condition is a reason NOT to, and each
             * is a separate sentence in the design: an explicit `--unroll=`
             * is a value the caller chose and the term never overrides it; the
             * deny flag is `-fno-size-term`; the DFA has no counter rung to
             * unroll; and below the threshold the term is a measured no-op on
             * 99.72 % of the corpus, which is what keeps it free. */
            /* THE COUNTER-RUNG GATE, and it is not an optimisation — it is
             * what keeps the term from charging for work it provably cannot
             * do. `K` is the COUNTER rung's chunking factor and affects
             * nothing else, so an artifact that never took that rung is
             * byte-identical at every K and the ladder is five wasted
             * pipeline runs.
             *
             * MEASURED, and this gate exists because the ladder without it
             * caused a real regression: `(a|b){0,30000}` takes ~23 s to emit
             * and its artifact is rungs 0x1 (CURSOR only, no COUNTER), so the
             * ladder multiplied a 23 s compile into a 140 s one and pushed
             * tests/resource's K7 shape past its 45 s CPU ceiling. The corpus
             * sweep never caught it because that pattern lives in the resource
             * suite, not in the `.rxt` corpus — a population nobody counted,
             * which is this project's oldest lesson and was mine to relearn.
             *
             * AND THE THRESHOLD IS ON `emit_code`, NOT ON THE TOTAL, for the
             * same reason one level up: `K` moves CODE and cannot move a table
             * by a byte, so gating on total size runs the ladder on artifacts
             * it provably cannot shrink. The corpus's largest artifacts are
             * exactly that shape — `((a)|ab){4000}c` is 651,552 bytes of which
             * only 32,440 are code — and the ladder on them was five wasted
             * pipeline runs on the biggest patterns in the suite, which is
             * what pushed tests/counterk and three identity checks over their
             * CPU ceilings. Gating on code skips all of them and still runs
             * the ladder on every pattern it can help (nested N=8: 283,212
             * code bytes; K41 witness 1: 1,718,425). */
            bool run = size_term_applies(&cx, &defo) &&
                       emit_code > (size_t)size_term_threshold;
            if (run) {
                st_phase = ST_LADDER; st_idx = 0;
                job_cleanup(&cx);
                continue;
            }
            st_final_k = st_k[0];
        } else if (st_phase == ST_LADDER) {
            st_k[st_idx + 1] = SIZE_TERM_LADDER[st_idx];
            st_ok[st_idx + 1] = true;
            st_past_nodes = true;
            st_code[st_idx + 1] = emit_code; st_total[st_idx + 1] = emit_tot;
            st_nodes[st_idx + 1] = cx.job->vm_emitted_nodes;
            st_fc[st_idx + 1] = cx.job->vm_frame_capacity;
            st_sc[st_idx + 1] = cx.job->vm_subject_ceiling;
            st_whylen[st_idx + 1] = strlen(cx.size_term_why);
            st_idx++;
            if (st_idx < SIZE_TERM_LADDER_N) { job_cleanup(&cx); continue; }
            {
                int fk = 0; bool rescue = false, capexcl = false;
                size_term_choose(st_k, st_ok, st_nodes, st_code, st_total,
                                 st_fc, st_sc, SIZE_TERM_LADDER_N + 1,
                                 cap_code, cap_tot, size_term_bar,
                                 st_rescue_ok, &fk, &rescue, &capexcl);
                size_ladder_seen(this_run, st_k, st_ok, st_code, st_total,
                                 st_fc, st_sc, SIZE_TERM_LADDER_N + 1, cap_code, cap_tot);
                if (run_is_one_pass(&cx) && rescue &&
                    row_ends_one_pass(fit_rung_of(FIT_UNROLL_RESCUE), this_run->may_hold))
                    return one_pass_over(&cx, &dmemo, this_run, fit_rung_of(FIT_UNROLL_RESCUE)->name);
                st_final_k = fk; st_rescue = rescue; st_capexcl = capexcl;
            }
            st_phase = ST_FINAL;
            job_cleanup(&cx);
            continue;
        } else if (st_phase == ST_FINAL) {
            /* ST_FINAL — THE RE-EMISSION IDENTITY CONTROL (the manager's
             * condition 2, and what replaces r40 R3's sabotage). The ladder
             * chose this K from a DIFFERENT attempt's numbers; if re-emitting
             * it now produces different bytes, then state leaked across
             * attempts and every figure the ladder reasoned over is suspect.
             * R3's own hazard — the emitter annotating the shared AST — cannot
             * arise here, because each attempt re-parses and gets a FRESH AST;
             * this check is what makes that a verified property rather than an
             * argument.
             *
             * [K285], [K286] No row can stand between the ladder and this
             * attempt: every row starts the term over, so a FINAL attempt
             * runs under the rows its ladder measured. */
            size_t wl = strlen(cx.size_term_why);
            for (int i = 0; i <= SIZE_TERM_LADDER_N; i++) {
                if (!st_ok[i] || st_k[i] != st_final_k) continue;
                /* Exact, once the artifact's own verdict string is discounted
                 * on both sides. THIS CHECK EARNED ITSELF ON ITS FIRST RUN:
                 * un-adjusted it fired on K41 witness 1 with a 3-byte delta,
                 * which is exactly strlen("size-model") - strlen("default") —
                 * a ladder trial stamps `"default"` because the decision has
                 * not been made yet, and the final attempt stamps the verdict.
                 * A tolerance would have hidden that; subtracting the known
                 * term explains it and leaves every other byte under guard.
                 * Node count is compared UNADJUSTED, because no stamp can
                 * move it — it is the quantity the ladder actually selects on. */
                if (st_nodes[i] != (size_t)cx.job->vm_emitted_nodes ||
                    st_code[i] - st_whylen[i] != emit_code - wl ||
                    st_total[i] - st_whylen[i] != emit_tot - wl)
                    pcrec_ctx_fail(&cx, 0,
                             "internal error: re-emitting at --unroll=%d gave "
                             "%zu nodes %zu/%zu bytes, the ladder measured "
                             "%zu nodes %zu/%zu -- state leaked across attempts",
                             st_final_k, (size_t)cx.job->vm_emitted_nodes,
                             emit_code - wl, emit_tot - wl,
                             st_nodes[i], st_code[i] - st_whylen[i],
                             st_total[i] - st_whylen[i]);
                /* a check that stops being asked is silent otherwise
                 * (run_fallback_table.sh (i) counts this record) */
                PCREC_CAND_TRACE_RECF("remeasure", "-", "remeasure", "K=%d fired=%#x",
                                      st_final_k, rs->fit_fired);
                break;
            }
        }

        /* THE CAPS REFUSE HERE, and only here: on the DEFAULT attempt when the
         * term did not run, or on the FINAL attempt once the ladder has taken
         * its best shot. Nothing is written past a cap (D84 addendum) and the
         * figures quoted are the ones the caller's own artifact has. */
        if (emit_code > cap_code) refuse_code_size(&cx, false, emit_code, cap_code, emit_tot > cap_tot);
        if (emit_tot > cap_tot) refuse_total_size(&cx, false, emit_tot, cap_tot);

        /* K207 the probe fits, so the refusal it follows may name `--unroll=1`. */
        if (st_phase == ST_PROBE) {
            /* a one-pass artifact without its match-here machine ships only
             * where today's compile fits too (`compile_fitted`) */
            const bool lost = lost_match_here_matters(&cx) && cx.job->adfa.overflowed;
            if (err) *err = late_err;
            size_refusal_final(err, &late_ref, late_own, &raise_any, lost ? 0 : 1);
            job_cleanup(&cx);
            pcrec_dfa_memo_free(&dmemo);
            return -1;
        }

        /* [COMPOUND] THE HARNESS LEVER (compound.md §A.11): the complete
         * admission ran -- the walk, the parts, the caps on the assembled
         * text -- and the compound fits, so the default build would ship
         * this row. The lever replaces only that last step: the next attempt
         * emits the plain text, stamped "forced-off". Never on a shipped
         * path (`PcrecEmitIn.harness` is the harness entry's alone). */
        if (cx.job->comp_shell &&
            pcrec_harness_lever_on(emit_in ? emit_in->harness : NULL,
                                   LEVER_COMPOUND_OFF)) {
            rs->comp_state = COMP_FORCED;
            job_cleanup(&cx);
            continue;
        }

        /* K180: on the attempt that ships, past every decline that can move
         * the pattern to the VM (the size ladder's runs AFTER emission). */
        if (cx.want_ir && cx.job->fit.chosen != ENGM_VM) ir_refuse(&cx);

        /* A one-pass run that lost its match-here machine, by the ladder's row
         * or by the machine's own state limit, is HELD by `compile_fitted`,
         * which runs today's compile next. */
        const bool lost_match_here =
            lost_match_here_matters(&cx) && (cx.anchored_dropped || cx.job->adfa.overflowed);

        /* [OPT-4] THE ADVISORY SIZE WARNING (Frank, 2026-08-29;
         * docs/spec/limits.md, cli.md). Emitted HERE — past both caps, on the
         * attempt that is about to succeed — so it describes the artifact the
         * caller actually receives, K's ladder and any collapse rung included,
         * and never fires on a trial the driver discarded. Like the notes
         * below it is kept with the artifact (`CompileRun.says`) and printed by
         * `compile_fitted`, which may hold this one and ship another.
         *
         * ONE LINE, and it names the two stamps that EXPLAIN the size rather
         * than only the size itself: a reader who is told "300,000 bytes" can
         * only shrug, while one told the unroll factor's reason and the
         * prefilter language's reason knows which lever to reach for. Both are
         * the VM's: a DFA artifact has neither, and is told what its size
         * follows ([CHECKERS] U7d). D26 tier 3 on the wording — this is pcrec's own diagnostic, not a PCRE2 one.
         *
         * NEVER A REFUSAL. The compile has already succeeded at this point and
         * nothing below reads the result; that is what makes it safe for a
         * config to lower, where lowering a CAP could manufacture someone
         * else's build failure. */
        if (defo.warn_emit_bytes && emit_tot > defo.warn_emit_bytes) {
            char why[128];
            if (cx.job->fit.chosen == ENGM_DFA)
                /* true of a table machine and of one written as code */
                snprintf(why, sizeof why, "The DFA grows with repeat counts%s. ",
                         cx.nbools ? ", alternatives and '&' filters"
                                   : " and alternatives");
            else
                snprintf(why, sizeof why, "Unroll factor K=%d (%s); prefilter "
                         "language %s. ",
                         defo.unroll_k > 0 ? defo.unroll_k : PCREC_DEFAULT_UNROLL_K,
                         cx.size_term_why ? cx.size_term_why : "default",
                         !cx.job->fit.prefilter ? "n/a (no VM prefilter)"
                         : pcrec_scan_says(&cx, SCAN_ASK_SIZE_WARNING) ? "count-collapsed" : "exact");
            says_add(&this_run->says,
                    "pcrec: warning: large artifact: %zu bytes of emitted C "
                    "source (%zu of code), over --warn-emit-bytes=%llu. "
                    "%sSee docs/spec/tuning.md for the levers, or raise/disable "
                    "the warning with --warn-emit-bytes.\n",
                    emit_tot, emit_code,
                    (unsigned long long)defo.warn_emit_bytes, why);
        }
        /* [LIM-2] N1 THE AUTO-FALLBACK NOTE. Printed HERE, past the recovery
         * point, on the attempt that is about to succeed — the WARN_EMIT_
         * BYTES block's own placement rule, applied to a different event:
         * never on a ladder trial the driver discarded, and never when the
         * eventual success has nothing to do with the budget (`budget_
         * fallback` is set only when THIS success followed a retry the
         * auto-route work budget itself triggered — a hard-cap overflow's
         * own successful fallback prints nothing new here, matching today's
         * behaviour). One line, naming the limit and its raise flag. */
        if (rs->budget_fallback)
            says_add(&this_run->says,
                    "pcrec: note: auto route's DFA attempt exceeded the "
                    "work budget (--max-auto-dfa-elems); falling back to "
                    "the VM instead of refusing. --engine=dfa pays the "
                    "full --max-subset-elems cap instead.\n");
        /* [K53-SELRETRY]/[K59-PREMUL] THE DROP LADDER'S OWN NOTES. Both may
         * fire on one artifact (the ordinal's own "up to and including"
         * shape), in RUNG ORDER (table order: a loop over the rows that
         * fired, each row's `note` cell), each naming only the ONE thing it
         * dropped — a single combined sentence would have to choose an order
         * to name two facts in, and this reads better as two short notes
         * than one long one. */
        for (size_t i = 0; i < sizeof fit_rungs / sizeof fit_rungs[0]; i++)
            if (fit_rungs[i].note.what && (rs->fit_fired >> i & 1u))
                size_drop_note(&this_run->says, fit_rungs[i].note.what, fit_rungs[i].note.cost);
        /* [PATFACTS] `--emit-facts` (design §11): the facts no pass asked
         * are forced HERE, after the artifact and every stamp exist, so the
         * extra asks cannot move a byte of it; then the listing's hook reads
         * the attempt's records. Only this, the FINAL
         * attempt's record, is ever listed. Each forced ask runs in its own
         * FAIL frame (src/facts/facts.c), so a failing one becomes that
         * fact's `decline:force-failed` row and the loop goes on. */
        /* [ENTRY-TABLE] E1 THE PART-LAYOUT RENDER (compound_entries.md §3.0
         * I5): every length decision above read the text with the marks'
         * bytes subtracted; the marks become attributes and stamp lines HERE,
         * before the prefix render. A spliced part leaves its marks to its
         * shell, as it leaves its prefix placeholder. */
        if (!(emit_in && emit_in->unrendered)) pcrec_part_layout_render(&cx);
        if (facts_hook) pcrec_facts_force_all(&cx);
        /* [K79] THE PREFIX RENDER: the one step that writes the caller's
         * prefix, after every decision and the force loop, before anything
         * outside the pipeline reads the text. A placeholder lead byte that
         * is not a placeholder means some other route put a raw \x01 in the
         * text; rendering around it would corrupt that byte silently. */
        if (!(emit_in && emit_in->unrendered) &&
            (!pcrec_sb_render_prefix(&cx.job->csb, user_prefix) ||
             !pcrec_sb_render_prefix(&cx.job->hsb, user_prefix) ||
             !pcrec_sb_render_prefix(&cx.job->irsb, user_prefix)))
            pcrec_ctx_fail(&cx, 0, "internal error: a raw \\x01 byte reached "
                           "the emitted text (the prefix placeholder's lead)");
        if (facts_hook) {
            /* The listing names stamps at the caller's prefix, so the hook
             * reads a view whose `prefix` is the real one; what follows reads
             * the placeholder again, by which the decisions are recorded. */
            hopt = defo;
            hopt.prefix = user_prefix;
            cx.opt = &hopt;
            pcrec_listing_free(&this_run->listing);
            facts_hook(&cx, &this_run->listing);
            cx.opt = &defo;
        }
        /* [COMPOUND] A PART's FACTS (compound.md §B.4's A4/A5, the
         * controller's call-site rows and pad): a declared projection of this
         * compile's own selections, read on the attempt that succeeded. */
        if (emit_in && emit_in->facts) {
            PcrecPartFacts *pf = emit_in->facts;
            char probe[PCREC_STARTPOS_GUARD_TEXT_MAX];
            pf->dfa = cx.job->fit.chosen == ENGM_DFA;
            pf->degraded = rs->fit_nseq != 0 || rs->fit_fired != 0;
            pf->end_seeded = pf->dfa && pcrec_cand_locate_end_seeded(&cx);
            pf->ncaps = pf->dfa ? pcrec_dfa_ncaps(&cx) : (int)cx.ncap + 1;
            pf->moving = cx.job->finish && !cx.job->comp_shell;
            pf->guarded = *pcrec_startpos_guard_text(&cx, probe, sizeof probe, "",
                                                     "p", "s", "n") != 0 ||
                          pcrec_opt_has(cx.opt, PCREC_FORCE_STARTPOS_ALIGN);
            pf->utf_check = pcrec_utf_check_on(&cx);
            pf->includes = pcrec_memfn_art_includes(&cx);
            pf->simd_guarded = cx.job->csb.simd_guarded;
            pf->simd_size = cx.job->csb.simd_size;
            pf->simd_instead = cx.job->csb.simd_instead;
            pf->scaf_guarded = cx.job->csb.scaf_guarded;
            pf->scaf_size = cx.job->csb.scaf_size;
            pf->copyable = !cx.job->pl.uncopyable;
            pf->layout_bytes = cx.job->csb.layout_bytes;
            if (!pf->hold || !pf->dec_hold || !cx.job->memfn_forms)
                pcrec_ctx_fail(&cx, 0, "internal error: a part's facts have no "
                               "hold or its forms were never stamped");
            /* [K163] the copy leaves this compile's arena on THIS compile's
             * channel (a failure refuses here, so this compile's own
             * teardown runs), and is owned by the walk's hold from the store
             * on (a later refusal here strands nothing) */
            pf->memfn_forms = part_forms_copy(&cx, pf->hold, cx.job->memfn_forms);
            pf->decs = part_decs_copy(&cx, pf->dec_hold);
            pf->find_consulted = find_union | pcrec_find_asked(&cx);
            pf->meas_consulted = meas_union || cx.job->meas_consulted;
        }
        /* [ARENA-SCOPES] L2: no scope open on a successful attempt, checked
         * before the first take so a refusal strands no taken string */
        if (this_run->one_pass_denied)
            this_run->match_here_searches = pcrec_dec_is_str(&cx, "DFA_MATCH", "search-filter");
        pcrec_scope_check_closed(&cx.arena);
        pcrec_lower_shared_check(&cx);
        /* [CHECKERS] U2c-2 and the frame stack balanced: every frame armed
         * above the attempt's was popped (an internal error otherwise) */
        pcrec_frame_pop(&cx, &top);
        cx.job->out_c  = pcrec_sb_take(&cx.job->csb);
        cx.job->out_h  = defo.header_name ? pcrec_sb_take(&cx.job->hsb) : NULL;
        cx.job->out_ir = ir_out ? pcrec_sb_take(&cx.job->irsb) : NULL;
        out->c_src = cx.job->out_c;   cx.job->out_c  = NULL;
        out->h_src = cx.job->out_h;   cx.job->out_h  = NULL;
        if (ir_out) { *ir_out = cx.job->out_ir; cx.job->out_ir = NULL; }
        this_run->lost_match_here = lost_match_here;
        if (lost_match_here)
            one_pass_say(emit_in, "lost-match-here",
                         cx.anchored_dropped ? "drop-anchored" : "match-here-limit");
        job_cleanup(&cx);
        pcrec_dfa_memo_free(&dmemo);
        return 0;
    }
    /* EXHAUSTION IS A DEFECT, AND IT MUST SAY SO (r42 critic-sem S8).
     * `COMPILE_MAX_ATTEMPTS` is tight — a DFA attempt, [SEL-1]'s two overflow
     * rungs, [OPT-4]'s size rung, up to TWO full runs of the five ladder
     * rungs plus their FINAL re-emission (the size rung restarts the term),
     * and [K53-SELRETRY]/[K59-PREMUL]'s own `SDR_MAX` (two) drop-ladder
     * rungs — so a future rung, or a second retry, silently converts "one
     * attempt too few" into a bare `-1` with `err->msg` still cleared from
     * entry: a caller sees failure with no diagnostic at all, which is the
     * one outcome this driver is built never to produce. Name it instead. */
    cause_say(emit_in, PCREC_CAUSE_INTERNAL);
    this_run->end = RUN_BROKEN;
    if (err && err->msg[0] == 0)
        snprintf(err->msg, sizeof err->msg,
                 "internal error: compile attempts exhausted (%d) without a "
                 "result -- the attempt budget is derived from the size-term "
                 "ladder and no longer covers this driver's retries",
                 COMPILE_MAX_ATTEMPTS);
    pcrec_dfa_memo_free(&dmemo);
    return -1;
}

/* The `--tune` positions a compile refused for its BYTES is run at, in order,
 * the one asked for left out. No position's artifact is always the smallest:
 * a cell priced in object bytes can turn round in the source bytes the limits
 * count. So every cell that can turn round takes each of its values at a
 * position of this list, and the two positions not in it are covered cell by
 * cell:
 *   `size`   reads `min-size`'s rows of the class-form tables. It differs in
 *            the premultiplied table, which only adds text, and in the unroll
 *            ladder's bar and threshold: `min-size`'s ladder runs wherever
 *            `size`'s does, and over a limit takes any factor that fits.
 *   `speed`  reads `balanced`'s rows of those tables. It differs in the VM
 *            entry chain's term, whose larger value only adds text.
 * That is an order of artifacts at one rung of the retry ladder: `size` can
 * ship less than `min-size` once a rung drops a prefilter, but then it fits.
 * tests/core/tune_return_check.py holds this against the tables: a cell or a
 * value it does not name is red until this list has been looked at. */
static const int TUNE_RETURN[] = {
    PCREC_TUNE_MIN_SIZE, PCREC_TUNE_BALANCED, PCREC_TUNE_MAX_SPEED
};

/* May a refused compile be run again for its size? Not under
 * `--size-cap=refuse`, which asks for the refusal instead of a slower
 * artifact; not a compound's part, whose refusal is a decline its compound
 * answers. */
static bool further_runs_allowed(const pcrec_options *opt, const PcrecEmitIn *emit_in)
{
    return !pcrec_flags_has(opt->flags, PCREC_SIZE_CAP_REFUSE) &&
           !(emit_in && emit_in->part_role);
}

void pcrec_listing_free(PcrecListing *l)
{
    for (int i = 0; i < PCREC_LISTING_SECTIONS; i++) pcrec_sb_free(&l->sec[i]);
}

/* Hands on what goes with the run's artifact, once: prints what the run has
 * said of it (a part's goes to the enclosing run, which may throw the part
 * away), and appends the listing's rows to `listing` (NULL: nobody wants them,
 * or the compile was refused). */
static void run_deliver(CompileRun *run, const PcrecEmitIn *in, PcrecListing *listing)
{
    if (run->says && in && in->says) says_add(in->says, "%s", run->says);
    else if (run->says) fputs(run->says, stderr);
    free(run->says);
    run->says = NULL;
    for (int i = 0; listing && i < PCREC_LISTING_SECTIONS; i++) {
        /* only a section the hook wrote: a splice of nothing allocates */
        const StrBuf *sec = &run->listing.sec[i];
        if (sec->p || sec->oom) pcrec_sb_splice(&listing->sec[i], sec);
    }
    pcrec_listing_free(&run->listing);
}

/* Compiles a pattern at the caller's `--tune` position and, where that is
 * refused for its emitted bytes, at each position of `TUNE_RETURN` until one fits: a
 * position chooses among artifacts and never decides which patterns compile
 * (docs/spec/tuning.md §5.5). Each run is a whole compile from the caller's own
 * request with only the position replaced, never a rung of the first run's
 * ladder, so no state of an earlier run reaches it, every cell of the dial
 * moves at once, and its artifact is that position's own but for two stamps:
 * `<PREFIX>_TUNE` says the position asked for and `<PREFIX>_ENGINE_SEL` that a
 * size limit forced another artifact. Every other option stays the caller's.
 * If none fits and a row of `fit_rungs[]` waited for that (`row_waits`, K278),
 * the positions are gone through once more, the one asked for first, with
 * `dial_spent` set: the row costs more than a position does, so no position's
 * artifact is given up for it. If none fits then either, the answer is the
 * refusal of the last run at the position asked for (the second round's, where
 * it ran there, else the first run's): it speaks of that position and of what
 * every row could give up. A run that BROKE ends the compile and reports its
 * own failure, since it gave no verdict.
 *
 * Before any of that, A ONE-PASS RUN THAT DID NOT FIT (`run_is_one_pass`) is
 * answered by today's compile, a second whole run with `one_pass_denied`,
 * which stays set for the runs after it. Either the first run ended
 * (`RUN_ONE_PASS_OVER`), or it shipped without its match-here machine and its
 * artifact is HELD: a match-here that was one attempt must not become one
 * that grows with the text, so the held artifact ships only where today's
 * match-here is a search too. What a run says of its artifact and the rows a
 * listing hook wrote of it are held with it. Where today's compile is refused
 * the refusal stands. A compound's part is not held, its run ends; nor is an
 * artifact beside the VM's program listing (`ir_out`), which a held one, a DFA,
 * never has. */
static int compile_fitted(const char *pattern, const pcrec_options *opt,
                          pcrec_output *out, pcrec_error *err, char **ir_out,
                          const RxtDefs *defs, PcrecComposeFn compose,
                          PcrecFactsHook facts_hook, PcrecListing *facts_out,
                          const PcrecEmitIn *emit_in, int *describe_ncap)
{
    CompileRun run = { .end = RUN_REFUSED,
                       .one_pass_denied = emit_in && emit_in->one_pass_denied,
                       .may_hold = out && !ir_out && !(emit_in && emit_in->part_role),
                       .listing = { .ud = facts_out ? facts_out->ud : NULL } };
    int rc = compile_driver(pattern, opt, out, err, ir_out, defs, compose,
                            facts_hook, emit_in, describe_ncap, &run);
    const bool holds = rc == 0 && run.lost_match_here;
    if (holds || (rc != 0 && run.end == RUN_ONE_PASS_OVER)) {
        /* what a run says, and its listing, stay with its artifact */
        pcrec_output held = { 0 };
        char *held_says = run.says;
        PcrecListing held_listing = run.listing;
        run.says = NULL;
        run.listing = (PcrecListing){ .ud = held_listing.ud };
        if (holds) held = *out;
        run.notes_said = run.one_pass_denied = true;
        run.after_one_pass = true;
        rc = compile_driver(pattern, opt, out, err, ir_out, defs, compose,
                            facts_hook, emit_in, describe_ncap, &run);
        if (holds) {
            const bool ships = rc == 0 && run.match_here_searches;
            one_pass_say(emit_in, "held", ships ? "ships" : "dropped");
            pcrec_output_free(ships ? out : &held);
            if (ships) {
                char *dropped = run.says;
                PcrecListing dropped_listing = run.listing;
                *out = held;
                run.says = held_says;
                held_says = dropped;
                run.listing = held_listing;
                held_listing = dropped_listing;
            }
        }
        free(held_says);
        pcrec_listing_free(&held_listing);
    }
    pcrec_options other;
    pcrec_default_options(&other);
    if (opt) other = *opt;
    /* only a refusal for bytes is one another position can answer */
    bool dial = run.end == RUN_OVER_BYTES;
    if (rc == 0 || !(dial || run.row_waits) || !further_runs_allowed(&other, emit_in)) {
        run_deliver(&run, emit_in, rc == 0 ? facts_out : NULL);
        return rc;
    }

    pcrec_error first;
    if (err) first = *err;
    run.asked = other.tune;
    run.notes_said = true;
    /* twice over the position asked for (`at` 0) and the list; the first run
     * was the first of them */
    const size_t round = 1 + sizeof TUNE_RETURN / sizeof TUNE_RETURN[0];
    for (size_t i = 1; i < 2 * round && rc != 0 && run.end != RUN_BROKEN; i++) {
        const size_t at = i % round;
        run.dial_spent = i >= round;
        if (run.dial_spent && !run.row_waits) break;
        if (at && (!dial || TUNE_RETURN[at - 1] == run.asked)) continue;
        other.tune = at ? TUNE_RETURN[at - 1] : run.asked;
        run.tune_returned = at != 0;
        rc = compile_driver(pattern, &other, out, err, ir_out, defs, compose,
                            facts_hook, emit_in, describe_ncap, &run);
        if (!at) {
            dial = run.end == RUN_OVER_BYTES;
            if (rc != 0 && err && run.end != RUN_BROKEN) first = *err;
        }
    }
    run_deliver(&run, emit_in, rc == 0 ? facts_out : NULL);
    if (rc == 0 && run.tune_returned)
        fprintf(stderr,
                "pcrec: note: the artifact is over a size limit at --tune=%s; "
                "built at --tune=%s instead, which fits.\n",
                pcrec_tune_token(run.asked), pcrec_tune_token(other.tune));
    else if (rc != 0 && err && run.end != RUN_BROKEN)
        *err = first;
    return rc;
}

/* The public one-shot compile entry: forwards to compile_fitted with no IR
 * capture, no RxtDefs and no composer -- the plain single-pattern path every
 * other entry point in this file builds on. */
int pcrec_compile(const char *pattern, const pcrec_options *opt,
                  pcrec_output *out, pcrec_error *err)
{
    return compile_fitted(pattern, opt, out, err, NULL, NULL, NULL, NULL, NULL,
                          NULL, NULL);
}

/* [COMPOUND] THE HARNESS LEVER's ENTRY (compound.md §A.11, D163 add. 2 item
 * 2): `pcrec_compile` with the harness-only options, reached by
 * `build/pcrec-harness --harness=no-compound` and by nothing a caller
 * includes. Its name carries the reserved prefix the lever fence
 * (`tests/compound/run_lever_fence.sh`) holds to exactly one global; hidden
 * visibility is hygiene for a shared build, not the fence. */
__attribute__((visibility("hidden")))
int pcrec_harness_compile(const char *pattern, const pcrec_options *opt,
                          const PcrecHarnessOptions *hopt, pcrec_output *out,
                          pcrec_error *err)
{
    const PcrecEmitIn in = { .bound = PCREC_PB_UNSTATED, .harness = hopt };
    return compile_fitted(pattern, opt, out, err, NULL, NULL, NULL, NULL, NULL,
                          hopt ? &in : NULL, NULL);
}

/* [INLINE-C] the CLI's compile of a `--pattern` with a driver emission
 * input: 1b's numbered callout declarations (`--callout N:attrs`), and
 * stage 2's code position (`#line`) and `--code-header` lines, plus the
 * harness lever's options when `in->harness` is set. There is no library
 * member for the declarations or the headers in v1 (docs/design/inline_c/
 * inline_c.md §2.2, §3.3; [IFACE-PUSH]). */
int pcrec_compile_in(const char *pattern, const pcrec_options *opt,
                     const PcrecEmitIn *in, pcrec_output *out,
                     pcrec_error *err)
{
    return compile_fitted(pattern, opt, out, err, NULL, NULL, NULL, NULL, NULL,
                          in, NULL);
}

/* [REVW.3] THE DRIVER'S ONE EXPORTED FACE, and the only reason it exists is
 * that `pcrec_compile_defs` now lives in its own translation unit
 * (`src/core/compile_defs.c`) so that THIS file names no `rxt_*` symbol.
 * `compile_driver` itself stays `static` and keeps its name: making it
 * non-`static` would put a bare, unprefixed `compile_driver` in
 * `libpcrec.a`'s symbol table, which is the namespace hazard lens 9's P5
 * is about, and renaming it would stale ~30 comments across the tree that
 * cite the driver by name (four of them `--list-axes` description strings a
 * caller reads). So the export is a `pcrec_`-prefixed face over the static
 * driver rather than the driver itself — an export boundary, not a second
 * pipeline: there is still exactly ONE FAIL `setjmp`, ONE retry ladder and ONE
 * compile, and this function's whole body is the forward. */
int pcrec_compile_driver(const char *pattern, const pcrec_options *opt,
                         pcrec_output *out, pcrec_error *err, char **ir_out,
                         const RxtDefs *defs, PcrecComposeFn compose,
                         PcrecFactsHook facts_hook, PcrecListing *facts_out,
                         const PcrecEmitIn *emit_in)
{
    return compile_fitted(pattern, opt, out, err, ir_out, defs, compose,
                          facts_hook, facts_out, emit_in, NULL);
}

/* DD-8's listing entry. It runs a REAL compile and throws the C away, because
 * the listing describes the program the emitter actually wrote — anything
 * cheaper would be describing a program that was never emitted, which is
 * engine_m4.md S10's constraint one level up from the emitter itself. It is a
 * debug tool; the wasted emission is the price of the guarantee. */
char *pcrec_emit_ir(const char *pattern, const pcrec_options *opt,
                    const PcrecEmitIn *in, pcrec_error *err)
{
    pcrec_options defo;
    pcrec_output out;
    char *text = NULL;

    pcrec_default_options(&defo);
    if (opt) defo = *opt;
    /* A paired header would only put an #include line in output nobody reads. */
    defo.header_name = NULL;
    /* [INLINE-C] stage 2 a DESCRIBE entry (inline_c.md §5.9): the listing
     * parses embedded code (a later group must still be counted) and the C
     * it compiles is thrown away, so it needs no grant from the caller. */
    defo.allow_code = pcrec_code_describe_grant();

    if (compile_fitted(pattern, &defo, &out, err, &text, NULL,
                             NULL, NULL, NULL, in, NULL) != 0) {
        free(text);
        return NULL;
    }
    pcrec_output_free(&out);
    return text;
}

/* The describe entry for the running capture count (MOD-0.1, §18.1): it
 * drives `compile_driver`'s front half in its DESCRIBE STOP ([VLOOKBEHIND]
 * stage 2, vlookbehind.md §6.2.4) — the compile's own passes through
 * `pcrec_postresolve`, nothing emitted — and reports Ctx.ncap. So the refusal
 * behaviour is pcrec_compile's by construction (leftmost refusal, same
 * diagnostics, the deferred lookbehind checks included): a pattern
 * containing a refused construct reports that refusal, not a count, which is
 * §18.1's "constructs pcrec refuses terminate the compile, so their count
 * contribution never matters". Before stage 2 this entry ran the parse alone,
 * so a refusal only postresolve raises (a lookbehind whose width reads a call)
 * printed a count; one driver, one FAIL `setjmp`, closes that hole. With no
 * deferred lookbehind the route stops before the call graph (the driver's
 * header has the proof), so its cost is the parse's, linear.
 *
 * THE GATE IS HANDED OVER, never read from the process global ([REL-1.11]):
 * `features` is the caller's resolved spec (the CLI passes its
 * `opt.features`), NULL the empty mask as for `pcrec_compile`; the code grant
 * is the describe grant (`pcrec_emit_ir`'s), since nothing is compiled.
 * Internal, like the syntax dumps: the CLI's --count-groups and the test
 * suite are the consumers, and tests/spec_mod0/check02 compares the channel
 * against libpcre2's CAPTURECOUNT and err-115 boundary. */
int pcrec_count_groups(const char *pattern, const char *features,
                       pcrec_error *err)
{
    pcrec_options defo;
    pcrec_default_options(&defo);
    defo.features = features;
    defo.allow_code = pcrec_code_describe_grant();
    int n = -1;
    if (compile_fitted(pattern, &defo, NULL, err, NULL, NULL, NULL, NULL,
                       NULL, NULL, &n) != 0)
        return -1;
    return n;
}

/* Frees a pcrec_output's two owned strings (c_src/h_src) and nulls them;
 * tolerates a NULL `out`. */
void pcrec_output_free(pcrec_output *out)
{
    if (!out) return;
    free(out->c_src);
    free(out->h_src);
    out->c_src = out->h_src = NULL;
}
