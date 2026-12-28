/* Base-tier PCRE parser: literals, '.', [...] classes, '|', * + ? {m,n}
 * (greedy/lazy), ^ $, (...) and (?:...) groups, metachar/control escapes.
 *
 * AND NOTHING ELSE (D24, step SR-2). Every construct outside the base tier
 * leaves this file through one of four calls into src/parse/ext.c — after `\`,
 * after `(?`, after `(*`, after `[` inside a class — and the registry answers
 * for it. The base switch runs FIRST and returns in every one of those places,
 * this file is meant to stop growing, and a new construct should need no edit
 * here.
 *
 * NOT "a base-tier pattern performs no lookup at all" — that claim stood here
 * and in five other places until it was MEASURED on 2026-08-10 (R6). `[abc]`
 * performs one registry lookup and `[a-z]+@[a-z]+\.[a-z]{2,4}` performs three,
 * because the class-bracket doorway is reached from ordinary class parsing.
 * `(?:` performs ZERO, not one, because the line below answers it first. See
 * D24's R6 correction.
 *
 * One "requires module" diagnostic stays, deliberately: the possessive `+`
 * suffix is a sub-case of a BASE construct (the quantifier suffix), not a
 * doorway, and giving it one would cost the base tier a lookup for nothing.
 * `\x{...}` used to be this list's other member; at [M5.0] stage 2 it became
 * what 10.46 says it is — BASE GRAMMAR, range-checked against the encoding's
 * own universe in the `\x` decoder (utf8_design.md §2.7.3) — still with no
 * doorway and no registry lookup. */

#include <stdio.h>
#include <string.h>

#include "core/internal.h"
#include "parse/parse_mods.h"
/* [M5.0 stage 1] the ENCODING REGISTRY, for `PcrecEnc.max_cp` alone — the
 * complement universe `[^...]` and `.` are defined over (§2.7.1). This is the
 * one place an encoding fact reaches the parser, and `[DD-12] (1)` still
 * holds: it is a RANGE CHECK on a value, not a conditional on behaviour, and
 * there is no encoding parameter anywhere in the grammar. */
#include "enc/enc.h"

/* ---- cursor helpers ---- */

/* True at end of pattern. */
static bool at_end(Ctx *cx)      { return cx->pos >= cx->patlen; }
/* The byte at the cursor, or -1 at end. */
static int  peekc(Ctx *cx)       { return at_end(cx) ? -1 : (unsigned char)cx->pat[cx->pos]; }
/* The byte one past the cursor, or -1 at/past end. */
static int  peekc2(Ctx *cx)      { return cx->pos + 1 >= cx->patlen ? -1 : (unsigned char)cx->pat[cx->pos + 1]; }
/* The byte at the cursor, advancing past it (or -1 at end, unadvanced). */
static int  nextc(Ctx *cx)       { return at_end(cx) ? -1 : (unsigned char)cx->pat[cx->pos++]; }

/* Arena-allocates a bare Ast node of kind `k` with no fields set beyond `.k`,
 * and an A_CALLOUT's out-of-line payload with it. */
static Ast *node(Ctx *cx, AKind k)
{
    Ast *a = pcrec_arena_alloc(&cx->arena, sizeof(Ast));
    a->k = k;
    if (k == A_CALLOUT)
        a->u.callout = pcrec_arena_alloc(&cx->arena, sizeof(AstCallout));
    if (k == A_BOOL)
        a->u.span = pcrec_arena_alloc(&cx->arena, sizeof(AstSpan));
    return a;
}

/* The bare constructor, exposed for module TUs (MOD-0.5c: the option-run
 * port builds A_EMPTY for a bare run and the S-M1 anchor wrap for a `:`
 * body). Kind only — payload fields are the caller's. */
Ast *pcrec_ast_node(Ctx *cx, AKind k) { return node(cx, k); }

/* Stores the elements of `root`'s left-nested `kind` spine into an arena
 * array, left to right, and returns their count. Iterative: a spine is as
 * long as the pattern ([DD-10]). */
int pcrec_spine_flatten(Ctx *cx, const Ast *root, AKind kind, Ast ***out)
{
    int n = 0;
    PCREC_SPINE_EACH(e, root, kind) { (void)e; n++; }
    Ast **arr = pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof *arr);
    int i = n;
    PCREC_SPINE_EACH(e, root, kind) arr[--i] = (Ast *)e;
    *out = arr;
    return n;
}

/* Builds the left-nested `kind` spine of `arr[0..n)`, the shape p_cat and
 * p_alt build; an empty `A_CAT` list is `A_EMPTY`. */
Ast *pcrec_spine_build(Ctx *cx, AKind kind, Ast *const *arr, int n)
{
    if (n == 0) {
        if (kind != A_CAT)
            pcrec_ctx_fail(cx, 0, "internal error: pcrec_spine_build asked for "
                           "an empty spine of kind %d", (int)kind);
        return node(cx, A_EMPTY);
    }
    Ast *res = arr[0];
    for (int i = 1; i < n; i++) {
        Ast *t = node(cx, kind);
        t->l = res;
        t->r = arr[i];
        res = t;
    }
    return res;
}

/* [UCP] U2 A new A_CTX node over the published code-point set `iv[0..n)`
 * with truth function `fn` (CTXFN_*). The set is shared, never copied: a
 * published payload is read-only (cpset.c's rule). */
Ast *pcrec_ast_ctx(Ctx *cx, const PcrecCpRange *iv, int n, uint16_t fn)
{
    Ast *a = node(cx, A_CTX);
    a->u.ctx.iv = iv;
    a->u.ctx.n  = n;
    a->u.ctx.fn = fn;
    return a;
}

/* [DD-11.5] P2e A subject PIN as the context node: `^`/`\A` (fn
 * CTXFN_SUBJECT_START) or `\z` (CTXFN_SUBJECT_END), over no set, since
 * neither row reads membership. Spelled as an anchor, so `\A*` keeps the
 * escape grammar's error 109 (`pcrec_is_bare_anchor`). */
Ast *pcrec_ast_pin(Ctx *cx, uint16_t fn)
{
    Ast *a = pcrec_ast_ctx(cx, NULL, 0, fn);
    a->u.ctx.anchor = true;
    return a;
}

/* [DD-11.5] THE NEWLINE CONVENTIONS a `(?m)` anchor can be built under, as
 * a first-match table (ctx_span.md §3.3 [r4rc R3]). A `(?m)` anchor is the
 * context node only where the convention's newline is ONE byte: CRLF is a
 * two-offset fact and ANY/ANYCRLF cross sets, which is [ENG-LOOK]'s
 * multi-offset object (UL-e). Since the multiline NFA kinds are gone there is
 * no fallback kind, so a multi-byte convention REFUSES BY NAME here until UL-e.
 * pcrec has one convention today (NEWLINE_LF, DD-11), so the refusal has no
 * population; a convention row added to pcrec's options is read here. */
typedef struct {
    const char          *name;      /* PCRE2_NEWLINE_* spelling, without the prefix */
    unsigned             nl_bytes;  /* the newline's length in bytes */
    const unsigned char *set;       /* the one-byte newline set, when nl_bytes == 1 */
} NlConv;
static const NlConv nl_convs[] = {
    { "LF", 1, pcrec_cls_newline },
};

/* The convention in force for this compile: `LF`, the only one pcrec has. */
static const NlConv *nl_conv_active(const Ctx *cx)
{
    (void)cx;
    return &nl_convs[0];
}

const unsigned char *pcrec_newline_set(const Ctx *cx) { return nl_conv_active(cx)->set; }

/* A `(?m)^`/`(?m)$` anchor as the context node (`fn` is `CTXFN_MLINE_BOL`
 * or `_EOL`) over the active convention's newline. Spelled as an anchor
 * (`(?m)^*` keeps `^*`'s grammar). It raises NO lookbehind length: libpcre2
 * reports 0 for `(?m)^a` ([r4 A8]), unlike `\b`'s 1. */
static Ast *mline_ctx(Ctx *cx, uint16_t fn, size_t at)
{
    const NlConv *nc = nl_conv_active(cx);
    if (nc->nl_bytes != 1)
        pcrec_ctx_fail(cx, at, "(?m)%c under newline convention %s is not built "
                       "yet: its newline is %u bytes, which needs a multi-offset "
                       "context (docs/design/kit_notes/ctx_span.md UL-e)",
                       fn == CTXFN_MLINE_BOL ? '^' : '$', nc->name, nc->nl_bytes);
    PcrecCpSet s;
    pcrec_cpset_init(&s, &cx->arena);
    pcrec_cpset_add_bits(&s, nc->set);
    Ast *a = pcrec_ast_ctx(cx, s.iv, s.n, fn);
    a->u.ctx.anchor = true;
    return a;
}

/* [M6.4.2 / SR-8, D67] THE STAMP — see its declaration in core/internal.h for
 * the contract. It lives here rather than in a module TU because every module
 * calls it and none of them owns it. */
void pcrec_ast_stamp(Ast *a, const RegRow *rw, size_t at)
{
    a->reg = rw;
    /* [K110] The offset rides the node, beside the row it belongs to, so a
     * rewrite that deletes the node takes the offset with it and `engine_why`
     * names the offset of the DFA-excluding node that SURVIVED. */
    a->reg_at = at;
}

/* ---- the BARE ANCHOR rule, in ONE place ([M6.2] wave D) ------------------
 *
 * PCRE2 refuses a quantified bare zero-width assertion (`\b*` is error 109)
 * and accepts a quantified GROUP around one (`(\b)*` compiles to (0,0)) —
 * R1 review S-M1 for `^`/`$`, re-measured against libpcre2 10.46 for `\z`
 * (wave A), `\b`/`\B` (wave B) and `\G` (wave D). So the same set of node
 * kinds drives two rules: `try_quant` REFUSES on it, and every group form
 * WRAPS it so the quantifier lands on an `A_CAT` instead.
 *
 * IT USED TO BE FOUR HAND COPIES OF THAT SET and they had already drifted.
 * `try_quant`, `p_group_body`, `mod_modifiers.c`'s `(?i:...)` port and
 * `mod_named_groups.c`'s declaring port each carried their own `body->k ==`
 * chain, and wave B added `\b`/`\B` to only two of them. A tier-2
 * over-rejection rather than a miscompile — invisible to a corpus of ACCEPTED
 * patterns — and exactly the shape D24's registry exists to prevent one level
 * up: a rule with several homes drifts.
 *
 * THE TWO STALE COPIES WERE NOT EQUALLY REACHABLE, and the difference was
 * MEASURED on a pre-fix build rather than assumed:
 *
 *   - `mod_modifiers.c`'s copy is LIVE ON THE DEFAULT PATH. `(?i:\b)*`,
 *     `(?i:\B)*` and `(?i:\G)*` were all REFUSED where libpcre2 gives (0,0).
 *   - `mod_named_groups.c`'s is reachable ONLY under `--no-captures`, because
 *     a named group wraps its body in `A_CAP` and an `A_CAP` is not a bare
 *     anchor — so at default captures the quantifier lands on the wrapper and
 *     that copy never decides anything. `(?<n>\b)*` COMPILED at default
 *     captures and REFUSED under `--no-captures`.
 *
 * One predicate, four readers, so a wave that adds a kind cannot add it to
 * some of them. The two halves are pinned in different places for the reason
 * above: tests/assertions/gpos.rxt section 8 for the `(?i:...)` spellings,
 * and run_assertions_tests.sh §2b for the `--no-captures` ones, which no
 * `.rxt` block can express.
 *
 * `not_repeatable` is deliberately NOT part of this predicate: it is a
 * per-NODE flag a bare option run sets (R20/SPEC-1) rather than a property of
 * a KIND. `a(?i)*` is error 109 where `(^)*` is not, so `try_quant` tests the
 * two separately; a group closes over either (K124, `pcrec_wrap_bare_anchor`). */
/* Exhaustive no-default switch (mrl.c's rule) over whether AST kind `a->k` is
 * a BARE zero-width anchor standing alone as a group's whole body: true for
 * A_EOL/A_GSTART/A_KRESET and an anchor-spelled A_CTX (`\b`/`\B`, `^`/`\A`/
 * `\z`, a `(?m)` anchor), false for every kind
 * that consumes text (A_BREF, A_CALL) or is a bracketing construct with its
 * own body (A_ATOMIC, A_LOOK, A_CAP) -- each `false` case's comment carries
 * the measured PCRE2 cells that make it the answer rather than the reflex.
 * Deliberately excludes `not_repeatable` (a per-node flag, not a kind property
 * -- see the comment above). */
bool pcrec_is_bare_anchor(const Ast *a)
{
    switch (a->k) {
    /* [UCP] U2 the context node is a bare anchor exactly when it was SPELLED
     * as one: `\b`/`\B` (error 109 on `\b*`, measured by wave B) and not a
     * lookaround T3 recognized, which PCRE2 quantifies (`(?=a)*` compiles).
     * The grammar is about the spelling, so the field carries it. */
    case A_CTX:
        return a->u.ctx.anchor;
    case A_EOL:
    case A_GSTART:
    /* [M6.2 wave E] `\K` joins them, and it is the one member of this list
     * that is not an assertion — which changes nothing here, because the rule
     * this predicate encodes is PCRE2's GRAMMAR, not a semantic property.
     * Measured against libpcre2 10.46: `\K*` `\K+` `\K?` `\K{2}` `a\K*` are
     * all error 109 and `(\K)*` compiles, which is `\A`/`\z`/`\b`/`\G`'s
     * table cell for cell. */
    case A_KRESET:
        return true;
    /* No `default:` — mrl.c:18-24's rule. A node kind added after this file
     * is written must be a COMPILE ERROR here rather than silently inheriting
     * "not an anchor", because the failure is a silent over- or
     * under-rejection at a construct's very first cell. */
    /* [CLS-TREE] S3: a class, never an anchor (and never at parse time). */
    case A_WCLASS:
        return false;
    case A_CLASS: case A_CAT: case A_ALT: case A_REP: case A_EMPTY:
    case A_CAP:
    /* [M6.5.2] NOT a bare anchor, and MEASURED rather than assumed: `\1*`,
     * `(\w)\1+` and `^(a?)\1{3}$` all compile in libpcre2 10.46 and are
     * corpus cells, so a backreference is an ORDINARY REPEATABLE ATOM. It
     * consumes text, which is the property this list's members all lack. */
    case A_BREF:
    /* [VAR] NOT a bare anchor: a variable CONSUMES text, which is the
     * property every member of the list above lacks. `${v}*` is an ordinary
     * quantified atom. */
    case A_VAR:
    case A_CALLOUT:
    /* [M6.4.2] NOT a bare anchor, and it is `A_CAP`'s answer for `A_CAP`'s
     * reason: this predicate is about a BARE assertion standing alone as a
     * group's whole body, and an atomic group is a BRACKETING construct with a
     * body of its own. `(?>^)` already had its body wrapped by the port, so
     * what reaches a quantifier is an A_CAT and the base grammar's own rule
     * applies unchanged; `(?>a)*` is an ordinary quantified group. Measured
     * against libpcre2 10.46: `(?>^)*` and `(?>a)*` both compile, matching the
     * `(^)*` / `(a)*` cells this predicate exists to reproduce. */
    case A_BOOL: case A_ATOMIC:
    /* [M6.6.2] NOT a bare anchor, and it is `A_ATOMIC`'s answer for
     * `A_ATOMIC`'s reason with a measurement of its own behind it.
     *
     * This predicate is about a BARE zero-width construct standing alone as a
     * group's whole body; a lookaround is a BRACKETING construct with a body.
     * The rule it encodes is PCRE2's GRAMMAR, not "is this zero-width" — which
     * matters here more than anywhere else in this list, because a lookaround
     * IS zero-width and the reflex answer is therefore the wrong one.
     *
     * ANSWERING `true` WOULD REFUSE `(?=a)*`, AND DESIGN §2.6 MEASURED THAT
     * QUANTIFIED LOOKAROUND SHIPS: all fourteen forms compile in BOTH oracles,
     * including `(?=a)*+`, and the empty-iteration cells (`^(?=a)*a$`,
     * `^(?:(?=a))*a$`, `^(?:(?=a)|b)*a$`, `^(?:(?!x))*a$`, `^(?:(?=(a)))*a$`)
     * all terminate in 0.0000s and agree with python. `false` is what lets
     * `try_quant` accept the quantifier, and `pcrec_nullable`'s A_LOOK arm is
     * what stops accepting it from hanging. The two are one decision read by
     * two passes. */
    case A_LOOK:
    /* [DD-14] NOT A BARE ANCHOR, and design §2.6 MEASURED the cells that make
     * `false` the answer rather than the reflex.
     *
     * A call is an ORDINARY REPEATABLE ATOM: `(?&g){2}`, `(?&g)+`, `(?&g)*`
     * are ordinary repeats on 10.46, `^(a?)(?1)*$` on "aaa" is (0,3), and a
     * NULLABLE callee under `*` (`(?(DEFINE)(?<g>a?))(?&g)*` on "aaa") and an
     * EMPTY one (`(?(DEFINE)(?<g>))(?&g)*` on "") both TERMINATE. So every
     * call spelling is quantifiable and a bare call as a group's whole body
     * must be WRAPPED — `pcrec_wrap_bare_anchor` below is the other half —
     * exactly as `(a)` is.
     *
     * IT IS `A_BREF`'s ANSWER FOR `A_BREF`'s REASON: the construct CONSUMES
     * TEXT, which is the property every member of the `true` list lacks. A
     * lookaround needed the longer argument above because it really is
     * zero-width and the reflex answer is the wrong one; a call is not
     * zero-width at all (except when its callee happens to be), so the reflex
     * and the measurement agree here.
     *
     * `false` is what lets `try_quant` accept the quantifier, and
     * `pcrec_nullable`'s `A_CALL` arm — the SCC fixpoint, §2.6 — is what stops
     * accepting it from hanging on a nullable callee. The two are one
     * decision read by two passes, `A_LOOK`'s pairing exactly. Note design
     * §2.6's further RULING that a call-bearing body is declined by every
     * RUNG (possessive included, where there is no empty-iteration guard at
     * all): that is `pss_walk`'s and `rd_shape`'s arms, not this one. */
    case A_CALL:
        return false;
    }
    return false;
}

/* Seals a group's body so the GROUP is a repeatable item: wraps `body` in an
 * A_CAT with a trailing A_EMPTY when it is a bare anchor (pcrec_is_bare_anchor),
 * so the quantifier lands on a CAT rather than directly on the anchor; clears
 * the flag of a body that is a bare option run; unchanged otherwise. Every
 * body-carrying group calls it at its `)`.
 *
 * K124: a bare option run is err 109 only where IT is the quantified item
 * (`a(?i)*`); a group whose whole body is one (`(?:(?i))*a`, `((?s))?a`,
 * `(?i:(?s))*`, `(?>(?i))+`) is an ordinary repeatable group in libpcre2
 * 10.46, matching what its (empty) body matches. The run is an A_EMPTY whose
 * flag only the quantifier check reads, so clearing it in place, rather than
 * wrapping it, leaves the tree of every group that was already right (`((?i))a`,
 * `x(?>(?i))y`) exactly as it was. */
Ast *pcrec_wrap_bare_anchor(Ctx *cx, Ast *body)
{
    body->look_item = false;   /* K275: a group is not the assertion it holds */
    if (!pcrec_is_bare_anchor(body)) {
        body->not_repeatable = false;
        return body;
    }
    Ast *cat = node(cx, A_CAT);
    cat->l = body;
    cat->r = node(cx, A_EMPTY);
    return cat;
}

/* ---- the x-mode lexer (MOD-0.5d) ----------------------------------------
 *
 * Under `(?x)`/`(?xx)` PCRE2 deletes pattern whitespace and `#`-comments
 * OUTSIDE classes before they can be tokens. Every rule below is measured
 * (probe_mod05b.c's controlled census, probe_mod05d.c's boundary cells):
 *
 *   - the skip set is {09,0A,0B,0C,0D,20,85} — 0x85 (NEL) is skipped, so
 *     this is NOT \s's set (census 6), and the set is written out here
 *     rather than derived from any class table. It is a set of pattern
 *     CHARACTERS, read in the pattern's encoding: under `utf8` it is
 *     Unicode Pattern_White_Space, which adds U+200E U+200F U+2028 U+2029
 *     (K115: libpcre2 10.46 PCRE2_UTF census over every code point, lane
 *     langfix); under `byte` no character exceeds 0xFF, so those four are
 *     inert and the byte set is unchanged;
 *   - a `#` comment runs to the next 0x0A ONLY — 0x0D and even the skipped
 *     0x85 do NOT terminate it (`(?x)a#c\rb` matches just "a"): the
 *     terminator is the NEWLINE convention (NEWLINE_LF, DD-11), not the
 *     skip set;
 *   - skipping happens at TOKEN boundaries: between an atom and its
 *     quantifier (`(?x)a +` quantifies), before a lazy marker
 *     (`(?x)a + ?` is lazy), across `|`, inside groups — but NOT inside
 *     the `(?` option run (`(?x)( ?i)` is the 109-shape error, the run is
 *     lexically tight), NOT inside a brace quantifier's own interior (the
 *     space/tab tolerance there is pcrec_brace_quant_shape's own measured
 *     rule; a NEWLINE inside braces defeats quantifier-hood even under x),
 *     and NOT inside classes (single x; xx's separate in-class deletion is
 *     cls_skip below).
 *
 * xlevel == 0 makes every call a no-op, which is what keeps the base
 * grammar byte-identical with the module disabled. */
/* True for the characters (?x)'s pattern-whitespace skip set includes --
 * deliberately NOT \s's set (0x85 NEL included), per the banner above's
 * measured table. */
static bool xskip_char(unsigned c)
{
    return c == 0x09 || c == 0x0a || c == 0x0b || c == 0x0c ||
           c == 0x0d || c == 0x20 || c == 0x85 ||
           c == 0x200e || c == 0x200f || c == 0x2028 || c == 0x2029;
}

/* The byte length of the skippable pattern character at cx->pos, 0 if it is
 * not one. A byte >= 0x80 is decoded in the pattern's encoding
 * (pcrec_pat_char), so ill-formed text refuses here exactly as it would one
 * step later as a literal. */
static int xskip_len(Ctx *cx, int c)
{
    if (c < 0x80) return xskip_char((unsigned)c) ? 1 : 0;
    int len;
    unsigned cp = pcrec_pat_char(cx, cx->pos, &len);
    return xskip_char(cp) ? len : 0;
}

/* [M4-QUOTING] true iff `\Q` at cx->pos would quote NOTHING: the next two
 * bytes are exactly `\E`, or nothing at all follows `\Q` (true end of
 * pattern -- `\Q` alone is measured against libpcre2 10.46 to compile
 * byte-identically to `\Q\E`). Only ever asked with `peekc(cx)=='\\' &&
 * peekc2(cx)=='Q'` already true. A NON-empty `\Q` is not this function's
 * business: it is real content, and only esc_atom/p_class's own explicit
 * open (not this transparency check) may consume it. */
static bool q_open_is_empty(Ctx *cx)
{
    return (cx->pos + 3 < cx->patlen &&
            cx->pat[cx->pos + 2] == '\\' && cx->pat[cx->pos + 3] == 'E') ||
           cx->pos + 2 >= cx->patlen;
}

/* [M4-QUOTING] the boundary-transparency step (design's QF_LEXICAL note,
 * SPEC-MOD0 finding A: "\Q literalises [the quantifier target] -- a bare
 * yes there would be false"). `a\Q\E*` must compile with `*` binding to
 * `a` (measured: libpcre2 emits ONE bytecode node, "a*+", not two) and
 * `a*\Q\E?` must read the `?` as the LAZY marker on that same `*`
 * (measured: "a*?") -- both require an EMPTY `\Q\E`, and a stray `\E`
 * with no open `\Q` at all (measured: `a\Eb` is "ab"), to vanish at
 * EXACTLY the two places `xskip` already runs: p_cat's leading position
 * and p_rep's own post-atom position (which is what lets a quantifier and
 * its lazy marker "bind across skipped bytes" the way MOD-0.5d's `(?x)`
 * whitespace already does). A NON-empty `\Q` must NOT be touched here --
 * it is real content for esc_atom to open, one quoted byte at a time, so
 * this function only ever removes an EMPTY `\Q\E` or a bare `\E`, never a
 * `\Q` with something to say. While `cx->in_quote` is true there is a
 * REAL quoted byte pending (guaranteed: `cat_ends` and this function's own
 * loop both close an EXHAUSTED quote -- on `\E` or true end -- before
 * returning control to a caller that might invoke p_atom), so every byte
 * there is content, never skippable, including one that LOOKS like
 * whitespace or a stray `\E` would elsewhere: `(?x)\Q a b \E` keeps its
 * literal spaces (measured). */
static void xskip(Ctx *cx)
{
    for (;;) {
        if (cx->in_quote) {
            if (peekc(cx) == '\\' && peekc2(cx) == 'E') {
                cx->pos += 2;
                cx->in_quote = false;
                continue;
            }
            return;
        }
        if (cx->mods->xlevel) {
            int c = peekc(cx);
            if (c == '#') {
                cx->pos++;
                while ((c = peekc(cx)) >= 0 && c != 0x0a) cx->pos++;
                continue;
            }
            int n = c >= 0 ? xskip_len(cx, c) : 0;
            if (n) { cx->pos += (size_t)n; continue; }
        }
        if (pcrec_feature_enabled(cx->enabled_features, FEAT_QUOTING) &&
            peekc(cx) == '\\' && peekc2(cx) == 'E') {
            cx->pos += 2;   /* a stray \E: in_quote is already false here */
            continue;
        }
        if (pcrec_feature_enabled(cx->enabled_features, FEAT_QUOTING) &&
            peekc(cx) == '\\' && peekc2(cx) == 'Q' && q_open_is_empty(cx)) {
            cx->pos += 2;   /* consume "\Q"; a following "\E" (if any) is
                              * picked up by the stray-\E branch above on
                              * the next spin through this same loop */
            continue;
        }
        return;
    }
}

/* xx's CLASS-INTERIOR deletion (the D30 §7 hazard): unescaped SPACE and
 * TAB — exactly {09,20}, measured census — vanish before ANY structural
 * decision inside a class: before the negation check (`(?xx)[ ^a]` is
 * negated), before range parsing (`(?xx)[a\t-\tz]` is the range a-z), and
 * ahead of the endpoint rule (`(?xx)[a- ]` is members {a,-} — the trailing
 * dash is literal because the deleted space leaves `]` after it). Escaped
 * whitespace survives (`\` is not deleted; the escape reads raw), and the
 * bounded POSIX-bracket scan reads raw too (`(?xx)[[: alpha :]]` is PCRE2's
 * unknown-name 130, the spaces belong to the name). Single `x` NEVER
 * touches a class interior. */
/* [K62 FIX] THE ONE DISSOLUTION RULE a bare `\E` and an immediately-empty
 * `\Q\E` both answer to, read by cls_skip (which MUTATES cx->pos, below)
 * and cls_peek_past_dash (which only LOOKS AHEAD, further down) so the two
 * cannot disagree about what "in a class, at this byte, is there a quote
 * marker with nothing between its open and its close" means. Before this
 * helper existed cls_peek_past_dash recognised ONLY the four-byte `\Q\E`
 * spelling, so its dash-vs-literal lookahead saw a live backslash at a
 * bare `\E` and committed to a RANGE — `[0-\E]` then read the class's own
 * `]` as the high endpoint and refused as an unterminated class (K62). A
 * NON-empty `\Q` is never a candidate here: it is real content, opened
 * only by p_class's own explicit check, never dissolved. Returns the
 * number of bytes at `pos` this dissolves to nothing (2 for a bare `\E`,
 * 4 for `\Q\E`, 0 for neither) — a length, not a mutation, so the mutating
 * caller advances `cx->pos` itself and the lookahead advances its own
 * local index.
 *
 * `in_quote` DISTINGUISHES THE TWO SPELLINGS AND MUST NOT BE DROPPED. A
 * bare `\E` closes/dissolves regardless of whether a quote is open. A
 * `\Q\E` does NOT — while a quote is ALREADY open (real content pending),
 * its own `\` and `Q` are two ordinary quoted BYTES, not a nested open,
 * and only the trailing `\E` closes; `cls_skip`'s caller always passes its
 * live `cx->in_quote`. `cls_peek_past_dash` passes `false` unconditionally
 * because its walk never enters a real (non-empty) quote in the first
 * place — every dissolve it takes is itself immediately-empty, so there is
 * no live quote state to carry between steps. Getting this backwards was
 * measured live: `[\Qa\Q\E]` (quote opened once, `a`, then a nested `\Q`
 * that is really the literal bytes `\` and `Q` followed by the real
 * closing `\E`) lost its `\` and `Q` members entirely under a version of
 * this helper that ignored `in_quote` and dissolved all four bytes as an
 * empty nested quote — caught by tests/quoting/d27/charclass.rxt:52-53,
 * which is why that file's own two cells are the regression witness for
 * this rule and not merely incidental corpus coverage. */
static size_t cls_dissolve_len(const Ctx *cx, size_t pos, bool in_quote)
{
    if (!pcrec_feature_enabled(cx->enabled_features, FEAT_QUOTING)) return 0;
    if (pos + 1 < cx->patlen && cx->pat[pos] == '\\' && cx->pat[pos + 1] == 'E')
        return 2;
    if (!in_quote &&
        pos + 3 < cx->patlen && cx->pat[pos] == '\\' && cx->pat[pos + 1] == 'Q' &&
        cx->pat[pos + 2] == '\\' && cx->pat[pos + 3] == 'E')
        return 4;
    return 0;
}

/* [M4-QUOTING] the class-interior twin of xskip's boundary transparency,
 * called at every position p_class might be about to read a NEW item from
 * (its own header comment lists them). A `\E` — closing an open quote OR
 * stray, the two cases needing IDENTICAL handling here since both simply
 * stop being quoted at this byte — is always transparent (measured:
 * `[a\Eb]` is {a,b}, `[\Ea]` is {a}). An EMPTY `\Q\E` is transparent too,
 * and the reason it must be checked HERE rather than left to the main
 * loop's own explicit open is the range endpoint: `[a-\Q\Ez]` is measured
 * as the range a-z, i.e. the dash-lookahead and the high-endpoint read
 * (both call this function first) must see straight through it to the
 * real `z`. Both spellings go through `cls_dissolve_len` (K62) so this
 * function and its own lookahead sibling read one rule. A NON-empty `\Q`
 * is declined — real content, opened only by p_class's own explicit check
 * or (for a high endpoint) its own inline mirror of it. While `in_quote`
 * is true and NOT positioned at a dissolving marker, this returns
 * immediately without touching xx's ws/tab deletion: every byte there is
 * quoted content, and xx must not delete it (design's own semantics list
 * item 5; no oracle probe needed beyond `(?x)\Q a b \E` keeping its
 * literal spaces, already measured for xskip above). */
static void cls_skip(Ctx *cx)
{
    for (;;) {
        size_t dl = cls_dissolve_len(cx, cx->pos, cx->in_quote);
        if (dl) {
            cx->pos += dl;
            cx->in_quote = false;
            continue;
        }
        if (cx->in_quote) return;
        if (cx->mods->xlevel >= 2) {
            int c = peekc(cx);
            if (c == ' ' || c == '\t') { cx->pos++; continue; }
        }
        return;
    }
}

/* The byte a range-dash would bind to, seen THROUGH xx's deletion — the
 * dash-vs-literal decision (`- ]` = literal, `-\tz` = range) must look past
 * deleted bytes or `(?xx)[a- ]` mis-parses as a range. Identical to
 * peekc2 when the deletion is off.
 *
 * [M4-QUOTING] and now THROUGH an empty `\Q\E` too, non-mutating (this
 * function only peeks — cx->pos is untouched, exactly as before): measured,
 * `[a-\Q\E]` is members {a,-} (the trailing-dash rule, reached only if this
 * lookahead sees past the empty quote to the real `]`) and `[a-\Q\Ez]` is
 * the range a-z (reached only if it sees past the empty quote to the real
 * `z`). [K62 FIX] AND NOW THROUGH A BARE `\E` TOO, via the same
 * `cls_dissolve_len` cls_skip calls — this function used to recognise only
 * the four-byte `\Q\E` spelling, so `[0-\E]` saw a live backslash after
 * the dash, committed to a range, and the class's own closing `]` was
 * consumed as the high endpoint (K62: "missing terminating ]" on a legal
 * two-member class). Measured now: `[0-\E]` is {0,-}, `[a-\E]` is {a,-}.
 * A NON-empty `\Q` is not dissolved here — real content is a value,
 * not something to skip past — so this only removes exactly what cls_skip
 * itself would remove without touching cx->pos. ALWAYS PASSES `in_quote =
 * false` to `cls_dissolve_len`: every call site gates on `!cx->in_quote`
 * before invoking this lookahead (a dash inside an open quote is already
 * literal text, never a range operator), and the walk itself never enters
 * a REAL quote — every dissolve it takes is itself immediately empty, so
 * there is no live quote state for a later step to inherit. */
static int cls_peek_past_dash(Ctx *cx)
{
    size_t i = cx->pos + 1;
    for (;;) {
        if (cx->mods->xlevel >= 2)
            while (i < cx->patlen &&
                   (cx->pat[i] == ' ' || cx->pat[i] == '\t')) i++;
        size_t dl = cls_dissolve_len(cx, i, false);
        if (dl) { i += dl; continue; }
        break;
    }
    return i < cx->patlen ? (unsigned char)cx->pat[i] : -1;
}

/* [M5.0 stage 1/4] THE ENCODING ROW, resolved once for the two questions the
 * parser asks it: what does `[^x]` complement within (`max_cp`), and what does
 * `(?i)x` also match (`fold`). `src/core/compile.c` refuses an unknown or
 * not-yet-implemented encoding before `pcrec_parse` runs, so the lookup
 * succeeds on every path that can reach a class; the refusal here is the loud
 * form of "that stopped being true" rather than a fallback, because a silent
 * default would answer `byte`'s 0xFF and `byte`'s ASCII fold for an encoding
 * whose repertoire is larger — quietly narrowing every negated class and
 * quietly dropping every non-ASCII fold partner in the pattern. */
static const PcrecEnc *cls_enc(Ctx *cx)
{
    const PcrecEnc *e = pcrec_enc_by_id(cx->opt->encoding);
    if (!e)
        pcrec_ctx_fail(cx, 0, "internal error: no encoding row for id %d",
                 cx->opt->encoding);
    return e;
}

/* ---- case folding (OS-1, D18 case 1: the option folds into the front
 * end and never reaches run time) ----
 *
 * Caselessness is not a mode the matcher is in; it changes what the automaton
 * is built FROM. Every literal and every class is a 256-bit membership bitmap
 * already, so folding is "add the other case of every ASCII letter present"
 * and everything downstream — NFA, subset construction, byte equivalence
 * classes, minimization, emission — is unchanged and unaware. The generated
 * code has no flag, no branch and no tolower().
 *
 * [M5.0 stage 4] WHICH FOLD IS NOW A PARAMETER, AND EVERY CALLER STATES IT.
 * DD-1 (utf8_design.md §4) adds Unicode simple folding, and the two relations
 * disagree on Latin-1 rather than nesting — so there is no "the" fold and no
 * clamp that derives one from the other. Two answers, measured against
 * libpcre2 10.46 and reconfirmed on 10.48:
 *
 *   - a LITERAL or a RANGE written in the pattern folds by THE ENCODING'S
 *     relation (`cls_universe`'s own `PcrecEnc`), because it denotes code
 *     points in that encoding's repertoire. `[a-z]` under `-i -e utf8`
 *     matches U+212A and U+017F (§4.2c).
 *   - a NAMED BYTE SET — `\d`, `\w`, `\s`, a POSIX bracket, anything arriving
 *     through `pcrec_ast_class_from_bits` — folds by `pcrec_fold_ascii` AT
 *     EVERY ENCODING, because the set is named in the ASCII alphabet and
 *     PCRE2 widens it no further without `PCRE2_UCP` (§4.5). MEASURED: under
 *     `PCRE2_UTF|PCRE2_CASELESS`, `[[:lower:]]` and `\w` do NOT match U+212A
 *     while `[a-z]` and `[k]` do (the encoding's fold, no UCP needed). Under
 *     UCP `\w` is a different SET — `\p{Xwd}`, which contains U+212A
 *     outright — while `(?i)[[:lower:]]` still does not match it: UCP makes
 *     `[:lower:]` fold-inert (ucp_design.md §1.3, r1 SEM-1).
 *
 * A PROPERTY SET IS NOT FOLDED HERE AT ALL, by either relation, and stage 3
 * measured why: `\p{Lu}` under `-i` IS `\p{L&}` (the substitution module
 * `unicode-props` already made) and every other property is caseless-
 * invariant. Folding `\p{Lu}`'s span would add U+0345, an Mn that folds with
 * Greek iota — MEASURED not to match `[\p{Lu}]` or `[\p{Lu}x]` on either
 * reachable libpcre2. That is what makes `p_class` fold its OWN members and
 * union the produced ones afterwards rather than folding the merged set:
 * `[\p{Lu}k]` matches U+212A (the literal `k`'s doing) while `[\p{Lu}x]` does
 * not match U+0345, and only a per-contribution fold gets both right.
 *
 * ASCII-ONLY WAS DELIBERATE AND STILL IS, for the relation this file used to
 * hard-code: in the C locale bytes >= 0x80 have no case, which is exactly why
 * `byte` keeps it and `utf8` does not inherit it.
 *
 * ORDER MATTERS, AND IT IS EASY TO GET BACKWARDS: fold the POSITIVE set,
 * BEFORE negation. `[^a]` caseless means "neither a nor A" — fold {a} to
 * {a,A}, then complement. Folding the COMPLEMENT instead yields
 * {all but a} | swapcase{all but a} = every byte, so `[^a]` would match 'A'
 * and in fact everything. Both results are closed under case swapping, so no
 * later stage and no invariant check can tell them apart; only doing it in the
 * right order distinguishes them. tests/base/caseless.rxt pins this directly.
 *
 * Every site that builds an A_CLASS must fold. There are three: char_node
 * (literals and character escapes), p_class, and `.` — which needs no call
 * because "every byte but \n" is already case-closed. A post-parse walk over
 * the AST would catch future sites automatically and is deliberately NOT used:
 * AST depth is unbounded in pattern length (a long concatenation is a left-deep
 * A_CAT chain), so it would add exactly the recursion DD-10/TS-4 is trying to
 * remove. A new class-producing construct must call this itself. */
/* Folds `s` under fold relation `f` in place: collects every partner into a
 * SEPARATE set first (never adding while iterating -- see the comment above
 * for why a multi-member fold class would otherwise re-seed itself), then
 * unions the collected partners in. Every A_CLASS-producing site (char_node,
 * p_class, and `.`'s already-closed set) must call this itself; a post-parse
 * AST walk is deliberately not used (unbounded recursion in pattern length,
 * DD-10/TS-4). */
static void cls_casefold(Ctx *cx, PcrecCpSet *s, const PcrecFold *f)
{
    /* [M6.5.2] DERIVED FROM `pcrec_ascii_fold` (src/core/fold.c) rather than
     * from its own `'A'..'Z'` loop, and the change is behaviour-preserving by
     * construction: the table's ONLY non-identity entries are the 52 ASCII
     * letters, each mapping to its partner, so setting `fold[c]` for every set
     * `c` sets exactly the bits the loop used to set. What it buys is that the
     * fold now has ONE OBJECT a test can read — the caseless backreference
     * compare has to spell the same partition a second time in the encoding
     * residual (D23 boundary 1: an option that cannot compile away), and
     * `tests/backrefs/fold_agreement_check.c` ties the two over all 65,536
     * byte pairs. See fold.c for why two unchecked spellings were the shape
     * R32 E8 refused. */
    /* [M5.0 stage 4] THE PARTNERS ARE COLLECTED INTO A SECOND SET BEFORE ANY
     * IS ADDED, which is stage 1's `unsigned add[52]` generalised rather than
     * replaced. Adding while iterating would read the set the loop is
     * mutating — `[a]` under `-i` gains `A`, and a membership test later in
     * the same sweep would then see `A` and add `a` back. Harmless for the
     * ASCII relation (an involution, so the fixpoint is one step away) and
     * NOT harmless for a relation with three- and four-member classes, where
     * a partner seeding another partner is how a walk over `{k, K, U+212A}`
     * turns into a walk over whatever those three's partners are. The
     * separate `out` set makes one-step the SHAPE of the operation instead of
     * a property of the data.
     *
     * The bound is gone with the array: a code-point set has no 52.
     *
     * `partners` walks the RELATION and never the SET's members (internal.h),
     * so this costs at most the fold table's size plus one step per
     * interval, not the class's code points:
     * `(?i)[\x{0}-\x{10FFFF}]` is a legal pattern and visits 2,938 links, not
     * 1.1M code points. */
    PcrecCpSet out;
    pcrec_cpset_init(&out, &cx->arena);
    f->partners(s, &out);
    pcrec_cpset_add_set(s, out.iv, out.n);
}

/* [M5.0 stage 1] THE COMPLEMENT UNIVERSE, ASKED OF THE ENCODING (§2.7.1).
 *
 * `[^a]` means "every code point THIS ENCODING HAS except a", and until this
 * milestone there was no other universe available: a 256-bit bitmap's
 * complement is `~bits[i]` and the question could not be posed. Under `byte`
 * this returns 0xFF and every negation is the identical set; under `utf8` it
 * is 0x10FFFF. It is a RANGE, never a code-unit width and never a validity
 * predicate — enc.h's own field comment. `cls_enc` above carries the argument
 * for why a missing row is a loud internal error rather than a default. */
static unsigned cls_universe(Ctx *cx) { return cls_enc(cx)->max_cp; }

/* ---- [UCP] T2: WHICH FOLD A CLASS CONTRIBUTION TAKES (ucp_design.md §0.1) --
 *
 * One first-match TABLE serving every class site, replacing what used to be a
 * per-caller argument (char_node and p_class passed the encoding's fold,
 * `pcrec_ast_class_from_bits` the ASCII one). Rows are DATA — name, the fact
 * the predicate tests in one line, the predicate, the action — walked first
 * match, the last row always true. No row carries a deny flag: every one
 * changes ANSWERS, so all are D125's structurally ineligible kind.
 *
 * ORDER: each row narrows the next one's population. `inert` and
 * `ascii-named` are MEASURED exceptions to `latin1`/`encoding` (§1.3 rules 1
 * and 3: `(?i)[[:lower:]]` under UCP does not fold, `(?aW)(?i)\w` folds by
 * ASCII even under UTF|UCP), so they come first. `property` is not a fold at
 * all — module `unicode-props` already chose the caseless SPAN (`\p{Lu}` ->
 * `\p{L&}`), and folding on top of it is wrong (mod_uprops.c). */
typedef struct {
    const char *name;
    const char *applies;   /* the predicate, as one listable line */
    bool (*pred)(const Ctx *cx, ClsContrib k);
    const PcrecFold *(*fold)(const Ctx *cx);   /* NULL result: no fold */
} FoldRow;

static bool fr_caseful(const Ctx *cx, ClsContrib k)
{ (void)k; return !cx->mods->caseless; }
static bool fr_property(const Ctx *cx, ClsContrib k)
{ (void)cx; return k == CLS_PROPERTY; }
static bool fr_inert(const Ctx *cx, ClsContrib k)
{ (void)cx; return k == CLS_UCP_SET_INERT; }
static bool fr_named(const Ctx *cx, ClsContrib k)
{ (void)cx; return k == CLS_NAMED_BYTES; }
/* "the encoding is `byte`" asked of the encoding (DD-12 (7)): its universe is
 * one byte. PCRE2_UCP without PCRE2_UTF reads the bytes as Latin-1. */
static bool fr_latin1(const Ctx *cx, ClsContrib k)
{ (void)k; return cx->mods->ucp && cls_enc((Ctx *)cx)->max_cp <= 0xFFu; }
static bool fr_always(const Ctx *cx, ClsContrib k)
{ (void)cx; (void)k; return true; }

static const PcrecFold *fa_none(const Ctx *cx)   { (void)cx; return NULL; }
static const PcrecFold *fa_ascii(const Ctx *cx)  { (void)cx; return &pcrec_fold_ascii; }
static const PcrecFold *fa_latin1(const Ctx *cx) { (void)cx; return &pcrec_fold_latin1; }
static const PcrecFold *fa_enc(const Ctx *cx)    { return cls_enc((Ctx *)cx)->fold; }

static const FoldRow fold_rows[] = {
    { "none",        "(?i) is off at the contribution",                      fr_caseful,  fa_none   },
    { "property",    "a \\p set: unicode-props already chose its caseless span", fr_property, fa_none },
    { "inert",       "a fold-inert UCP set ([:lower:]/[:upper:] under UCP)",  fr_inert,    fa_none   },
    { "ascii-named", "a named or ASCII-restricted byte set (\\d \\w, POSIX)", fr_named, fa_ascii  },
    { "latin1",      "UCP under a one-byte encoding (PCRE2_UCP without UTF)",  fr_latin1,   fa_latin1 },
    { "encoding",    "always: the encoding's own fold relation",              fr_always,   fa_enc    },
};

/* T2's walk: the fold relation the first applicable row names for a
 * contribution of kind `k` under `cx`'s state, NULL for "no fold". */
static const PcrecFold *cls_fold_select(const Ctx *cx, ClsContrib k)
{
    for (size_t i = 0; i < sizeof fold_rows / sizeof fold_rows[0]; i++)
        if (fold_rows[i].pred(cx, k)) return fold_rows[i].fold(cx);
    return NULL;   /* unreachable: the last row is always true */
}

/* Folds `s` in place by the relation T2 selects for kind `k` (a no-op when it
 * selects none). */
static void cls_fold(Ctx *cx, PcrecCpSet *s, ClsContrib k)
{
    const PcrecFold *f = cls_fold_select(cx, k);
    if (f) cls_casefold(cx, s, f);
}

/* Finishes the already-allocated A_CLASS `a` from `s`: fold by T2, THEN
 * negate within the encoding's universe (the order cls_casefold's comment
 * explains), publish. `a` is allocated by the caller BEFORE its set, which is
 * the arena order every producer has always had. */
static Ast *cls_finish(Ctx *cx, Ast *a, PcrecCpSet *s, ClsContrib kind,
                       bool negate)
{
    cls_fold(cx, s, kind);
    if (negate) pcrec_cpset_complement(s, cls_universe(cx));
    pcrec_cpset_publish(s, a);
    return a;
}

Ast *pcrec_ast_class_from_cpset(Ctx *cx, PcrecCpSet *s, ClsContrib kind,
                                bool negate)
{
    return cls_finish(cx, node(cx, A_CLASS), s, kind, negate);
}

/* Builds an A_CLASS node for the single code point `c` (already range-checked
 * against the encoding's universe), folding in its case partners under the
 * scoped `-i` state via cls_casefold. */
static Ast *char_node(Ctx *cx, unsigned c)
{
    Ast *a = node(cx, A_CLASS);
    PcrecCpSet s;
    pcrec_cpset_init(&s, &cx->arena);
    /* [M5.0 stage 2] no `& 0xff` mask any more: `c` is a CODE POINT. Every
     * pre-stage-2 caller passed a byte, for which the mask was the identity;
     * the new callers (`\x{...}`, the multi-byte literal reader) pass values
     * the parser has already range-checked against the encoding's universe,
     * and masking one would silently alias U+0141 onto 'A'. */
    pcrec_cpset_add(&s, c, c);
    /* [M5.0 stage 4] THE ENCODING'S fold: `c` is a code point this encoding
     * has, so its partners are the ones this encoding calls partners. Under
     * `utf8` this is where `(?i)k` becomes `{k, K, U+212A}` — a class whose
     * members encode to one and three bytes, which §2.3's lowering already
     * builds as an alternation of byte sequences with no new machinery
     * (§4.2d). Under `byte` it is the 52-letter table, unchanged. */
    cls_fold(cx, &s, CLS_LITERAL);
    pcrec_cpset_publish(&s, a);
    return a;
}

/* [M5.0 stage 2] Read ONE pattern character at cx->pos and advance past it.
 * Under `byte` this is the byte; under `utf8` it decodes the encoding's own
 * character and refuses ill-formed pattern text (`pcrec_pat_char`,
 * src/opt/lower_enc.c — the one place that knows how an encoding spells a
 * character). Called exactly where a byte >= 0x80 was about to become a
 * LITERAL: no byte >= 0x80 is a metacharacter under any encoding, so the
 * dispatch sites stay byte-wise and only the literal arm widens. */
static unsigned lit_next_cp(Ctx *cx)
{
    int len;
    unsigned cp = pcrec_pat_char(cx, cx->pos, &len);
    cx->pos += (size_t)len;
    return cp;
}

/* [M6.5.2] The SAME constructor, exposed for module TUs, and exposed for the
 * same reason `pcrec_ast_class_from_bits` above it is: the caseless fold is
 * applied HERE and a producer that built its own singleton `A_CLASS` would
 * silently lose it. Module `backrefs`' digit port needs it because PCRE2's
 * rules 1 and 3 make `\0` and a re-read multi-digit run ORDINARY CHARACTERS —
 * `(?i)\101` matches "a" — and that fold is not optional. */
Ast *pcrec_ast_char(Ctx *cx, unsigned c) { return char_node(cx, c); }

/* The ONE constructor for a produced byte-set (MOD-0.3c): every set-producing
 * port builds its A_CLASS here, so the fold-BEFORE-negate order (see
 * cls_casefold above — the order only behaviour can check) and the fold
 * itself cannot be forgotten at a new site. Folding a case-closed set (\d,
 * \w) is a no-op; folding [[:lower:]] under -i correctly widens it to both
 * cases BEFORE [[:^lower:]]'s complement excludes them. */
Ast *pcrec_ast_class_from_bits(Ctx *cx, const unsigned char bits[32],
                               bool negate)
{
    Ast *a = node(cx, A_CLASS);
    PcrecCpSet s;
    pcrec_cpset_init(&s, &cx->arena);
    /* [M5.0 stage 1] The 32-byte table a port hands in is CONVERTED here, once
     * (§2.2.2): the generated `pcrec_cls_*[32]` tables keep existing — `\b`'s
     * mechanism and the DFA's alphabet refinement genuinely want BYTES — and
     * the `\w`/`\W` PRODUCER rows' output format becomes an interval list.
     * Both are renderings of one generated source, which is what stops the
     * word set from acquiring a second hand-maintained spelling. */
    pcrec_cpset_add_bits(&s, bits);
    /* [M5.0 stage 4] `pcrec_fold_ascii` AND NOT THE ENCODING'S, and that is a
     * fact about the INPUT rather than an encoding conditional: a 32-byte
     * bitmap is a set named in the ASCII alphabet — `\d`, `\w`, `\s`, a POSIX
     * bracket — and PCRE2 widens such a set no further under UTF unless
     * `PCRE2_UCP` is set, which pcrec has no axis for (§4.5). MEASURED under
     * `PCRE2_UTF|PCRE2_CASELESS`: `[[:lower:]]` and `\w` do NOT match U+212A,
     * while `[a-z]` and `[k]` DO — by the encoding's own fold, with no UCP.
     * What UCP changes is the SET, not this fold: UCP `\w` is `\p{Xwd}`,
     * which contains U+212A outright, and `(?i)[[:lower:]]` still does not
     * match it (ucp_design.md §1.3, r1 SEM-1). Handing this constructor the
     * encoding's fold would widen an ASCII-named set silently. */
    /* [UCP] now spelled as T2's `ascii-named` row rather than an argument. */
    return cls_finish(cx, a, &s, CLS_NAMED_BYTES, negate);
}

/* [M5.0 stage 3] THE SAME CONSTRUCTOR FOR A SET THAT ARRIVES AS INTERVALS —
 * module `unicode-props`' generated property tables, and every later producer
 * whose set is not byte-confined. Same fold-before-negate order, same single
 * home for it; the ONE thing it adds is the clamp.
 *
 * THE CLAMP IS THE ENCODING'S UNIVERSE AND IT IS NOT AN ERROR, which is the
 * opposite of what `\x{...}` does one function over, so the difference is
 * worth stating rather than leaving as an inconsistency a reader has to
 * reconcile. `\x{100}` under `--encoding=byte` NAMES a code point the
 * encoding does not have, and naming a thing that is not there is a mistake
 * worth refusing (§2.7.3). `\p{L}` names a SET, and a set intersected with a
 * smaller universe is a perfectly good smaller set — which is also, measured,
 * exactly what PCRE2's own 8-bit non-UTF build does: `\p{L}` there matches the
 * single byte 0xE9, because that build treats bytes 0..255 as code points
 * 0..255 (`utf8_design.md` §3.2's table). Refusing instead would make
 * `unicode-props` an encoding-gated module, which §3.2 measures it is not.
 *
 * THE CLAMP RUNS BEFORE THE NEGATION, so `\P{L}` is the complement of the
 * CLAMPED set within the same universe — the only reading under which
 * `\p{L}` and `\P{L}` partition the encoding's alphabet.
 *
 * AND IT APPLIES NO CASE FOLD, which is the one place this constructor
 * DIFFERS from `pcrec_ast_class_from_bits` rather than merely taking a
 * different input shape. `cls_casefold` widens a set by its members' ASCII
 * partners, and MEASURED that is not what a caseless property escape means:
 * PCRE2 under `-i` reads `\p{Lu}`, `\p{Ll}` and `\p{Lt}` as `\p{L&}` and
 * leaves every other property untouched (a 44-name × 12,290-code-point
 * differential and a full-space interval comparison, both with no
 * exception). An ASCII fold of `\p{Lu}` gives `A-Z` plus `a-z` plus the
 * non-ASCII uppercase letters, which is neither `Lu` nor `L&` and is wrong
 * on every non-ASCII cased letter. So the CALLER owns caselessness — module
 * `unicode-props` picks the right span before it gets here (mod_uprops.c's
 * call to `pcrec_ucd_find`) — and this function must not fold on top of a set that
 * already answered the question.
 *
 * The input list is required to be SORTED (the generator emits it canonical
 * and asserts the invariant), which is what lets the scan stop at the first
 * interval past the universe instead of testing every one. */
Ast *pcrec_ast_class_from_iv(Ctx *cx, const PcrecCpRange *iv, int n,
                             bool negate)
{
    Ast *a = node(cx, A_CLASS);
    PcrecCpSet s;
    pcrec_cpset_init(&s, &cx->arena);
    unsigned uni = cls_universe(cx);
    for (int i = 0; i < n; i++) {
        if (iv[i].lo > uni) break;
        pcrec_cpset_add(&s, iv[i].lo, iv[i].hi > uni ? uni : iv[i].hi);
    }
    /* [UCP] T2's `property` row, which selects no fold (above). */
    return cls_finish(cx, a, &s, CLS_PROPERTY, negate);
}

/* ---- escapes ---- */

/* [DD-11.3-prep] exported (was `static hexval`) so the DEFK_TEXTFN definition
 * for bare `\x` (src/parse/definitions.c's `pcrec_def_text_hex`) shares the
 * SAME per-digit decode this function's own two call sites below use — the
 * manager's "one decode site" ruling applied to the one digit-to-value
 * mapping that carries real semantic content (which byte a hex DIGIT means);
 * accumulating digits into a value (`v = v*16 + d`) is generic place-value
 * arithmetic with nothing PCRE2-specific to drift, so it is not duplicated
 * through a second exported helper. */
int pcrec_hexval(int c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* Skips the spaces and tabs a brace interior admits (defined with try_quant;
 * `\x{...}` reads the same measured set, K117). */
static void skip_quant_space(Ctx *cx);

/* Shared control/metachar escape decoding; returns byte value or -1 if the
 * escape is not a plain character escape. `epos` = offset of the '\'. */
static int esc_char_value(Ctx *cx, size_t epos)
{
    int c = nextc(cx);
    if (c < 0) pcrec_ctx_fail(cx, epos, "pattern ends with a trailing backslash");
    switch (c) {
    case 'n': return '\n';
    case 't': return '\t';
    case 'r': return '\r';
    case 'f': return '\f';
    /* no `case 'v'` — see the esc_modules note: PCRE2's `\v` is a vertical
     * whitespace CLASS, so it routes to module 'classes' rather than
     * decoding to 0x0B */
    case 'a': return '\a';
    case 'e': return 0x1b;
    case 'x': {
        /* [M5.0 stage 2] THE BRACED FORM IS BASE GRAMMAR NOW (utf8_design.md
         * §1.3 row 2/3, §2.7.3), range-checked against the ENCODING'S OWN
         * UNIVERSE rather than gated behind a module: 10.46 accepts `\x{41}`
         * at options=0 and refuses `\x{3b1}` there with err 134 ("character
         * code point value in \x{} or \o{} is too large"), accepting it only
         * under PCRE2_UTF — so the same spelling is legal or not depending on
         * a per-compile scalar, and the rule is a RANGE CHECK on the WRITTEN
         * value (§2.7.3: a derived set never passes through it — `[^a]`
         * under `byte` compiles while `\x{100}` under `byte` refuses).
         * Surrogates have no encoding and 10.46 refuses them in `\x{}` under
         * UTF; under `byte` they are above the universe anyway. */
        if (peekc(cx) == '{') {
            long long v = 0;
            int ndig = 0;
            cx->pos++;                                     /* the '{' */
            skip_quant_space(cx);   /* K117: 10.46 admits spaces/tabs */
            while (pcrec_hexval(peekc(cx)) >= 0) {
                v = v * 16 + pcrec_hexval(nextc(cx));
                if (v > 0x7FFFFFFFll) v = 0x7FFFFFFFll;    /* saturate: any
                    value this large is refused below, and saturating keeps
                    a 100-digit operand from overflowing the accumulator */
                ndig++;
            }
            skip_quant_space(cx);   /* ... around the digits, never inside */
            if (peekc(cx) != '}') {
                /* Not '}' and not a hex digit (the loop above consumed those)
                 * — 10.46's err-167 shape, which also covers the unclosed
                 * form ending the pattern. */
                pcrec_ctx_fail(cx, cx->pos,
                         "non-hex character in \\x{...} (closing brace "
                         "missing?)");
            }
            if (ndig == 0)                                 /* the empty \x{} */
                pcrec_ctx_fail(cx, epos, "digits missing after \\x");
            cx->pos++;                                     /* the '}' */
            if (v > (long long)cls_universe(cx))
                pcrec_ctx_fail(cx, epos,
                         "character code point value in \\x{...} is too "
                         "large (max U+%04X under encoding '%s')",
                         cls_universe(cx),
                         pcrec_enc_by_id(cx->opt->encoding)->name);
            if (v >= 0xD800 && v <= 0xDFFF)
                pcrec_ctx_fail(cx, epos,
                         "disallowed Unicode surrogate code point in "
                         "\\x{...}");
            return (int)v;
        }
        int v = 0, ndig = 0;
        while (ndig < 2 && pcrec_hexval(peekc(cx)) >= 0) {
            v = v * 16 + pcrec_hexval(nextc(cx));
            ndig++;
        }
        if (ndig == 0) /* PCRE2 error 178 (R1 review S-M2) */
            pcrec_ctx_fail(cx, epos, "digits missing after \\x");
        return v;
    }
    default:
        if (c >= '0' && c <= '9') return -2;               /* backref/octal */
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')) return -3;
        /* [M5.0 stage 2] an escaped byte >= 0x80 is the start of a LITERAL
         * character in the pattern's own encoding — `\α` is the literal α,
         * exactly as an unescaped one is (the ASCII-letter reservation above
         * does not extend past ASCII). Decode it rather than returning its
         * first byte as if it were the character. */
        if (c >= 0x80) { cx->pos--; return (int)lit_next_cp(cx); }
        return c;                                          /* escaped punct */
    }
}

/* [M4-QUOTING] the per-byte reader for an OPEN, real quote: cx->in_quote is
 * true and cx->pos sits at a byte that is genuinely quoted (never `\E`,
 * never true end — cat_ends and xskip both close an exhausted quote BEFORE
 * calling back into p_rep/p_atom, so by construction this function is
 * never entered any other way; the two checks below are the wall for that
 * invariant, not a code path this reaches). Called from BOTH the initial
 * open (esc_atom, on a fresh non-empty `\Q`) and every subsequent atom
 * position while the quote stays open (p_atom's own top-of-function
 * check) — one reader, since "the byte at cx->pos is literal" means the
 * same thing at either call site. Reads exactly ONE raw byte as an
 * ordinary literal atom, no metacharacter interpretation and no `\`
 * re-escaping of what follows (measured: `\Q\\E` is a single literal `\`,
 * i.e. a backslash inside a quote is just a byte, checked for `\E` at
 * every position rather than treated as an escape prefix of its own —
 * `\Q\Q\E` is the two literal bytes `\` and `Q`, never a nested quote). */
static Ast *p_quote_next(Ctx *cx)
{
    int c = peekc(cx);
    if (c < 0 || (c == '\\' && peekc2(cx) == 'E'))
        pcrec_ctx_fail(cx, cx->pos,
                 "internal error: quote mode reached a boundary its "
                 "caller (cat_ends/xskip) should already have resolved");
    /* [M5.0 stage 2] a quoted byte >= 0x80 is still one CHARACTER of the
     * pattern's encoding — `\Q` suppresses metacharacters, not the
     * encoding — so it decodes exactly as an unquoted literal does. */
    if (c >= 0x80) return char_node(cx, lit_next_cp(cx));
    cx->pos++;
    return char_node(cx, (unsigned)c);
}

/* Escape outside a class -> AST atom. Doorway 1: anything esc_char_value
 * declines (a digit, or a letter that is not a plain character escape) belongs
 * to the registry, which owns both the module name and the wording. */
static Ast *esc_atom(Ctx *cx)
{
    size_t epos = cx->pos - 1; /* at '\' */
    size_t save = cx->pos;
    int v = esc_char_value(cx, epos);
    if (v >= 0) return char_node(cx, (unsigned)v);
    cx->pos = save;
    /* [M4-QUOTING] module `quoting`'s ONLY producer: a lexer-mode
     * transition, not a registry port (RF_LEXICAL's own comment — "when
     * built, it is built in the lexer"), so it is decided HERE, before the
     * registry doorway, rather than through `pcrec_ext_escape`'s aport/
     * cport (both stay NO_PORT on this row forever). Reaching this line
     * with the module DISABLED falls straight through to the doorway below
     * exactly as before this module existed — byte-identical, since the
     * `if` simply does not fire.
     *
     * REACHING HERE AT ALL MEANS THIS `\Q` IS NON-EMPTY (or unterminated
     * WITH real content): xskip's own boundary transparency (this
     * function's only caller chain is p_rep->p_atom, and xskip runs
     * immediately before every such call — see its own comment) has
     * already dissolved every EMPTY `\Q\E` before parsing ever reaches an
     * atom position, so a live `\Q` here is guaranteed to have at least
     * one byte to quote before its `\E` or the true end of the pattern. */
    if (pcrec_feature_enabled(cx->enabled_features, FEAT_QUOTING) && peekc(cx) == 'Q') {
        cx->pos++;               /* the 'Q' */
        cx->in_quote = true;
        return p_quote_next(cx);
    }
    ExtResult r = pcrec_ext_escape(cx, WANT_RESULT, nextc(cx), false, epos);
    /* THE SPLICE (MOD-0.3c — the line D33 §9.3 promised would replace the
     * wall, visibly): a produced atom node is the construct.
     *
     * [M6.5.2] AND THE CURSOR NOW MOVES TO THE PRODUCER'S OWN `end`, which is
     * the obligation the original comment here recorded in advance: "the
     * cursor already sits past the two-byte escape, which is the whole
     * construct for every current producer; a LONGER-BODIED ATOM PRODUCER
     * must carry its own end and advance here." Module `backrefs` is that
     * producer — `\k<name>`, `\g{-1}`, `\10` and an octal re-read are all
     * longer than two bytes — and the failure of NOT doing this is not a
     * refusal: `^(?<n>a)\k<n>$` compiled to a matcher that consumed the
     * reference and then went on to match `<`, `n` and `>` as LITERALS. It
     * matched a different language, silently.
     *
     * Every producer reports `end`, and the two that used to leave it implicit
     * (the escape doorway's own set port, and module `assertions`' atom port)
     * now say so — the group doorway's splice at p_group_body has read `end`
     * this way since MOD-0.5c, so this is the escape doorway catching up with
     * the contract check06 already measures ("the CALLER advances at
     * RESULT"). */
    if (r.what == EXT_NODE) { cx->pos = r.end; return r.node; }
    pcrec_ext_finish(cx, &r);
    /* The wall (K11's fix is this shape): the escape doorway cannot decline
     * today — even "no row" is a refusal — so reaching here means the
     * ExtResult vocabulary grew without this call site learning the new
     * value. Fail loudly instead of flowing an unhandled value onward. */
    pcrec_ctx_fail(cx, epos, "internal error: escape doorway returned an unhandled outcome");
}

/* Escape inside a class -> byte value. The plain character escapes decode
 * here (base grammar); EVERYTHING else goes through the doorway, and since
 * MOD-0.3d that includes the FIX-3 (K13) base-semantics set — `\b` ->
 * backspace, `\0`..`\7` octal (up to three digits, <= \377, err 151
 * above), `\8` `\9` `\g` `\k` the literal letters — which are now the
 * rows' own BASE class ports (SCALAR data / the octal PORT_FN below),
 * answering whatever the enabled set says. The measured semantics are
 * unchanged (probe_fix3.c, 41 cells, zero disagreements; 127 corpus pins
 * held byte-identical through the migration); what moved is the HOME —
 * one table, one oracle-tied value per row, no parse.c special case for
 * the doorway to disagree with. A decoded escape is an ordinary range
 * endpoint, so `[0-\k]` and `[\1-\7]` need no extra code. */
static int esc_class_value(Ctx *cx, ExtResult *claim)
{
    size_t epos = cx->pos - 1;
    size_t save = cx->pos;
    int v = esc_char_value(cx, epos);
    if (v >= 0) return v;
    cx->pos = save;
    int c = nextc(cx);
    /* THE FIX-3 BLOCK THAT STOOD HERE IS GONE (MOD-0.3d): `\b` -> 0x08, the
     * octal re-read for `\0`..`\7`, and the literal fallbacks `\8 \9 \g \k`
     * are now the rows' own BASE class ports — SCALAR data for the fixed
     * bytes, PORT_FN (pcrec_clsport_octal below) for the digit scan — so
     * the doorway is entered and the port answers REGARDLESS of the enabled
     * set (ExtPort.base: these are PCRE2 base facts, not module features).
     * One home: the semantics parse.c used to hard-code are the same table
     * data check_class_ports ties to the measured class_expect column. */
    *claim = pcrec_ext_escape(cx, WANT_RESULT, c, true, epos);
    if (claim->what == EXT_SCALAR) {
        /* the CALLER moves the cursor at RESULT: `end` is one past the
         * construct (identical to the cursor for the two-byte escapes,
         * past the last consumed digit for octal) */
        cx->pos = claim->end;
        int val = claim->scalar;
        *claim = (ExtResult){ .what = EXT_NOT_MINE };
        return val;
    }
    /* [M5.0 stage 3] A PRODUCED MEMBER SET MOVES THE CURSOR TO ITS OWN `end`,
     * and until this stage nothing here needed to.
     *
     * Every earlier class producer's construct IS its two-byte escape — `\d`,
     * `\w`, `[[:alpha:]]`'s own doorway one branch up — so the cursor already
     * sat past it and the advance was invisible. `\p{L}` is the first member
     * producer with a BODY, and without this line the `{`, `L` and `}` are
     * re-read as ordinary class members: `[^\p{L}]` came out excluding `{` and
     * `}` as well as the letters, and `[\p{L}-z]` never saw its own dash.
     *
     * IT IS `esc_atom`'s [M6.5.2] LESSON AT THE CLASS POSITION, and that entry
     * predicted this one in advance ("a LONGER-BODIED ATOM PRODUCER must carry
     * its own end and advance here"). The failure has the same shape too: not
     * a refusal, a silently different language. The SCALAR branch above has
     * always advanced; this is the members branch catching up, and it is
     * `esc_class_value` rather than `p_class` that does it for the same reason
     * the scalar branch is here — this function owns the cursor from the
     * moment it consumes the backslash.
     *
     * FOUND BY tests/uprops/run_uprops_tests.sh's ORACLE-FREE invariant
     * `[^\p{L}] == \P{L}`, not by the membership differential: both sides of
     * that differential compile `\p{L}` at an ATOM, where the bug does not
     * live. */
    if (claim->what == EXT_MEMBERS)
        cx->pos = claim->end;

    if (claim->what != EXT_REFUSAL && claim->what != EXT_MEMBERS)
        /* The wall — see esc_atom. EXT_REFUSAL and EXT_MEMBERS travel UP:
         * p_class decides whether they fire/OR as-is or trip the endpoint
         * rule's steps (K12 — §16's five steps need the claim visible at
         * the range site, which is what the returned-claims epilogue
         * exists for). */
        pcrec_ctx_fail(cx, epos, "internal error: escape doorway returned an unhandled outcome");
    return 0;
}

/* The octal class port (MOD-0.3d) — module-independent BASE semantics
 * (ExtPort.base), owned by parse.c because it is the base grammar's own
 * rule migrated to the seam, not a module's production: inside a class a
 * backreference is impossible, so `\0`..`\7` begin an octal escape — the
 * selector digit plus up to two more octal digits, value <= the encoding's
 * universe (\377 under byte), PCRE2 error 151 above it with the offset
 * where the digits ran out (FIX-3's
 * measured semantics, 41 cells, zero disagreements; pinned in
 * tests/base/class_escape_fallbacks.rxt). The port never moves cx->pos —
 * it reports `end` and the caller advances at RESULT (check06's rule). */
ExtResult pcrec_clsport_octal(Ctx *cx, const RegRow *rw, ExtWant want,
                              size_t at, size_t from)
{
    (void)from;
    ExtResult res = { .what = EXT_SCALAR, .at = at, .msg = "",
                      .answered_at = want };
    int val = rw->sel - '0', ndig = 1;
    size_t p = cx->pos;
    while (ndig < 3 && p < cx->patlen &&
           cx->pat[p] >= '0' && cx->pat[p] <= '7') {
        val = val * 8 + (cx->pat[p] - '0');
        p++; ndig++;
    }
    /* K125: the ceiling is the ENCODING'S universe, the `\x{...}` rule's
     * range check (§2.7.3): `\400`..`\777` are U+0100..U+01FF under utf8
     * (libpcre2 10.46 PCRE2_UTF) and err 151 under byte only. */
    if ((unsigned)val > cls_universe(cx)) {
        ExtResult err = { .what = EXT_REFUSAL, .at = p,
                          .msg = "octal value is greater than \\377 in 8-bit "
                                 "non-UTF-8 mode",
                          .answered_at = want };
        return err;
    }
    res.scalar = val;
    res.end = p;
    return res;
}

/* ---- [...] classes ---- */

/* Reads and decodes ONE class member at the current position, used at both
 * the low endpoint (the item-loop top) and the high endpoint (the range
 * arm, p_class_range): a live `\Q` opens transparently here first
 * (dissolving an immediately-empty `\Q\E` via `cls_skip`, same as the
 * plain-byte case — [M4-QUOTING]), then the four-way rule applies
 * identically at both positions — quoted byte / escape via
 * `esc_class_value` / high byte via `lit_next_cp` / plain byte
 * ([M5.0 stage 2]). The item-loop top already opens a live `\Q` and checks
 * for truncation before ever reaching this call, so both checks below are
 * no-ops there by construction; the range arm has no such earlier check of
 * its own, which is what makes this call self-sufficient there. Measured:
 * `[a-\Qz\E]` and `[a-\Q\Ez]` are both the range a-z (a quote answering for
 * the high endpoint, or dissolving to nothing before it), `[a-\Qzy\E]` does
 * not drop `y` (a quote closing with bytes still pending is picked up as
 * ordinary members on a later call), and a `\Q` opened here with nothing
 * left in the pattern (`[a-\Q` at true end) raises the class's own
 * "missing terminating ]" rather than reading -1 as a byte value.
 * `opening` is the class's `[` offset, for that message. `*quoted` reports
 * whether the read byte was quoted content; `*claim` is set exactly as
 * `esc_class_value` sets it — the caller supplies its initial NOT_MINE
 * value, unchanged on every other path. At the low site `*quoted`
 * OVERWRITES the loop top's own capture with the read-time value; the two
 * are equal today because nothing between the loop top and this call
 * writes `cx->pos` or `cx->in_quote` (the class-bracket doorway never moves
 * the cursor), and the day that stops being true this header's three
 * no-op claims fail together — check them, not one of them. */
static int cls_read_member(Ctx *cx, size_t opening, ExtResult *claim, bool *quoted)
{
    if (!cx->in_quote && pcrec_feature_enabled(cx->enabled_features, FEAT_QUOTING) &&
        peekc(cx) == '\\' && peekc2(cx) == 'Q') {
        cx->pos += 2;
        cx->in_quote = true;
        cls_skip(cx);   /* an immediately-empty quote dissolves too */
    }
    if (cx->in_quote && peekc(cx) < 0)
        pcrec_ctx_fail(cx, opening, "missing terminating ] for character class");
    *quoted = cx->in_quote;
    int c = nextc(cx);
    /* [M5.0 stage 2] a member byte >= 0x80 (quoted or not — a quote
     * suppresses metacharacters, not the encoding) is the start of one
     * literal CHARACTER; back onto it and decode (§2.7). */
    if (!*quoted && c == '\\')
        return esc_class_value(cx, claim);
    if (c >= 0x80) { cx->pos--; return (int)lit_next_cp(cx); }
    return c;
}

/* Parses a class range's high endpoint and adds the resulting interval to
 * `set`, once the caller (p_class) has already detected the range dash —
 * the lookahead that decides whether to call this stays with the caller,
 * since it needs cls_peek_past_dash's own \E-transparent peek before
 * committing to a range at all. `lo`/`loclaim` are the already-decoded LOW
 * endpoint (the caller's own `cls_read_member` call).
 *
 * THE ENDPOINT RULE (K12; design §16 as R14-corrected), five steps in
 * PCRE2's measured evaluation order — probe evidence in
 * tests/probes/probe_endpoint_k12.c, every cell pinned in tests/reject/
 * with failing-then-passing pins:
 *
 *   1. the LOW endpoint's own error      ([\A-z] 107, [[.a.]-z] 113)
 *   2. the HIGH pair-open short-circuit  ([0-[:digit:]] 150 with
 *      no evaluation — the (bracket, high) deviating cell,
 *      implemented BY pair_opens, which R14 struck from D33's
 *      deletion list for exactly this)
 *   3. the HIGH endpoint's own error     ([\d-\A] 107 — beats
 *      the low side's SET)
 *   4. either endpoint certifiably SET-shaped -> invalid range
 *      ([0-\d], [\d-z], [\d-\w] all 150)
 *   5. scalar ordering                   ([z-a] 108)
 *
 * A claim that is NOT certifiably SET (a body-dependent row — \p{...}
 * until MOD-0.6's property table) fires as the construct's own refusal
 * at steps 1/3: the module promise is the honest answer where pcrec
 * cannot certify PCRE2's 150 ([0-\p{Foo}] is 147, not 150). */
static void p_class_range(Ctx *cx, size_t opening, int lo, ExtResult *loclaim,
                           PcrecCpSet *set)
{
    size_t dashpos = cx->pos;
    cx->pos++; /* '-' */
    cls_skip(cx);   /* xx: ws between '-' and the high endpoint */
    if (loclaim->what == EXT_REFUSAL && !loclaim->ep_set_certain)
        pcrec_ext_finish(cx, loclaim);              /* step 1 */
    /* A RANGE ENDPOINT MAY NOT BE A CLASS-OPENING CONSTRUCT (R9/SPEC-FA):
     * `[0-[a]`, `[0-[:]` and `[0-[:digit]` all COMPILE in PCRE2 because no
     * pair closes — the endpoint test is the construct's own recognition
     * rule, not "the byte is `[`". */
    if (peekc(cx) == '[' &&
        pcrec_ext_class_pair_opens(cx, peekc2(cx), cx->pos + 2))
        pcrec_ctx_fail(cx, dashpos, "invalid range in character class");
    ExtResult hiclaim = { .what = EXT_NOT_MINE };
    bool hi_quoted;
    int hi = cls_read_member(cx, opening, &hiclaim, &hi_quoted);
    if (hiclaim.what == EXT_REFUSAL && !hiclaim.ep_set_certain)
        pcrec_ext_finish(cx, &hiclaim);              /* step 3 */
    /* step 4 — either side SET-shaped -> invalid range. A claim that
     * SURVIVED steps 1/3 is exactly that: a refusal here is a
     * certified-SET one (uncertified refusals fired above), and a
     * produced EXT_MEMBERS (MOD-0.3c) is a SET by construction — [0-\d]
     * is 150 with module classes enabled or disabled (§16.3's
     * composition-keeps-K12-closed bullet, live in both gate states). */
    if (loclaim->what != EXT_NOT_MINE || hiclaim.what != EXT_NOT_MINE)
        pcrec_ctx_fail(cx, dashpos,
                 "invalid range in character class"); /* step 4 */
    if (lo > hi)
        pcrec_ctx_fail(cx, dashpos, "range out of order in character class");
    pcrec_cpset_add(set, (unsigned)lo, (unsigned)hi);   /* a range is one interval */
}

/* Parses a `[...]` bracket expression starting just past `[`: the leading
 * `^`/`]` special cases, POSIX/extended-class doorway dispatch per member,
 * escape and range handling, folding each contribution at its own
 * constructor rather than the accumulated whole (§4's caseless rule — see
 * the comment below on why). The `A_CLASS` node is allocated up front but
 * published (its interval set attached) only at the bottom, because any of
 * several paths through this loop `pcrec_ctx_fail`s mid-accumulation and every
 * one abandons the node. Caller has already consumed the `[`. */
static Ast *p_class(Ctx *cx)
{
    size_t opening = cx->pos - 1; /* at '[' */
    Ast *a = node(cx, A_CLASS);
    /* [M5.0 stage 1] THE ACCUMULATOR IS A BUILDER AND THE NODE IS PUBLISHED
     * ONCE, at the bottom. The node is still allocated here because the loop
     * below `pcrec_ctx_fail`s out of the middle of its own accumulation on half a
     * dozen paths and every one of them abandons this node — publishing early
     * would leave a node carrying a set that is not the class. */
    PcrecCpSet set;
    pcrec_cpset_init(&set, &cx->arena);
    /* [M5.0 stage 4] THE PRODUCED MEMBERS ACCUMULATE SEPARATELY, because the
     * caseless fold applies to this function's OWN members and not to a set a
     * producer already answered the caseless question for. `[\p{Lu}k]` must
     * match U+212A (the literal `k`'s fold partner) and `[\p{Lu}x]` must NOT
     * match U+0345 (which folds with Greek iota and would arrive from folding
     * `L&`'s span) — MEASURED both ways, and only a per-contribution fold
     * gets both. Every producer folds its own contribution at its own
     * constructor (`pcrec_ast_class_from_bits` by ASCII, `pcrec_ast_class_
     * from_iv` not at all, each with its reason stated there), so the union
     * below adds a set that is already as folded as it should be.
     *
     * UNDER `byte` THIS CHANGES NOTHING: every produced set reaching the
     * union is already either ASCII-closed by its own constructor or a
     * property span containing both cases of every ASCII letter it holds.
     * The byte identity gate is the check. */
    PcrecCpSet prod;
    pcrec_cpset_init(&prod, &cx->arena);
    bool neg = false;

    cls_skip(cx);   /* xx deletes BEFORE the negation check: [ ^a] negates */
    if (peekc(cx) == '^') { neg = true; cx->pos++; }
    /* Doorway 4a: the class's OWN bracket can open a delimiter-pair construct
     * (`[.a.]` is an error at offset 0). A negated class suppresses it because
     * `^` sits between the bracket and the delimiter — `[^.a.]` compiles. */
    if (!neg) {
        ExtResult r = pcrec_ext_class_bracket(cx, WANT_RESULT, peekc(cx),
                                              opening, cx->pos + 1, true,
                                              false);
        pcrec_ext_finish(cx, &r);   /* EXT_NOT_MINE: carry on, cursor unmoved */
    }
    bool first = true;

    for (;;) {
        cls_skip(cx);   /* xx: unescaped SP/TAB are not members; also
                          * dissolves an empty \Q\E or a stray \E (M4-QUOTING) */

        /* [M4-QUOTING] a NON-empty `\Q` opens quote mode. cls_skip has
         * already made every EMPTY `\Q\E` and every `\E` transparent, so
         * reaching a live `\Q` here means real content follows. Opening
         * does not touch `first` — measured: `[\Q^\E]` does not negate
         * (the negation check, above, runs BEFORE this loop and sees the
         * raw `\` — unaffected either way) and `[\Q\E]` does not let the
         * `]` right after it close the class (PCRE2's own leading-`]`-is-
         * literal rule reaches straight through the dissolved empty quote
         * — measured: error "missing terminating ]", not an empty class),
         * both of which require an opening `\Q` to be as inert to `first`
         * as the bytes it goes on to quote are loud about being ordinary
         * members. */
        if (!cx->in_quote && pcrec_feature_enabled(cx->enabled_features, FEAT_QUOTING) &&
            peekc(cx) == '\\' && peekc2(cx) == 'Q') {
            cx->pos += 2;
            cx->in_quote = true;
            continue;
        }

        int c = peekc(cx);
        if (c < 0) pcrec_ctx_fail(cx, opening, "missing terminating ] for character class");
        /* [M4-QUOTING] a quoted byte is never the closer, never a POSIX
         * bracket doorway trigger, and never re-decoded through
         * esc_class_value even when its OWN value is '\\' or ']' or '['
         * (measured: `[\Qa]b\E]` is {a,],b} — the mid-quote `]` is a
         * literal member; `[\Q[:alpha:]\E]` is the eight literal bytes of
         * "[:alpha:]", not the POSIX class). `quoted` gates every one of
         * those three special-cases below without touching their logic
         * for an ordinary (non-quoted) `c`. */
        bool quoted = cx->in_quote;
        if (!quoted && c == ']' && !first) { cx->pos++; break; }
        bool at_content_start = first && !neg && !quoted;   /* R9/C3-4: `[[:<:]]` only */
        first = false;

        /* Doorway 4b: a bracket INSIDE the class. It declines far more often
         * than it fires — `[` is an ordinary member — and then falls through
         * to the member handling below. */
        if (!quoted && c == '[') {
            ExtResult r = pcrec_ext_class_bracket(cx, WANT_RESULT, peekc2(cx),
                                                  cx->pos, cx->pos + 2, false,
                                                  at_content_start);
            /* The K12 endpoint rule, bracket doorway, LOW side: a KNOWN
             * POSIX name (certifiably SET-shaped — ep_set_certain, set only
             * after every own-error check in the doorway declined) followed
             * by a range dash is PCRE2's invalid range (err 150, measured:
             * `[[:alpha:]-z]` and mid-class `[x[:alpha:]-z]` both 150),
             * where an unknown or whole-class-only name keeps its own error
             * (130/113 — those claims are never marked). The HIGH side is
             * the pair_opens short-circuit below, the (bracket, high)
             * deviating cell. */
            if (r.what == EXT_REFUSAL && r.ep_set_certain &&
                r.end + 1 < cx->patlen && cx->pat[r.end] == '-' &&
                cx->pat[r.end + 1] != ']')
                pcrec_ctx_fail(cx, r.end, "invalid range in character class");
            /* THE PRODUCED MEMBERS (MOD-0.3c): the caller consumes and the
             * caller moves the cursor — the doorway never writes cx->pos
             * (check06's rule). The low-side endpoint check above has a
             * produced twin: `[[:alpha:]-z]` is PCRE2 150 whether or not
             * module classes is enabled, so a set followed by a range dash
             * refuses HERE with the same offset the refusal path uses. */
            if (r.what == EXT_MEMBERS) {
                pcrec_cpset_add_set(&prod, r.node->u.cls.iv, r.node->u.cls.n);
                cx->pos = r.end;
                cls_skip(cx);   /* xx: [[:alpha:]\t-\tz] still hits the 150 */
                if (peekc(cx) == '-' && cls_peek_past_dash(cx) != ']' &&
                    cls_peek_past_dash(cx) >= 0)
                    pcrec_ctx_fail(cx, r.end, "invalid range in character class");
                continue;
            }
            pcrec_ext_finish(cx, &r);   /* EXT_NOT_MINE: ordinary member */
        }

        ExtResult loclaim = { .what = EXT_NOT_MINE };
        int lo = cls_read_member(cx, opening, &loclaim, &quoted);

        /* xx: deletion precedes RANGE PARSING (measured: [a\t-\tz] is the
         * range a-z), and the dash-vs-literal lookahead must see through it
         * (measured: [a- ] is members {a,-} — the trailing dash is literal
         * because only `]` remains after deletion). */
        cls_skip(cx);
        /* [M4-QUOTING] `!cx->in_quote` here is load-bearing: a QUOTED dash
         * (a quote still open after cls_skip declined to close it — real
         * content pending, not positioned at \E) is an ordinary literal
         * byte, not a range operator (measured: `[\Qa-b\E]` is {a,-,b},
         * not the range a-b — the same rule `[a\Q-\Ez]` already
         * established for a dash that IS the whole quoted span). Without
         * this guard the quoted `-` here would be misread as the SAME
         * range-forming dash an unquoted one is. */
        if (!cx->in_quote && peekc(cx) == '-' && cls_peek_past_dash(cx) != ']' &&
            cls_peek_past_dash(cx) >= 0) {
            p_class_range(cx, opening, lo, &loclaim, &set);
        } else {
            /* Not a range endpoint: a deferred REFUSAL fires exactly as it
             * always did — `[\d]` keeps its module promise while classes is
             * disabled — and produced MEMBERS (MOD-0.3c) are ORed in, which
             * is the same `[\d]` the day the gate opens. */
            if (loclaim.what == EXT_REFUSAL)
                pcrec_ext_finish(cx, &loclaim);
            if (loclaim.what == EXT_MEMBERS)
                pcrec_cpset_add_set(&prod, loclaim.node->u.cls.iv,
                                    loclaim.node->u.cls.n);
            else
                pcrec_cpset_add(&set, (unsigned)lo, (unsigned)lo);
        }
    }

    /* fold BEFORE negating — see cls_casefold's comment; the other order is
     * silently wrong and downstream cannot detect it. [M5.0 stage 1]: the
     * complement is taken within `[0, MAXCP(enc)]` (§2.7.1) — under
     * `--encoding=byte` that is the same function on the same set as a
     * bitmap's implicit 0..255. Keeping the complement EAGER and in this
     * one constructor, rather than carrying a `negated` flag to the
     * lowering, is what keeps this ordering rule checkable by sabotage row
     * S08 swapping two adjacent lines (§2.7.2's third argument).
     *
     * [M5.0 stage 4] fold THIS FUNCTION'S OWN members, union the produced
     * ones, then negate — the order §4.3 measured (`[^k]` caseless rejects
     * U+212A, so the negation is over the CLOSED set). A produced set is
     * already folded as its own producer decided, so unioning after the
     * fold is what makes "the caller owns caselessness" true of `\p`
     * inside a class as well as at an atom — see this function's own
     * `prod` declaration. */
    cls_fold(cx, &set, CLS_LITERAL);
    pcrec_cpset_add_set(&set, prod.iv, prod.n);
    if (neg) pcrec_cpset_complement(&set, cls_universe(cx));
    pcrec_cpset_publish(&set, a);
    return a;
}

/* ---- grammar: alt -> and ('|' and)* ; and -> cat, or with module `bool-ops`
 *      '~'? cat ('&' '~'? cat)* ; cat -> rep* ; rep -> atom quant? ---- */

static Ast *p_alt(Ctx *cx);
static Ast *p_alt_info(Ctx *cx, AltInfo *info);
static Ast *p_group_body(Ctx *cx, size_t apos);
static bool try_quant(Ctx *cx, int *rmin, int *rmax);

/* PARSE-1. Everything between a group's `(` and its matching `)`.
 *
 * WHY IT IS A SEPARATE FUNCTION, and it is not tidiness. A group's ENTRY and
 * EXIT bookkeeping must each sit on exactly ONE path, because a module handler
 * that RETURNS (rather than ending in pcrec_ctx_fail, which is all any doorway does
 * today) would otherwise skip whatever the exit path does. `cx->depth--` used
 * to sit after the doorway call, so it was already on a path a module could
 * never reach; the caller below now owns both ends and this function owns
 * none, so a `return` added anywhere in here stays balanced by construction.
 *
 * pcrec_ctx_fail's longjmp still bypasses the exit, and that is correct: it abandons
 * the parse. Verified structurally rather than assumed — `src/core/compile.c`
 * holds the compile's FAIL setjmp, its failure branch runs job_cleanup and
 * returns, and `Ctx` is a stack-local zeroed per pcrec_compile call, so no
 * caller can ever observe a half-unwound depth.
 *
 * THE FALLTHROUGH-DISCARD DEFECT THIS PARAGRAPH USED TO RECORD IS FIXED
 * (MOD-0.1's returned-claims epilogue). It was: if pcrec_ext_group ever
 * returned a node, control fell through into the body parse below and the
 * node was SILENTLY DISCARDED — reproduced as an exit-0 miscompile,
 * `(?%x)b)` compiling to bare `b`'s bytes with a stub row. The doorway call
 * sites in p_group_body now capture the ExtResult, pass it to the one
 * epilogue, and END IN A WALL (an internal-error pcrec_ctx_fail): a claim the
 * site does not handle is a loud deterministic refusal, never a
 * fallthrough. The first module port that returns a real value replaces
 * the wall with the splice — visibly, at the exact line — instead of
 * being dropped by code that never knew it existed.
 *
 * THE TWO DOORWAYS' NON-FAIL OUTCOMES ARE STILL DISJOINT, now carried by
 * the VALUE rather than by which function returned: class_bracket declines
 * with EXT_NOT_MINE and the cursor unchanged; this doorway can never
 * decline at all — registry.c's `(?` catch-all is REJECTED, so every byte
 * either names a module or is refused — so EXT_NOT_MINE from it hits the
 * wall as a registry defect. One struct spans both without "returns
 * normally" meaning opposite things, because "returns normally" now means
 * nothing on its own (D30 §3's "the answer is not an enum", answered by
 * making the answer a tagged value). */
static Ast *p_group(Ctx *cx, size_t apos)
{
    if (++cx->depth > PCREC_MAX_GROUP_DEPTH) /* PCRE2's exact cap, measured;
                              also bounds parser and AST recursion depth
                              (R1 review R-1). See core/limits.h */
        pcrec_ctx_fail(cx, apos, "parentheses are too deeply nested");

    /* The scoped-state save/restore moved from HERE to p_group_body's
     * body-parsing tail at MOD-0.5c, and the move is the semantics: a
     * body-CARRYING group is the scope boundary for inline options — measured,
     * not assumed: `(?i)` set inside a group leaks across that group's sibling
     * alternation branches and is restored at the immediately-enclosing `)`.
     * A BARE `(?i)` is spelled with parens but is not a group with a body,
     * and its whole point is to mutate the ENCLOSING scope — wrapping it here
     * unconditionally would restore its own effect at its own `)`, a
     * do-nothing construct. So the doorway path escapes the restore by
     * construction, and the body paths carry it. */
    Ast *body = p_group_body(cx, apos);

    cx->depth--;
    return body;
}

/* The '(' dispatcher, doorway 3's own caller: decides which of `(*...)`
 * (verbs/pattern-start options/script runs, caught as a family before
 * quantifier parsing ever sees a bare `*`), `(?...)` (registry doorway 2), or
 * an ordinary/named/non-capturing group this open paren starts, parses the
 * body accordingly, and -- for a body-carrying group -- saves/restores the
 * scoped inline-option state around it (moved here from p_group at MOD-0.5c,
 * since a body-CARRYING group is the scope boundary, not a bare `(?i)`). The
 * group is repeatable whatever its body (K124): `pcrec_wrap_bare_anchor`
 * clears a bare option run's flag, so `((?i))*` answers the same under
 * captures on or off. Reads/writes
 * cx->pos/cx->depth/cx->mods throughout. Caller invariant: called only from
 * p_group, which has already bumped cx->depth against PCREC_MAX_GROUP_DEPTH. */
static Ast *p_group_body(Ctx *cx, size_t apos)
{
    /* Doorway 3. `(*...)` is caught as a family — backtracking verbs,
     * pattern-start options and script runs — because otherwise `(` starts
     * a group, `*` is a quantifier with nothing to quantify, and the caller
     * is told "quantifier does not follow a repeatable item" about a
     * construct that is not a quantifier at all. */
    if (peekc(cx) == '*') {
        ExtResult r = pcrec_ext_verb(cx, WANT_RESULT, apos);
        /* THE SPLICE, and [M6.6.2] wave F is the wave the paragraph below
         * was written for — though not by the module the paragraph expected.
         * What accepts a form here is not module `verbs`: it is module
         * `lookaround`, through the twelve alpha spellings' own registry rows
         * (design §8.2, D71 item 3). The site is the same either way, because
         * what this branch handles is a doorway OUTCOME, not a module.
         *
         * It is doorway 2's splice, line for line, for doorway 2's reasons:
         * the port carried `end` past its own `)`, the caller advances
         * (check06's rule), and the return bypasses the body tail below,
         * which would otherwise parse the construct's body a second time. */
        if (r.what == EXT_NODE) { cx->pos = r.end; return r.node; }
        pcrec_ext_finish(cx, &r);
        /* The wall: every other outcome. This doorway cannot decline (D25 —
         * four answers, all refusals), so the PARSE-1 fallthrough-discard
         * shape is a compile-time impossibility here: an unhandled outcome
         * hits this line instead of flowing into p_alt. */
        pcrec_ctx_fail(cx, apos, "internal error: verb doorway returned an unhandled outcome");
    }
    /* Doorway 2, with the base grammar answering first: `(?:` is the one
     * construct here the base tier implements, so it never reaches the
     * registry even though it has a row there. */
    if (peekc(cx) == '?') {
        int c2 = peekc2(cx);
        if (c2 == ':') cx->pos += 2;
        else {
            ExtResult r = pcrec_ext_group(cx, WANT_RESULT, c2, apos);
            /* THE SPLICE (MOD-0.5c): a produced group construct is the whole
             * `(?...)`/`(?...:body)` — the port carried `end` past its own
             * `)`, the caller advances (check06's rule), and the return
             * DELIBERATELY bypasses the body tail below: a bare option run's
             * state mutation must reach the enclosing scope, so it must not
             * pass through this function's own save/restore. */
            if (r.what == EXT_NODE) { cx->pos = r.end; return r.node; }
            pcrec_ext_finish(cx, &r);
            /* The wall — see the verb doorway above. This is the exact site
             * PARSE-1 reproduced the exit-0 miscompile at ((?%x)b) compiled
             * to bare (b)'s bytes with a stub node): a claimed node can no
             * longer fall through into the body parse. */
            pcrec_ctx_fail(cx, apos, "internal error: (? doorway returned an unhandled outcome");
        }
    }
    /* plain '(' : capturing group — parsed as a group; capture spans are
     * reported starting with the VM engine (M4).
     *
     * THE HOOK POINT, now hooked (MOD-0.1, §18.1): "is this `(` a capturing
     * group" is known here and nowhere else. Reaching this line means the
     * doorways above did not fire, so the group is plain-`(` or `(?:` — and
     * `entry` still points at the byte after the `(`, so the two are
     * distinguishable here (`(?:`'s cursor moved, but its first byte was
     * '?'). PCRE2 assigns group numbers by OPENING-paren order, so the
     * increment sits before the body parse: inside `(\12...)` the enclosing
     * group is already number 1. The old claim that `\1`..`\9`'s
     * whole-pattern count "wants a lexical pre-scan instead" is RETIRED —
     * §18.1's measured resolution is deferred resolution against this
     * counter's end-of-parse value; the pre-scan is dead. */
    /* [M4.5b] The same hook now also decides whether this group gets an
     * A_CAP node. `capno` is read BEFORE the body parse for the same reason
     * the increment sits here — PCRE2 numbers groups by opening-paren order,
     * so an inner group must not steal the outer group's number. `want_caps`
     * is the ONLY gate: when it is false (--no-captures, --count-groups, the
     * syntax queries) the tree produced below is byte-identical to D31's,
     * which is what makes engine_m4.md §5.4's byte-identity gate structural.
     * See A_CAP's own comment in core/internal.h. */
    /* [M6.5.2] THE WRAPPER IS NOW BUILT UNCONDITIONALLY, and `--no-captures`
     * gets its tree back by DELETION at end of parse (`pcrec_bref_resolve`,
     * src/parse/mod_backrefs.c) rather than by never building it here.
     *
     * The reason is §6.3's ruling and it is not a preference: under
     * `--no-captures` a BACKREFERENCED group still needs its internal slots,
     * and "will any reference name this group" is not a question this line can
     * answer. The group may be referenced from text that has not been parsed
     * yet (`\1(a)` compiles), and the lexical pre-scan that could answer it is
     * the one `Ctx.ncap`'s own comment records as dead. So the wrapper is
     * built, and the pass that knows every reference removes the ones nothing
     * reads — which for a pattern with NO reference removes ALL of them and
     * reproduces this function's pre-[M6.5] output exactly.
     *
     * `first_cap_pos` STAYS gated on `want_caps`: it is `forces_captures`'
     * `why_pos`, a fact about a build that PROMISES group offsets, and a
     * `--no-captures` build promises none. */
    int capno = 0;
    if (cx->pat[cx->pos - 1] == '(' && !cx->mods->nocap) {
        cx->ncap++;
        capno = (int)cx->ncap;
        if (cx->want_caps && cx->first_cap_pos == (size_t)-1)
            cx->first_cap_pos = apos;
    }
    /* The scope boundary (moved from p_group at MOD-0.5c — see its comment):
     * a body-carrying group saves/restores the scoped state around ITS body,
     * so `(?i)` inside restores at this `)` and a bare `(?i)` (which returned
     * through the doorway splice above and never reaches this line) escapes
     * to the enclosing scope. `(?i:...)` does the same save/apply/restore
     * inside its port. Restore on the failure path is longjmp's problem:
     * pcrec_ctx_fail abandons the whole parse, no one reads cx->mods after it. */
    ParseMods saved_mods = *cx->mods;
    Ast *body = p_alt(cx);
    if (nextc(cx) != ')')
        pcrec_ctx_fail(cx, apos, PCREC_MISSING_CLOSE_PAREN_MSG);
    *cx->mods = saved_mods;
    body = pcrec_wrap_bare_anchor(cx, body);
    /* The capture wrap goes OUTSIDE the bare-anchor wrap above, so `(^)`'s
     * group spans the whole (empty) match rather than only the anchor. */
    if (capno) {
        Ast *cap = node(cx, A_CAP);
        cap->l = body;
        cap->u.cap.no = capno;
        cap->reg_at = apos;   /* no row: src/opt/select_engine.c's `&` refusal names it */
        /* Repeatable whatever the body (K124): the seal above already
         * cleared a bare option run's flag, so `((?i))*` answers the same
         * with captures on and with --no-captures (§5.4's gate). */
        body = cap;
    }
    return body;
}

/* The atom dispatcher: parses one repeatable item at the cursor -- a group via
 * p_group, a class via p_class, `.` (the encoding's whole universe minus `\n`
 * unless dotall), `^`/`$` (multiline resolved here, at the assertion, nowhere
 * else), an escape via esc_atom, a bare `*`/`+`/`?` refused as "quantifier
 * does not follow a repeatable item", a `{...}` disambiguated by trying it as
 * a quantifier first (try_quant) and only falling back to a literal `{` when
 * it isn't one, or an ordinary/multi-byte literal via char_node. While
 * cx->in_quote is set, bypasses all of this and returns the next quoted byte
 * instead. */
static Ast *p_atom(Ctx *cx)
{
    /* [M4-QUOTING] the SAME dispatch point every ordinary atom reaches,
     * taken first: while a quote is open there is a real quoted byte
     * waiting (guaranteed — see cat_ends/xskip), and it must bypass the
     * whole switch below (no metacharacters, no registry doorway) rather
     * than be read as whatever construct it would otherwise start. */
    if (cx->in_quote) return p_quote_next(cx);

    size_t apos = cx->pos;
    int c = nextc(cx);

    switch (c) {
    case '(':
        return p_group(cx, apos);
    case '[': return p_class(cx);
    case '.': {
        Ast *a = node(cx, A_CLASS);
        PcrecCpSet s;
        pcrec_cpset_init(&s, &cx->arena);
        /* [M5.0 stage 1] `.` IS "EVERY CODE POINT THIS ENCODING HAS", which is
         * the same universe `[^...]` complements within and is asked of the
         * same place (§2.7.1). Under `byte` that is `[0,0xFF]` and the two
         * lines below render to the identical 32 bytes the fill-and-clear pair
         * produced; under `utf8` it is `[0,0x10FFFF]`, and `.` matching one
         * CHARACTER rather than one byte is then a property of the lowering
         * rather than of this constructor. */
        pcrec_cpset_add(&s, 0, cls_universe(cx));
        /* NEWLINE_LF, oracle-anchored (DD-11). Under `(?s)` the clear is
         * skipped and `.` is the full 256-set — measured census 255 vs 256,
         * probe_mod05.c (MOD-0.5c). */
        if (!cx->mods->dotall) pcrec_cpset_remove(&s, '\n', '\n');
        pcrec_cpset_publish(&s, a);
        return a;
    }
    /* MULTILINE IS RESOLVED HERE, at the assertion itself, and nowhere else
     * (D62; assertions_design.md §8.2) — into the CHOICE OF NODE ([DD-11.5],
     * D168 addendum 1; ctx_span.md §4.4 table A): `(?m)^` is the context
     * node over the newline set with the `MLINE_BOL` row, a plain `^` is
     * the start PIN (the `SUBJECT_START` row, P2e). No field carries the
     * modifier past this line; the two nodes differ in their row, so their
     * CLASS differs (`pcrec_ctx_class`) and no analysis can read one as the
     * other. */
    case '^': {
        /* [UCP] U3 its offset rides the node (`Ast.reg_at`, no row), for a
         * refusal that names the anchor (select_engine.c's `island` row). */
        Ast *a = cx->mods->multiline ? mline_ctx(cx, CTXFN_MLINE_BOL, apos)
                                     : pcrec_ast_pin(cx, CTXFN_SUBJECT_START);
        a->reg_at = apos;
        return a; }
    case '$': {
        /* [VAR] THE `${` DOORWAY, and it is an `if` here rather than a
         * registry lookup because `$` is base grammar with no doorway to hang
         * a row off — `RK_BARE`'s own charter, and the same shape `\Q`'s
         * FEAT_QUOTING test takes three functions down. The module GATE lives
         * in `pcrec_vars_atom`, not here, so that a recogniser stays
         * independent of what is switched on (extension_design.md §12) and so
         * the refusal can name the module.
         *
         * WHAT THIS COSTS A PATTERN WITH NO VARIABLE: one byte compare, and
         * only on a `$`. A lone `$` still falls through to `A_EOL` below,
         * byte for byte. */
        if (pcrec_vars_is_doorway(cx)) return pcrec_vars_atom(cx, apos);
        Ast *a = cx->mods->multiline ? mline_ctx(cx, CTXFN_MLINE_EOL, apos)
                                     : node(cx, A_EOL);
        a->reg_at = apos;   /* no row, as `^` above; src/opt/span.c names it */
        return a; }
    case '\\': return esc_atom(cx);
    case '*': case '+': case '?':
        pcrec_ctx_fail(cx, apos, "quantifier does not follow a repeatable item");
    case '{': {
        /* K6. `*`, `+` and `?` above have always been rejected here; `{` was
         * not, because try_quant is only ever called from p_rep — AFTER an atom
         * — so a `{` reaching atom position was never asked whether it is a
         * quantifier. It became literal text, and `{1}` compiled a matcher for
         * the literal three characters instead of failing. Measured against
         * libpcre2 10.46: `{1}` `{2,3}` `{,5}` `{1,}` `{1}a` `a|{1}` `({1})`
         * `(?:{1})` are all error 109.
         *
         * The discriminator is exactly "did it parse as a quantifier", which
         * try_quant already computes, so the fix cannot over-reach: the
         * MALFORMED braces that stay literal in both engines (`a{`, `{}`,
         * `{,}`, `{1`, `}`) are precisely the ones try_quant declines.
         *
         * try_quant may also fail from inside, and that is the order PCRE2
         * uses — `{65536}` is 105 "too big" and `{3,1}` is 104 "out of order",
         * neither is 109. The offset matches PCRE2's too: it reports the
         * closing `}`, which is where try_quant leaves the cursor. */
        int rmin, rmax;
        cx->pos = apos;
        if (try_quant(cx, &rmin, &rmax))
            pcrec_ctx_fail(cx, cx->pos - 1, "quantifier does not follow a repeatable item");
        cx->pos = apos + 1;
        return char_node(cx, (unsigned)c);
    }
    case '~':
        /* [CHECKERS] U7b an operand's leading `~` was taken by `p_and`. */
        if (pcrec_bool_on(cx))
            pcrec_span_refuse(cx, cx->code_def, apos, "'~' stands only at the "
                              "very start of an operand of '&', before any "
                              "option setting; write \\~ for the character", "");
        return char_node(cx, (unsigned)c);
    default:
        /* [M5.0 stage 2] a byte >= 0x80 is never a metacharacter, but under a
         * multi-byte encoding it STARTS a character rather than being one:
         * back up onto it and read the whole literal (lit_next_cp; §2.7).
         * Under `byte` that is this same byte and the same one-byte advance. */
        if (c >= 0x80) { cx->pos = apos; return char_node(cx, lit_next_cp(cx)); }
        return char_node(cx, (unsigned)c);
    }
}

/* PCRE2 10.46, following Perl 5.34, tolerates SPACE and TAB inside a repeat
 * quantifier (K8). Exactly two bytes and exactly four places — measured against
 * libpcre2 10.46, every gap probed independently:
 *
 *     tolerated:  0x20 space, 0x09 tab
 *     NOT:        0x0a 0x0b 0x0c 0x0d — those make the brace literal text
 *     where:      { W m W , W n W }   — all four gaps, any run, mixed
 *
 * and nowhere else, which is the half that keeps this from over-reaching:
 * whitespace never joins digits (`a{1 2}` is literal, not `a{12}`) and never
 * stands in for a missing number (`a{ }`, `a{ , }`, `a{ ,}` stay literal
 * exactly as `a{}`, `a{,}` do). Both fall out of skipping only at the four
 * gaps, so there is no separate rule to keep in step.
 *
 * Note the call sites sit AFTER each `end_m`/`end_n` assignment, not before:
 * PCRE2 reports the offset where the DIGITS ran out, so `a{65536 }` is error
 * 105 at offset 7 (the space), not at the `}`. */

/* COST, measured (R7). K6 made every literal `{` in atom position pay a
 * try_quant scan it did not pay before, and the obvious cost model — "one more
 * call" — undercounts, because the old digit loop also bailed out after at most
 * six digits while the new one must reach the end of the run to make its
 * two-phase decision. Instrumented over 1 MB patterns: exactly 2.00x the calls
 * at every shape, and up to 286x the BYTES scanned on 999-digit runs.
 *
 * It is still linear, and provably so rather than just observably: try_quant
 * scans only the maximal digit run one byte past its `{`; those runs are
 * disjoint across distinct `{` positions (a `{` is not a digit); and each `{`
 * is examined at most twice, once by p_rep after the preceding atom and once by
 * p_atom when it becomes one. Total bytes scanned is bounded by 2 * patlen, and
 * the measurement saturates that bound where it used to use 0.7% of it. */
static void skip_quant_space(Ctx *cx)
{
    while (peekc(cx) == ' ' || peekc(cx) == '\t') cx->pos++;
}

/* Try to parse {m}, {m,}, {m,n} at '{'. Returns false (cursor restored) when
 * it is not a valid quantifier — PCRE then treats '{' as a literal.
 *
 * A count above 65535 is an ERROR (K5), not a reason to decline — declining
 * used to compile a matcher for a DIFFERENT LANGUAGE, the one class the
 * charter forbids. But the decision is TWO-PHASE, exactly as PCRE2 makes it:
 * the form must be a quantifier at all before its numbers are judged. Measured
 * against libpcre2 10.46:
 *
 *     a{65536}  a{65536,}  a{1,65536}  a{,65536}   -> error 105 (too big)
 *     a{65536   a{65536x}  a{65536,x}              -> compile, literal text
 *
 * so an overflow is REMEMBERED and raised only where this function would have
 * returned true; every `return false` still wins over it. Two further orderings
 * are measured, not guessed: too-big beats out-of-order (`a{65536,1}` is 105,
 * not 104), and the reported offset is where the offending number's digits ran
 * out, which is why each number's end position is kept separately. */
static bool try_quant(Ctx *cx, int *rmin, int *rmax)
{
    size_t save = cx->pos;
    /* SHAPE pre-test (MOD-0.3f): pcrec_brace_quant_shape is the ONE home of
     * "is this brace a quantifier", shared with the \N{ row's recogniser —
     * the R16 fix needs the same answer at both sites or \N{2,3} splits
     * between two grammars. The pre-test must accept exactly what the body
     * below accepts; the whole corpus, the brace reject pins and the fuzzer
     * break loudly if the two ever disagree, which is the drift net. */
    if (!pcrec_brace_quant_shape(cx->pat + cx->pos, cx->patlen - cx->pos))
        return false;
    cx->pos++; /* '{' */
    skip_quant_space(cx);               /* gap 1: `{` _ m */

    long m = 0, n;
    int ndig = 0;
    bool big_m = false, big_n = false;
    size_t end_m, end_n;

    while (peekc(cx) >= '0' && peekc(cx) <= '9') {
        int d = nextc(cx) - '0';
        if (!big_m) {           /* stop accumulating once it is already too
                                   big, so a 20-digit count cannot overflow */
            m = m * 10 + d;
            if (m > PCREC_MAX_REPEAT) big_m = true;
        }
        ndig++;
    }
    end_m = cx->pos;            /* BEFORE the skip — see skip_quant_space */
    skip_quant_space(cx);       /* gap 2: m _ (`,` | `}`) */
    bool have_min = ndig > 0;   /* {,n} == {0,n} since PCRE2 10.43 (M2 fuzzer
                                   finding); bare {,} and {} stay literal */

    if (peekc(cx) == '}') {
        if (!have_min) { cx->pos = save; return false; }
        cx->pos++;
        if (big_m) pcrec_ctx_fail(cx, end_m, "number too big in {m,n} quantifier");
        *rmin = (int)m; *rmax = (int)m;
        return true;
    }
    if (peekc(cx) != ',') { cx->pos = save; return false; }
    cx->pos++; /* ',' */
    skip_quant_space(cx);               /* gap 3: `,` _ n */

    if (peekc(cx) == '}') {
        if (!have_min) { cx->pos = save; return false; }
        cx->pos++;
        if (big_m) pcrec_ctx_fail(cx, end_m, "number too big in {m,n} quantifier");
        *rmin = (int)m; *rmax = -1;
        return true;
    }
    n = 0; ndig = 0;
    while (peekc(cx) >= '0' && peekc(cx) <= '9') {
        int d = nextc(cx) - '0';
        if (!big_n) {
            n = n * 10 + d;
            if (n > PCREC_MAX_REPEAT) big_n = true;
        }
        ndig++;
    }
    end_n = cx->pos;            /* BEFORE the skip — see skip_quant_space */
    skip_quant_space(cx);       /* gap 4: n _ `}` */
    if (ndig == 0 || peekc(cx) != '}') { cx->pos = save; return false; }
    cx->pos++;
    if (big_m) pcrec_ctx_fail(cx, end_m, "number too big in {m,n} quantifier");
    if (big_n) pcrec_ctx_fail(cx, end_n, "number too big in {m,n} quantifier");
    /* R7/T-4: this used to report `save`, the `{`, where PCRE2 reports the
     * closing `}` — the one brace diagnostic of the three whose offset did NOT
     * agree, and it quietly falsified the comment above. Aligned deliberately:
     * `a{3,1}` is offset 5 and `{3,1}` is offset 4, both matching libpcre2
     * 10.46. It is a behaviour change to a pre-existing message, so it is
     * pinned by name in tests/reject/ rather than left to be rediscovered. */
    if (m > n) pcrec_ctx_fail(cx, cx->pos - 1, "numbers out of order in {m,n} quantifier");
    *rmin = (int)m; *rmax = (int)n;
    return true;
}

/* Parses one atom (`p_atom`) followed by zero or more quantifier suffixes,
 * applying each as an `A_REP` wrap and folding a chain of quantifiers on
 * one atom the way PCRE2 does. Handles the possessive `+`/lazy `?` suffix,
 * `{m,n}`'s two-phase overflow rule (K5/K6/K8), and MOD-0.5d's
 * quantifier-binds-across-skipped-bytes rule under `(?x)`. `xskip` at the
 * top of the loop is a no-op inside an open `\Q...\E` quote (except at its
 * own `\E`), which is what keeps a quoted quantifier-lookalike byte a
 * literal rather than a suffix — see the loop's own comment for the D27
 * miscompile this guards. */
static Ast *p_rep(Ctx *cx)
{
    Ast *a = p_atom(cx);
    bool quantified = false;

    for (;;) {
        /* MOD-0.5d: a quantifier binds across skipped bytes — `(?x)a +`
         * quantifies (measured). This also leaves the cursor past any
         * trailing ws when the loop breaks, which is what lets cat_ends
         * and the group's `)` see their bytes. */
        xskip(cx);
        /* [M4-QUOTING] TIER-1 MISCOMPILE FIX (found by the D27 corpus on
         * the merged tree): a byte inside an OPEN quote must never be read
         * as a quantifier suffix, however much it looks like one --
         * `\Qa*b\E` is the three-byte literal "a*b" (measured against
         * libpcre2 10.46: `--features quoting '\Qa*b\E'` on subject "a*b"
         * is a single match of the whole 3 bytes; python has no \Q at all,
         * so libpcre2 is the only oracle here, per the module's own
         * standing rule), not `a*` followed by a literal `b`. `xskip`
         * above is a no-op while `cx->in_quote` is true and the current
         * byte is not `\E` (real quoted content pending -- see its own
         * comment), so `c` below could otherwise be the quoted BYTE
         * VALUE `*`/`+`/`?`/`{` read straight off pattern text, exactly
         * as if it were the real operator. This mirrors `p_atom`'s own
         * top-of-function guard: while a quote is open there is a real
         * quoted byte pending (cat_ends/xskip both close an EXHAUSTED
         * quote -- on `\E` or true end -- before ever handing control back
         * here), so quantifier-scanning for THIS atom stops, exactly as
         * it does for a genuinely non-quantifier byte (the pre-existing
         * `else break` below) -- the byte is picked up as its OWN literal
         * atom by p_cat's next iteration (p_atom's in_quote dispatch).
         *
         * WHAT THIS DOES NOT CHANGE: an EMPTY `\Q\E` never sets
         * `cx->in_quote` at all (xskip's own boundary transparency
         * dissolves it before this loop ever runs), so `a\Q\E*` still
         * lets `*` reach back to `a` exactly as measured (ONE bytecode
         * node in libpcre2, not two) -- this guard cannot fire for that
         * case because `cx->in_quote` is false throughout it. And a
         * quantifier immediately after a quote CLOSES correctly:
         * `\Qab\E*` reads `a` (in_quote true, guard fires, `b` becomes
         * its own atom next), reads `b`, and THIS loop's own `xskip`
         * call for `b`'s quantifier check is what closes the quote on the
         * `\E` it finds there (xskip's in_quote branch) -- in_quote reads
         * false by the time this guard is reached for `b`, so `*` is
         * read as a real quantifier on `b`, matching libpcre2. */
        if (cx->in_quote) break;
        int c = peekc(cx);
        int rmin, rmax;

        if (c == '*')       { rmin = 0; rmax = -1; }
        else if (c == '+')  { rmin = 1; rmax = -1; }
        else if (c == '?')  { rmin = 0; rmax = 1;  }
        else if (c == '{')  {
            if (!try_quant(cx, &rmin, &rmax)) break; /* literal '{' follows as next atom */
            goto have;
        }
        else break;

        cx->pos++;
have:
        if (quantified)
            pcrec_ctx_fail(cx, cx->pos - 1, "multiple quantifiers on the same item");
        /* PCRE2 error 109 (S-M1 for the anchors; R20/SPEC-1 for
         * `not_repeatable`, which a bare option run sets — see the flag's
         * definition in internal.h for why the node KIND cannot carry it).
         * `cx->pos - 1` is the blame position and it is pcrec's own
         * convention agreeing with PCRE2's, measured cell for cell: the
         * quantifier byte for `*`/`+`/`?` (the `cx->pos++` above ran), the
         * closing `}` for a brace form (the `goto have` skipped it and
         * try_quant left the cursor past the brace). */
        if (pcrec_is_bare_anchor(a) || a->not_repeatable)
            pcrec_ctx_fail(cx, cx->pos - 1, "quantifier does not follow a repeatable item");
        quantified = true;

        Ast *r = node(cx, A_REP);
        r->l = a;
        r->u.rep.rmin = rmin;
        /* K275: PCRE2 turns an unlimited maximum on an assertion into minimum
         * + 1 (pcre2pattern, "Assertions": `+` is `{1,2}`), so a later pass can
         * read what an earlier one captured. Every spelling, greed and
         * possessiveness; a group around the assertion is not one. */
        r->u.rep.rmax = a->look_item && rmax < 0 ? rmin + 1 : rmax;
        r->u.rep.at = cx->pos - 1;
        r->u.rep.at_known = true;
        /* `(?U)` inverts the DEFAULT greed and a trailing `?` then inverts
         * whichever default is in force — measured both directions
         * (probe_mod05.c: `(?U)a+` lazy [0,1), `(?U)a+?` greedy [0,3)). */
        r->u.rep.greedy = !cx->mods->ungreedy;
        xskip(cx);   /* the lazy marker binds across skips too: (?x)a + ? */
        if (peekc(cx) == '?')      { r->u.rep.greedy = cx->mods->ungreedy; cx->pos++; }
        else if (peekc(cx) == '+') {
            /* [M6.4.2] THE POSSESSIVE SUFFIX, and it is a DESUGARING rather
             * than a flag: `X q+` is `(?>X q)`, which is PCRE2's own
             * definition of the construct and is MEASURED to hold over bodies
             * whose iteration can end in two places (18 pairs / 47 cells / 28
             * of them non-unique-body / 0 disagreeing —
             * atomic_groups_measurements/out/atomic_semantics.txt). The first
             * version of that measurement used only bodies with a unique
             * iteration and could not have refuted the claim; this comment
             * names the corrected one deliberately.
             *
             * IT DOES NOT WRITE `r->u.rep.possessive`. That field is possessify's
             * OPTIMISATION mark, deniable by `--harness=no-possessify` and CLEARED by
             * revdet's copy constructor (`src/opt/revdet.c:226`), so storing a
             * LANGUAGE FEATURE there would make an optimisation flag a
             * miscompiler and let a copy delete the feature. Sabotage rows S92
             * and S93. Design §3.2 RULE 2.
             *
             * THE ROW IS THE SOURCE OF THE STAMP. `c` is the quantifier's own
             * selector byte, which is exactly the RK_QUANTSUFFIX row's `sel` —
             * so the `engines` mask and the `why` text SR-8 reports both come
             * from the registry rather than from a literal here. Note this is
             * NOT a base-path lookup: it runs only after a `+` suffix has
             * actually been seen, so registry.c's stated reason for exempting
             * this construct from the doorways (a lookup on every quantifier)
             * is preserved exactly. */
            const RegRow *rw = pcrec_atomic_suffix_row(c);
            if (!rw)
                pcrec_ctx_fail(cx, cx->pos,
                         "internal error: no registry row for the possessive "
                         "quantifier suffix");
            if (!pcrec_feature_enabled(cx->enabled_features, rw->feature))
                pcrec_ctx_fail(cx, cx->pos,
                         "possessive quantifier requires module '%s'",
                         rw->module);
            /* K122: a possessive quantifier is GREEDY whatever `(?U)` says —
             * `(?U)a*+` is `(?>a*)`, never `(?>a*?)` (libpcre2 10.46:
             * `(?U)a*+` on "aaa" [0,3), `(?U)a{2,3}+` [0,3)). */
            r->u.rep.greedy = true;
            size_t plus = cx->pos;
            cx->pos++;                       /* the `+` */
            Ast *at_ = node(cx, A_ATOMIC);
            at_->l = r;
            pcrec_ast_stamp(at_, rw, plus);
            /* `a` becomes the ATOMIC wrapper, so a second quantifier after it
             * re-enters this loop's `quantified` guard and `a*++` refuses with
             * "multiple quantifiers on the same item" — still a clean tier-2
             * refusal, and a CHANGE from the pre-module message that
             * tests/reject/ pins by name (design §6.3). */
            a = at_;
            continue;
        }
        a = r;
    }
    return a;
}

/* [M4-QUOTING] quote-aware: while a REAL quoted byte is pending, the cat
 * never ends here, no matter what that byte's own value is (measured:
 * `(a\Qb)c\E)` swallows the inner `)` as a literal member and only the
 * OUTER, unquoted `)` closes the group — `\Q...\E` reads past `)`, `|`,
 * `(`, `[` and `]` alike, ignoring pattern structure entirely until `\E`
 * or true end). This is the ONE place that closes a quote which has run
 * out of pattern with no `\E` (the unterminated case, `\Qabc` alone
 * compiling like `\Qabc\E`): xskip's own close-on-\E only fires when `\E`
 * is actually there, so the true-end half has to live here, where
 * "nothing left, stop asking p_rep for another atom" is already the
 * question being asked. Closing (either way) falls through to the
 * ordinary check below, re-read at the NEW position, so a cat that ends
 * exactly where a quote closes is detected in the same call rather than
 * needing a second one. */
static bool cat_ends(Ctx *cx)
{
    if (cx->in_quote) {
        if (peekc(cx) == '\\' && peekc2(cx) == 'E') {
            cx->pos += 2;
            cx->in_quote = false;
        } else if (peekc(cx) < 0) {
            cx->in_quote = false;
        } else {
            return false;
        }
    }
    int c = peekc(cx);
    return c < 0 || c == '|' || c == ')' || (c == '&' && pcrec_bool_on(cx));
}

/* True for an A_EMPTY that carries nothing: no registry stamp (D67), so
 * deleting it from a concatenation deletes no engine fact and no offset. */
static bool empty_carries_nothing(const Ast *a)
{
    return a->k == A_EMPTY && !a->reg;
}

/* Parses a top-level concatenation branch: skips leading whitespace/comments,
 * then chains p_rep results left-to-right into an A_CAT spine until cat_ends
 * (a top-level `|`, `)`, or end -- quote-aware, since a real quoted byte never
 * ends a cat regardless of its own value). An empty branch (`()`,`(?:|a)`)
 * returns A_EMPTY.
 *
 * [FLAG-SPELL] An element that is an empty carrying nothing is DROPPED from
 * the spine, so a parsed concatenation never holds one: `(?i)abc` builds the
 * tree `(?i:abc)` builds, and `a(?:)b` the tree `ab` builds. One rule for
 * every producer of such an empty (a bare option run, `(*UTF)`, an empty
 * group, a group whose body is one), applied after p_rep, so a quantifier
 * has already been checked against the element (`a(?i)*` stays error 109).
 * A branch made only of such empties keeps its first one, repeatable if any
 * of them was: `(?i)(?:)` holds a written empty text, not an option run alone
 * (`p_and` asks). Captures, calls, verbs and assertions are other kinds and
 * are never dropped. */
static Ast *p_cat(Ctx *cx)
{
    xskip(cx);   /* leading ws/comments in this branch ((?x) ^ a, ( a )) */
    if (cat_ends(cx)) return node(cx, A_EMPTY);
    Ast *a = p_rep(cx);
    while (!cat_ends(cx)) {
        Ast *b = p_rep(cx);
        if (empty_carries_nothing(b)) {
            if (empty_carries_nothing(a)) a->not_repeatable &= b->not_repeatable;
            continue;
        }
        if (empty_carries_nothing(a)) { a = b; continue; }
        Ast *cat = node(cx, A_CAT);
        cat->l = a;
        cat->r = b;
        a = cat;
    }
    return a;
}

/* [CHECKERS] U7b one alternative with module `bool-ops` on: operands joined by
 * `&`, each a concatenation with an optional `~` in front that covers all of
 * it. Without the module, or without either operator, it is `p_cat`'s tree.
 *
 * AN EMPTY OPERAND IS REFUSED, and so is one holding nothing but inline flags:
 * `a&` could mean "and empty" or a mistake, and refusing keeps both open
 * (span_row.md, "What it means"). Row 2's two comparisons are made here, at
 * the start of the first operand and at each `&`, and only recorded: whether
 * an `&` follows, and whether row 1 applies first, is not known yet. */
static Ast *p_and(Ctx *cx)
{
    if (!pcrec_bool_on(cx)) return p_cat(cx);
    BoolChain ch = { .amp = (size_t)-1, .flag_at = (size_t)-1 };
    if (pcrec_bool_flags_moved(cx)) ch.flag_at = cx->pos;
    size_t at = (size_t)-1;          /* the `&` before this operand */
    for (;;) {
        xskip(cx);
        const size_t start = cx->pos;
        const bool neg = !cx->in_quote && peekc(cx) == '~';
        if (neg) { cx->pos++; xskip(cx); }
        const bool none = cat_ends(cx);
        Ast *b = p_cat(cx);
        const bool more = peekc(cx) == '&';
        if (!ch.n && !neg && !more) return b;
        if (none || (empty_carries_nothing(b) && b->not_repeatable))
            pcrec_span_refuse(cx, cx->code_def, start, neg ? "'~'" : "'&'",
                              " has an empty operand; write (?:) for the empty text");
        pcrec_bool_add(cx, &ch, b, neg, at != (size_t)-1 ? at : start);
        if (!more) return pcrec_bool_node(cx, &ch);
        at = cx->pos;
        if (ch.amp == (size_t)-1) ch.amp = at;
        if (ch.flag_at == (size_t)-1 && pcrec_bool_flags_moved(cx)) ch.flag_at = at;
        cx->pos++;
    }
}

/* PARSE-1. `p_alt` always knew its top-level branch count and threw it away;
 * `info` is how a caller reads it. Pass NULL when you do not care.
 *
 * THE COUNT IS COMPUTED BY THE LOOP THAT DRIVES THE PARSE, which is the whole
 * reason this beats recovering it from the AST afterwards: it cannot disagree
 * with what was actually parsed. `p_cat` returns only when it is at a
 * top-level `|`, `)` or end, and `p_class`/`esc_atom` have already consumed
 * their own delimited content — so a `|` inside `[a|b]`, an escaped `a\|b` or
 * one inside a group can never reach this loop and be miscounted. Probed:
 * `[a|b]|c`, `a\|b|c`, `(?:[a|b])|c`, `()`, `(a|b)*|c` all agree.
 *
 * `\Q...\E` and `(?#...)` are siblings of this loop rather than children —
 * whatever implements modules `quoting`/`comments` never calls p_alt — so they
 * cannot perturb the count either. */
static Ast *p_alt_info(Ctx *cx, AltInfo *info)
{
    AltInfo mine = { 1, SIZE_MAX };
    Ast *a = p_and(cx);
    while (peekc(cx) == '|') {
        mine.last_bar = cx->pos;
        cx->pos++;
        mine.nbr++;
        Ast *b = p_and(cx);
        Ast *alt = node(cx, A_ALT);
        alt->l = a;
        alt->r = b;
        alt->u.alt.at = mine.last_bar;
        alt->u.alt.at_known = true;
        a = alt;
    }
    if (info) *info = mine;
    return a;
}

/* p_alt_info with no caller interest in the branch count. */
static Ast *p_alt(Ctx *cx)
{
    return p_alt_info(cx, NULL);
}

/* pcrec_parse_info with no caller interest in the top-level alternation info. */
Ast *pcrec_parse(Ctx *cx)
{
    return pcrec_parse_info(cx, NULL);
}

/* PARSE-1. The same parse, reporting what `p_alt` learned about the pattern's
 * TOP-LEVEL alternation.
 *
 * THIS EXISTS TO BE CHECKED, and that is not a side benefit. Under
 * candidate B the AST is deliberately unchanged, so no output-shaped test can
 * observe whether the count is right — measured: `(a|b)|c`, `((a|b)|c)|d`,
 * `(a)|b`, `a|(b|c)` and `(a|a)|a` are all byte-identical to their flat forms
 * on the UNMODIFIED tree, so a codegen check asserting that identity is passed
 * by a build containing none of PARSE-1 at all. The count and the emitted C are
 * on orthogonal axes.
 *
 * So the count needs its own instrument, and this is the seam it needs:
 * tests/parse/branch_count_check.c links libpcrec.a, calls this directly the
 * way tests/registry/registry_check.c calls the registry, and compares against
 * an INDEPENDENTLY WRITTEN reference counter — which is in turn validated
 * against libpcre2's own error 127 / error 154 thresholds. pcrec's parser and
 * the reference are different languages, different authors and different
 * algorithms, which is what makes it a control rather than a self-join. */
/* PARSE-1. THE MODULE CALLBACK ITSELF — parse a NESTED BODY and stop.
 *
 * This is the linkage D28/D29/D30 promise ("the semantic port recurses into
 * `p_alt`") and it is the one thing the first cut of PARSE-1 forgot: `p_alt`
 * and `p_alt_info` are `static` to this file, so ext.c could not call either,
 * and `pcrec_parse_info` is the WRONG entry point for a body because it
 * requires end-of-pattern and ctx_fails on `)` with "unmatched closing
 * parenthesis". A module handed that function would fail on every nested body
 * it was given.
 *
 * The contract, which is deliberately NOT `pcrec_parse_info`'s:
 *   on entry  cx->pos is the first byte of the body
 *   on return cx->pos is at the body's TERMINATOR — the `)` or end of pattern —
 *             and the terminator is NOT consumed
 *   the CALLER consumes its own `)` and raises its own diagnostic for a missing
 *   one, because it alone knows which construct is unterminated
 *
 * That last clause is about OWNERSHIP, not wording: the CALLER decides
 * whether its own construct is unterminated, because it alone knows which
 * one it is. The message itself is shared rather than different — every
 * parenthesized-construct doorway raises the identical
 * PCREC_MISSING_CLOSE_PAREN_MSG (internal.h, beside REFUSE), measured at
 * the 2026-09-17 code review (L3-F5): seven modules spelled it out by hand,
 * byte for byte. That is fine and is not the D24 two-homes shape — D24 is
 * about who ATTRIBUTES a construct to a module, and every one of these
 * raises its OWN refusal at its OWN offset; they just happen to agree on
 * what to say. */
/* The state `pcrec_parse_mods_init` seeds: the API's options, every other flag
 * off. Asked again by module `bool-ops`, for "does a flag differ from the
 * pattern's start". */
ParseMods pcrec_parse_mods_default(const Ctx *cx)
{
    return (ParseMods){ .caseless = cx->opt &&
                                    pcrec_opt_has(cx->opt, PCREC_CASELESS),
                        .ucp = cx->opt && pcrec_opt_has(cx->opt, PCREC_UCP) };
}

/* [M6.2 wave A] SEED THE SCOPED PARSE STATE (§8.6). This replaces the two
 * `cx.mods = (ModState){...}` assignments src/core/compile.c used to make: the
 * state is now behind an incomplete type, so the only code that CAN build one
 * is code that includes src/parse/parse_mods.h, which is exactly the code that
 * is allowed to read it.
 *
 * `opt` is the SEED, not the state — compile.c's own long-standing comment,
 * and the whole reason this is not just a `const pcrec_options *` read at each
 * use site. The other fields seed to the hardwired defaults, which are the
 * same constants `(?^)` resets to (mod_modifiers.c).
 *
 * IDEMPOTENT, and deliberately so: `--explain`/`--probe-ask` build a bare Ctx
 * and call a doorway directly (syntax_dump.c), and a doorway can reach module
 * `modifiers`' producing port, which writes this state. Every entry that can
 * reach a parser or a port calls this; calling it twice on one Ctx re-seeds a
 * state nothing has read yet, which is what those query surfaces want. */
void pcrec_parse_mods_init(Ctx *cx)
{
    ParseMods *m = pcrec_arena_alloc(&cx->arena, sizeof *m);
    *m = pcrec_parse_mods_default(cx);
    cx->mods = m;
    /* [UCP] `--ucp` asks for module `ucp`'s semantics, so it is refused by
     * the module's name when the module is not enabled — `(*UCP)`'s own gate,
     * reached from the CLI spelling. Under `-e utf8` the encoding implies it. */
    if (m->ucp && !pcrec_feature_enabled(cx->enabled_features, FEAT_UCP))
        pcrec_ctx_fail(cx, 0, "--ucp requires module 'ucp'");
}

/* [CHECKERS] r163 R-2 THE SUB-PARSE SWAP, one spelling for `\Z`'s definition
 * (src/parse/definitions.c) and an `.rxt` definition (rxt_compose.c): the
 * saved context is an arena record on `Ctx.psave`, so a jump that skips
 * `pcrec_parse_sub_leave` is undone by the recovery frame's `parse-context`
 * row (src/core/frame.c) and nothing points into a dead stack frame (the
 * sub-parse's options live in the record). */
void pcrec_parse_sub_enter(Ctx *cx, const char *pat, uint64_t flags)
{
    ParseSave *s = pcrec_arena_alloc(&cx->arena, sizeof *s);
    *s = (ParseSave){
        .outer = cx->psave, .pat = cx->pat, .patlen = cx->patlen, .pos = cx->pos,
        .optrun_end = cx->optrun_end, .depth = cx->depth, .lb_open = cx->lb_open,
        .in_quote = cx->in_quote, .ncap = cx->ncap,
        .enabled_features = cx->enabled_features, .mods = cx->mods, .opt = cx->opt,
        .named_groups = cx->named_groups, .n_named_groups = cx->n_named_groups,
        .group_names = cx->group_names,
        .pending_refs = cx->pending_refs, .n_pending_refs = cx->n_pending_refs,
        .code_def = cx->code_def, .subopt = *cx->opt,
    };
    s->subopt.flags = flags;
    cx->psave = s;
    cx->pat = pat;
    cx->patlen = strlen(pat);
    cx->pos = 0;
    cx->depth = 0;
    cx->in_quote = false;
    cx->opt = &s->subopt;
}

void pcrec_parse_sub_leave(Ctx *cx)
{
    ParseSave *s = cx->psave;
    if (!s)
        pcrec_ctx_fail(cx, 0, "internal error: a sub-parse left with none open");
    pcrec_parse_ctx_restore(cx, s);
    cx->psave = s->outer;
}

/* The group-body entry point: p_alt_info directly, with no trailing-garbage
 * check (the caller owns finding and consuming the closing delimiter). */
Ast *pcrec_parse_body(Ctx *cx, AltInfo *info)
{
    return p_alt_info(cx, info);
}

/* The one parse entry point: p_alt_info to end of pattern, refusing trailing
 * garbage (an unmatched `)` or any other leftover byte), then resolves every
 * deferred backreference (module backrefs' own §5.3 rule) now that the
 * whole-pattern group count and every name declaration are known. Every caller
 * of pcrec_parse inherits this ONE definition of "group k exists". */
Ast *pcrec_parse_info(Ctx *cx, AltInfo *info)
{
    Ast *a = p_alt_info(cx, info);
    if (!at_end(cx)) {
        if (peekc(cx) == ')')
            pcrec_ctx_fail(cx, cx->pos, "unmatched closing parenthesis");
        pcrec_ctx_fail(cx, cx->pos, "unexpected character in pattern");
    }
    /* [CHECKERS] U7b first, so that no later pass meets a chain without a left
     * operand (mod_boolops.c). */
    pcrec_bool_finish(cx, a);
    /* [M6.5.2] §5.3's DEFERRED RESOLUTION, at the one place that has the
     * whole-pattern count and every name declaration in hand. It is a no-op —
     * one NULL test — for every pattern with no backreference, and this is the
     * ONLY parse entry point, so `--count-groups`, `--explain` and the
     * built-status probe all inherit one definition of "group k exists"
     * instead of each acquiring their own. */
    a = pcrec_bref_resolve(cx, a);
    /* [VAR] the same position, one module over: assign every `A_VAR` its
     * internal slot and fill `Ctx.var_names`, at the one place that has seen
     * every reference (including the ones nested inside another reference's
     * operator WORD) and before any rewriting pass. A var-free pattern pays
     * one tree walk that interns nothing. */
    pcrec_vars_resolve(cx, a);
    return a;
}
