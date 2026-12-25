/* emit_code.c — [INLINE-C] stage 2: the C text an embedded code segment
 * becomes (docs/design/inline_c/inline_c.md §3; contract docs/spec/match_api.md
 * §11.9 and §11.10).
 *
 * Three pieces, each written by one function here and called by the engine
 * emitter or the driver at the one place the layout puts it:
 *
 *   - the SPAN HELPERS (`rx_span`, `rx_eq` ...), a guarded fixed-literal
 *     block in every callout artifact's caller-facing surface, beside
 *     `RX_PASS`/`RX_FAIL`, so a hand-written binding has them as much as a
 *     segment does (`pcrec_emit_span_helpers`);
 *   - per segment, the generated function's PROTOTYPE and its file-local
 *     binding `static const rx_callout_ref <prefix>__code<seg>_ref`, before
 *     the VM function: the site calls `<binding>.fn(&ctx)`, the ONE call
 *     form (Frank 2026-10-27), and gcc sees the definition, so the call is
 *     direct and inlinable (`pcrec_emit_code_protos`);
 *   - the SEGMENT BLOCK, LAST in the `.c` (§3.1): the `#undef` of every
 *     artifact-internal macro still live, the macro set, the `code-header`
 *     includes, per segment its function (the user's text under `#line`),
 *     then the macro set's `#undef` (`pcrec_emit_code_block`).
 *
 * pcrec never reads the user's text beyond copying it: no parse, no check,
 * no substitution (Q7). The text arrives decoded (`mod_code.c`). */

#include <stdlib.h>
#include <string.h>

#include "core/internal.h"

/* THE SPAN HELPERS, one text. `static inline` in a block guarded by
 * PCREC_RX_SPAN_H, so two callout artifacts in one translation unit define
 * them once and an unused one costs nothing. Every helper reads an UNSET
 * span (len < 0: an unset group) as matching nothing; a SET span may have a
 * NULL `p` with `len` 0 (an empty group on a NULL subject), so `p` decides
 * nothing (review 2026-10-27-r1-ic2 F10). A helper taking a NUL-terminated
 * `z` measures it first (`__builtin_strlen`), so a LITERAL `z` folds to a
 * length compare and fixed-width compares with no loop (manager ruling
 * 2026-10-27, "span-fold"). The contracts are match_api.md §11.10's table,
 * one row per helper. */
static const char span_helpers[] =
    "#ifndef PCREC_RX_SPAN_H\n"
    "#define PCREC_RX_SPAN_H\n"
    "typedef struct rx_span { const unsigned char *p; ptrdiff_t len; } rx_span;\n"
    "static inline int rx_eq(rx_span s, const char *z)\n"
    "{\n"
    "    size_t n = __builtin_strlen(z);\n"
    "    if (s.len < 0 || (size_t)s.len != n) return 0;\n"
    "    return n == 0 || __builtin_memcmp(s.p, z, n) == 0;\n"
    "}\n"
    "static inline int rx_eqi(rx_span s, const char *z)\n"
    "{\n"
    "    size_t n = __builtin_strlen(z);\n"
    "    if (s.len < 0 || (size_t)s.len != n) return 0;\n"
    "    for (size_t i = 0; i < n; i++) {\n"
    "        unsigned a = s.p[i], b = (unsigned char)z[i];\n"
    "        if (a - 'A' < 26u) a += 32;\n"
    "        if (b - 'A' < 26u) b += 32;\n"
    "        if (a != b) return 0;\n"
    "    }\n"
    "    return 1;\n"
    "}\n"
    "static inline int rx_u64(rx_span s, uint64_t *out)\n"
    "{\n"
    "    uint64_t v = 0;\n"
    "    if (s.len <= 0) return 0;\n"
    "    for (ptrdiff_t i = 0; i < s.len; i++) {\n"
    "        unsigned d = (unsigned)s.p[i] - '0';\n"
    "        if (d > 9 || v > (UINT64_MAX - d) / 10) return 0;\n"
    "        v = v * 10 + d;\n"
    "    }\n"
    "    *out = v;\n"
    "    return 1;\n"
    "}\n"
    "static inline int rx_hex(rx_span s, uint64_t *out)\n"
    "{\n"
    "    uint64_t v = 0;\n"
    "    if (s.len <= 0) return 0;\n"
    "    for (ptrdiff_t i = 0; i < s.len; i++) {\n"
    "        unsigned c = s.p[i], d;\n"
    "        if (c - '0' < 10u) d = c - '0';\n"
    "        else if ((c | 32u) - 'a' < 6u) d = (c | 32u) - 'a' + 10;\n"
    "        else return 0;\n"
    "        if (v >> 60) return 0;\n"
    "        v = v << 4 | d;\n"
    "    }\n"
    "    *out = v;\n"
    "    return 1;\n"
    "}\n"
    "static inline int rx_in(rx_span s, uint64_t lo, uint64_t hi)\n"
    "{\n"
    "    uint64_t v;\n"
    "    return rx_u64(s, &v) && v >= lo && v <= hi;\n"
    "}\n"
    "static inline ptrdiff_t rx_find(rx_span s, const char *z)\n"
    "{\n"
    "    ptrdiff_t n = (ptrdiff_t)__builtin_strlen(z);\n"
    "    if (s.len < 0) return -1;\n"
    "    for (ptrdiff_t i = 0; i + n <= s.len; i++) {\n"
    "        ptrdiff_t k = 0;\n"
    "        while (k < n && s.p[i + k] == (unsigned char)z[k]) k++;\n"
    "        if (k == n) return i;\n"
    "    }\n"
    "    return -1;\n"
    "}\n"
    "static inline int rx_u8next(rx_span s, ptrdiff_t *i, uint32_t *cp)\n"
    "{\n"
    "    ptrdiff_t k = *i, n, j;\n"
    "    uint32_t c, min;\n"
    "    if (k < 0 || k >= s.len) return 0;\n"
    "    c = s.p[k];\n"
    "    if (c < 0x80) { *cp = c; *i = k + 1; return 1; }\n"
    "    if (c >= 0xC2 && c <= 0xDF) { n = 2; c &= 0x1F; min = 0x80; }\n"
    "    else if (c >= 0xE0 && c <= 0xEF) { n = 3; c &= 0x0F; min = 0x800; }\n"
    "    else if (c >= 0xF0 && c <= 0xF4) { n = 4; c &= 0x07; min = 0x10000; }\n"
    "    else return -1;\n"
    "    if (s.len - k < n) return -1;\n"
    "    for (j = 1; j < n; j++) {\n"
    "        uint32_t t = s.p[k + j];\n"
    "        if ((t & 0xC0) != 0x80) return -1;\n"
    "        c = c << 6 | (t & 0x3F);\n"
    "    }\n"
    "    if (c < min || c > 0x10FFFF || (c >= 0xD800 && c <= 0xDFFF)) return -1;\n"
    "    *cp = c;\n"
    "    *i = k + n;\n"
    "    return (int)n;\n"
    "}\n"
    "#endif\n";

void pcrec_emit_span_helpers(StrBuf *sb)
{
    pcrec_sb_puts(sb, span_helpers);
}

/* The segment's generated function name, `<prefix>__code<seg>` (§3.1), the
 * binding row's symbol without its `_ref`. */
static const char *code_fn(Ctx *cx, const Ast *a)
{
    return pcrec_sb_fragf(&cx->arena, "%s__code%d", cx->opt->prefix,
                          a->u.callout->seg);
}

void pcrec_emit_code_protos(Ctx *cx, StrBuf *c)
{
    for (int i = 1; i <= cx->ncallouts; i++) {
        const Ast *a = cx->callout_nodes[i];
        if (a->u.callout->bind != CO_CODE) continue;
        const char *fn = code_fn(cx, a);
        const PcrecCalloutBinding b = pcrec_callout_binding(cx, a);
        pcrec_sb_printf(c, "static ptrdiff_t %s(const rx_ctx *ctx);\n"
                           "%sstatic const rx_callout_ref %s = { %s, NULL };\n",
                        fn, pcrec_attr_text(PCREC_ATTR_UNUSED), b.symbol, fn);
    }
}

/* THE PUBLIC CONTRACT AT THE SEGMENT BLOCK (§3.2 "what is live"), first
 * match on a live macro's name: a row that KEEPS it, or the default, which
 * `#undef`s it. Kept: the stamps, exactly the stamp catalogue's contract
 * rows (src/gen/stamp_kinds.c, `pcrec_stamp_is_contract`; never the whole
 * `<PREFIX>_` namespace, which holds the matcher's own helpers: review
 * 2026-10-27-r1-ic2 F3), the shared ABI block's and the feature block's
 * `PCREC_` names, the callout family's return names, the iterator
 * initializer, and the compiler-feature shim. */
typedef enum { KEEP_EXACT, KEEP_PREFIX, KEEP_STAMP } CodeKeepHow;
typedef struct { const char *name; CodeKeepHow how; } CodeKeep;
static const CodeKeep code_keep[] = {
    { "\x01Q_",           KEEP_STAMP  },   /* <PREFIX>_<a catalogued stamp> */
    { "PCREC_",           KEEP_PREFIX },
    { "RX_PASS",          KEEP_EXACT  },
    { "RX_FAIL",          KEEP_EXACT  },
    { "RX_ITER_INIT",     KEEP_EXACT  },
    { "__has_attribute",  KEEP_EXACT  },
};

/* Is the macro `name` (len bytes) part of the public contract? */
static bool code_keep_name(Ctx *cx, const char *name, size_t len)
{
    for (size_t r = 0; r < sizeof code_keep / sizeof code_keep[0]; r++) {
        const size_t kl = strlen(code_keep[r].name);
        const bool pre = len >= kl && !memcmp(name, code_keep[r].name, kl);
        switch (code_keep[r].how) {
        case KEEP_EXACT:  if (pre && len == kl) return true; break;
        case KEEP_PREFIX: if (pre) return true; break;
        case KEEP_STAMP:
            if (pre) return pcrec_stamp_is_contract(cx, name + kl, len - kl);
            break;
        }
    }
    return false;
}

/* Is `c` a byte of a C identifier, with the prefix placeholder's lead? */
static bool code_ident_byte(unsigned char c)
{
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
           (c >= '0' && c <= '9') || c == '_' || c == (unsigned char)PCREC_PREFIX_LEAD;
}

/* Writes `#undef NAME` for every macro `#define`d and not `#undef`ed in
 * `c`'s finished text that the public contract does not keep, in first-
 * definition order. Reads the emitted text, so a macro a later emitter adds
 * is covered with no list to maintain. */
static void code_undef_live(Ctx *cx, StrBuf *c)
{
    typedef struct { const char *p; size_t n; bool live; } Mac;
    Mac *mac = NULL;
    size_t nmac = 0, cap = 0;
    PcrecNames mac_at = { 0 };   /* name -> its index in `mac` (K223) */
    size_t probes = 0;           /* the walk record: its slots looked at */
    const char *s = c->p ? c->p : "";
    const char *end = s + c->len;
    for (const char *l = s; l < end;) {
        const char *nl = memchr(l, '\n', (size_t)(end - l));
        const char *le = nl ? nl : end;
        const char *q = l;
        while (q < le && (*q == ' ' || *q == '\t')) q++;
        if (q < le && *q == '#') {
            q++;
            while (q < le && (*q == ' ' || *q == '\t')) q++;
            int def = (le - q > 6 && !memcmp(q, "define", 6)) ? 6 :
                      (le - q > 5 && !memcmp(q, "undef", 5)) ? 5 : 0;
            if (def) {
                q += def;
                while (q < le && (*q == ' ' || *q == '\t')) q++;
                const char *nm = q;
                while (q < le && code_ident_byte((unsigned char)*q)) q++;
                const size_t n = (size_t)(q - nm);
                size_t k = n ? pcrec_names_get(&mac_at, nm, n, &probes) : SIZE_MAX;
                if (k == SIZE_MAX && n) {
                    k = nmac;
                    if (nmac == cap) {
                        size_t nc = cap ? cap * 2 : 64;
                        Mac *m = pcrec_arena_alloc(&cx->arena, nc * sizeof *m);
                        if (nmac) memcpy(m, mac, nmac * sizeof *m);
                        mac = m;
                        cap = nc;
                    }
                    /* a copy: the appends below may move `c`'s text */
                    mac[nmac++] = (Mac){
                        pcrec_sb_fragf(&cx->arena, "%.*s", (int)n, nm), n, false };
                    pcrec_names_add(&cx->arena, &mac_at, mac[k].p, n, k);
                }
                if (n) mac[k].live = def == 6;
            }
        }
        l = nl ? nl + 1 : end;
    }
    if (nmac) pcrec_walk_trace("macros", (int)nmac, (long long)probes);
    for (size_t k = 0; k < nmac; k++)
        if (mac[k].live && !code_keep_name(cx, mac[k].p, mac[k].n))
            pcrec_sb_printf(c, "#undef %.*s\n", (int)mac[k].n, mac[k].p);
}

/* Is a named group's NAME one the macro set spells as `RX_G_<name>`: ASCII
 * identifier bytes only (§3.2: no macro for a non-ASCII name or a name
 * containing `.`)? */
static bool code_gname_ok(const char *n)
{
    for (; *n; n++)
        if (!(((unsigned char)*n < 0x80) && code_ident_byte((unsigned char)*n)))
            return false;
    return true;
}

static int code_ng_cmp(const void *x, const void *y)
{
    const NamedGroup *a = *(const NamedGroup *const *)x;
    const NamedGroup *b = *(const NamedGroup *const *)y;
    int r = strcmp(a->name, b->name);
    return r ? r : (a->number > b->number) - (a->number < b->number);
}

/* THE MACRO SET (§3.2), one row per macro: its name, its parameter list
 * ("" for an object-like macro) and its body. The one table both the
 * `#define`s and the `#undef`s are written from (review 2026-10-27-r1-ic2
 * F31). Every accessor taking `n` evaluates it once (a statement
 * expression) and is guarded: an unset or out-of-range group reads -1 /
 * NULL. */
#define CAP_GUARD "size_t rx__n = (size_t)(n); " \
                  "rx__n >= 1 && rx__n < ctx->ncap && ctx->caps[rx__n][1] >= 0"
static const struct { const char *name, *params, *body; } code_macro_rows[] = {
    { "RX_SUBJ",    "",    "(ctx->subject)" },
    { "RX_LEN",     "",    "(ctx->len)" },
    { "RX_POS",     "",    "(ctx->pos)" },
    { "RX_START",   "",    "(ctx->caps[0][0])" },
    { "RX_CAP_SET", "(n)", "__extension__ ({ " CAP_GUARD "; })" },
    { "RX_CAP_S",   "(n)", "__extension__ ({ " CAP_GUARD " "
                           "? ctx->caps[rx__n][0] : (ptrdiff_t)-1; })" },
    { "RX_CAP_E",   "(n)", "__extension__ ({ " CAP_GUARD " "
                           "? ctx->caps[rx__n][1] : (ptrdiff_t)-1; })" },
    { "RX_CAP_LEN", "(n)", "__extension__ ({ " CAP_GUARD " "
                           "? ctx->caps[rx__n][1] - ctx->caps[rx__n][0] : (ptrdiff_t)-1; })" },
    { "RX_CAP_P",   "(n)", "__extension__ ({ " CAP_GUARD " "
                           "? ctx->subject + ctx->caps[rx__n][0] : (const unsigned char *)0; })" },
    { "RX_CAP",     "(n)", "__extension__ ({ " CAP_GUARD " "
                           "? (rx_span){ ctx->subject + ctx->caps[rx__n][0], "
                           "ctx->caps[rx__n][1] - ctx->caps[rx__n][0] } "
                           ": (rx_span){ (const unsigned char *)0, -1 }; })" },
    { "RX_USER",    "",    "(ctx->user)" },
};
#undef CAP_GUARD

/* Writes the macro set's `#define`s (`set` true) or its `#undef`s: the rows
 * above, then `RX_G_<name>` for every caller-scope ASCII group name. A name
 * one group has is its number; a name several groups share is the first
 * member, in number order, that is set at this fire, else the first
 * (match_api.md §5.4¶6's walk). */
static void code_gnames(Ctx *cx, StrBuf *c, const NamedGroup *list,
                        bool set);

static void code_macros(Ctx *cx, StrBuf *c, bool set)
{
    for (size_t i = 0; i < sizeof code_macro_rows / sizeof code_macro_rows[0]; i++)
        if (set)
            pcrec_sb_printf(c, "#define %s%s %s\n", code_macro_rows[i].name,
                            code_macro_rows[i].params, code_macro_rows[i].body);
        else
            pcrec_sb_printf(c, "#undef %s\n", code_macro_rows[i].name);
    code_gnames(cx, c, cx->named_groups, set);
}

/* The `RX_G_<name>` half of the macro set over `list`: its caller-scope
 * ASCII names (a definition's view list holds only its own, all of which
 * are caller-scope in that view), sorted (name, number), a run per name. */
static void code_gnames(Ctx *cx, StrBuf *c, const NamedGroup *list, bool set)
{
    unsigned n = 0;
    for (const NamedGroup *g = list; g; g = g->next)
        if (!g->site_scoped && !g->scope && code_gname_ok(g->name)) n++;
    if (!n) return;
    const NamedGroup **v = pcrec_arena_alloc(&cx->arena, n * sizeof *v);
    n = 0;
    for (const NamedGroup *g = list; g; g = g->next)
        if (!g->site_scoped && !g->scope && code_gname_ok(g->name)) v[n++] = g;
    qsort(v, n, sizeof *v, code_ng_cmp);
    for (unsigned i = 0; i < n;) {
        unsigned j = i + 1;
        while (j < n && !strcmp(v[j]->name, v[i]->name)) j++;
        if (!set)
            pcrec_sb_printf(c, "#undef RX_G_%s\n", v[i]->name);
        else if (j - i == 1)
            pcrec_sb_printf(c, "#define RX_G_%s %d\n", v[i]->name, v[i]->number);
        else {
            pcrec_sb_printf(c, "#define RX_G_%s __extension__ ({ int rx__g = %d; ",
                            v[i]->name, v[i]->number);
            for (unsigned k = j; k-- > i;)
                pcrec_sb_printf(c, "if ((size_t)%d < ctx->ncap && "
                                   "ctx->caps[%d][1] >= 0) rx__g = %d; ",
                                v[k]->number, v[k]->number, v[k]->number);
            pcrec_sb_puts(c, "rx__g; })\n");
        }
        i = j;
    }
}

/* One segment's `#line` (§3.1, §3.4): the source as written, through the
 * C-text escaper. */
static void code_line_dir(StrBuf *c, size_t line, const char *file)
{
    pcrec_sb_printf(c, "#line %zu \"", line);
    pcrec_sb_ctext(c, (const unsigned char *)file, strlen(file),
                   PCREC_CTEXT_STRING);
    pcrec_sb_puts(c, "\"\n");
}

/* The position of `a`'s first byte: the source file, its line and, when the
 * bytes map one to one onto the line, its column (0 otherwise). */
static PcrecCodeAt code_source_pos(PcrecCodePos *at, const Ast *a)
{
    /* F38: the source is the NODE's (a definition's own text and file
     * inside a definition), never the target's. */
    const bool esc = a->u.callout->esc;
    const char *src = a->u.callout->src;
    const size_t to = a->u.callout->code_at;

    /* The segment's first byte, as a source position: the pattern's own
     * lines below its first (a `pattern-esc` value is ONE source line). */
    PcrecCodeAt r = { a, a->u.callout->file ? a->u.callout->file : "<pattern>",
                      a->u.callout->line ? a->u.callout->line : 1, 0 };
    if (!esc) {
        if (at->src != src || to < at->at)
            *at = (PcrecCodePos){ .src = src, .read = at->read };
        at->read += (long long)(to - at->at);
        for (; at->at < to; at->at++) {
            const unsigned char b = (unsigned char)src[at->at];
            if (b == '\n') { at->newlines++; at->bol = at->at + 1; at->uneven = false; }
            else if (b == '\t' || b >= 0x80) at->uneven = true;
        }
        r.line += at->newlines;
        const size_t c = at->bol > 0 || !a->u.callout->file ? 1 : a->u.callout->col;
        if (a->u.callout->code_exact && c > 0 && !at->uneven)
            r.col = c + (to - at->bol);
    }
    return r;
}

const PcrecCodeAt *pcrec_code_segments(Ctx *cx)
{
    PcrecCodeAt *segs = pcrec_arena_alloc(&cx->arena, (size_t)(cx->ncodesegs + 1) * sizeof *segs);
    memset(segs, 0, (size_t)(cx->ncodesegs + 1) * sizeof *segs);
    for (int i = 1; i <= cx->ncallouts; i++)
        if (cx->callout_nodes[i]->u.callout->bind == CO_CODE)
            segs[cx->callout_nodes[i]->u.callout->seg].node = cx->callout_nodes[i];
    PcrecCodePos at = { 0 };
    for (int s = 1; s <= cx->ncodesegs; s++)
        if (segs[s].node) segs[s] = code_source_pos(&at, segs[s].node);
    if (cx->ncodesegs) pcrec_walk_trace("codepos", cx->ncodesegs, at.read);
    return segs;
}

/* One segment: its comment and its function, the user's text under its
 * `#line`. Returns the spaces written before it. */
static long long code_segment(Ctx *cx, StrBuf *c, const PcrecCodeAt *seg)
{
    const Ast *a = seg->node;
    const bool esc = a->u.callout->esc;
    const size_t line = seg->line, col = seg->col;
    const char *file = seg->file;
    const size_t pad = col > 0 && col <= PCREC_MAX_CODE_PAD_COLUMN ? col - 1 : 0;

    pcrec_sb_putc(c, '\n');
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_printf(c, "/* code segment %d (%s): ", a->u.callout->seg,
                    a->u.callout->lang);
    pcrec_sb_ctext(c, (const unsigned char *)file, strlen(file),
                   PCREC_CTEXT_COMMENT);
    if (col) pcrec_sb_printf(c, " line %zu, column %zu */\n", line, col);
    else     pcrec_sb_printf(c, " line %zu */\n", line);
    pcrec_sb_cmt_close(c);
    /* [INLINE-C] stage 3 a site inside a definition names the
     * DEFINITION's groups (§1.9): its `RX_G_` set replaces the caller's
     * around its function. */
    const bool view = a->u.callout->view_n > 0;
    if (view) {
        code_gnames(cx, c, cx->named_groups, false);
        code_gnames(cx, c, a->u.callout->view_names, true);
    }
    pcrec_sb_printf(c, "static ptrdiff_t %s(const rx_ctx *ctx)\n{\n(void)ctx;\n",
                    code_fn(cx, a));

    const char *t = a->u.callout->text;
    const size_t tn = a->u.callout->textlen;
    if (!esc) {
        code_line_dir(c, line, file);
        for (size_t i = 0; i < pad; i++) pcrec_sb_putc(c, ' ');
        pcrec_sb_printf(c, "%.*s", (int)tn, t);
    } else {
        /* Every decoded line maps to the opener's line; no column. */
        for (size_t i = 0; i < tn;) {
            const char *nl = memchr(t + i, '\n', tn - i);
            const size_t e = nl ? (size_t)(nl - t) : tn;
            code_line_dir(c, line, file);
            pcrec_sb_printf(c, "%.*s", (int)(e - i), t + i);
            if (nl) pcrec_sb_putc(c, '\n');
            i = e + (nl ? 1 : 0);
        }
    }
    pcrec_sb_puts(c, "\n__builtin_trap(); }\n");
    if (view) {
        code_gnames(cx, c, a->u.callout->view_names, false);
        code_gnames(cx, c, cx->named_groups, true);
    }
    return esc ? 0 : (long long)pad;
}

/* One `code-header` line, unless an earlier one (its text in `seen`)
 * included the same header: its `#line` (the file whose head wrote it) and its
 * `#include`. */
static void code_header(Ctx *cx, StrBuf *c, const PcrecCodeHeader *h,
                        const char *file, PcrecNames *seen)
{
    const size_t had = seen->n;
    pcrec_names_add(&cx->arena, seen, h->header, strlen(h->header), 0);
    if (seen->n == had) return;
    const char *f = h->file ? h->file : file;
    if (h->line && f) code_line_dir(c, h->line, f);
    pcrec_sb_printf(c, "#include %s\n", h->header);
}

void pcrec_emit_code_block(Ctx *cx, StrBuf *c)
{
    const PcrecEmitIn *in = cx->emit_in;
    const int nh = in ? in->ncode_headers : 0;
    if (cx->ncodesegs == 0 && nh == 0) return;

    const size_t from = c->len;
    pcrec_sb_putc(c, '\n');
    pcrec_sb_cmt_open(c, PCREC_CMT_NONESSENTIAL);
    pcrec_sb_puts(c,
        "/* [INLINE-C] the pattern's embedded code (match_api.md section 11.9):\n"
        " * the matcher's own macros end here, then the code's macro set, the\n"
        " * code-header lines, and one function per code segment, its text as\n"
        " * written. */\n");
    pcrec_sb_cmt_close(c);
    code_undef_live(cx, c);
    /* The macro set once, BEFORE the first `#line`: its lines are the `.c`'s
     * own, so a diagnostic inside a macro's expansion names the `.c`, never a
     * line a `code-header` or segment `#line` left in force (review
     * 2026-10-27-r1-ic2 F12). */
    if (cx->ncodesegs) code_macros(cx, c, true);
    /* The target's own lines, then (stage 3, §3.3) those of each REACHED
     * file that contributes a segment, in segment order: a file that
     * contributes code contributes its headers, under the same trust rule
     * as its code (the segment that brings them in passed it). */
    PcrecNames seen = { 0 };
    for (int i = 0; i < nh; i++)
        code_header(cx, c, &in->code_headers[i], in->code_file, &seen);
    /* The segments by number; one the tree no longer holds has no node. */
    const PcrecCodeAt *segs = pcrec_code_segments(cx);
    for (int s = 1; s <= cx->ncodesegs; s++)
        for (int h = 0; segs[s].node && h < segs[s].node->u.callout->nheaders; h++)
            code_header(cx, c, &segs[s].node->u.callout->headers[h],
                        segs[s].node->u.callout->file, &seen);
    long long pads = 0;
    for (int s = 1; s <= cx->ncodesegs; s++)
        if (segs[s].node) pads += code_segment(cx, c, &segs[s]);
    pcrec_walk_trace("codepad", cx->ncodesegs, pads);
    if (cx->ncodesegs) code_macros(cx, c, false);
    size_t lines = 0;
    for (size_t i = from; i < c->len; i++) lines += c->p[i] == '\n';
    cx->job->code_block_lines = lines;
}
