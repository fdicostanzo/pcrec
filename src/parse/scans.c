/* Extent scans — the ALWAYS-LIVE half of recognition (design §12: recognisers
 * and extent scans never gate), in their own translation unit ON PURPOSE.
 *
 * THE ISOLATION CONTRACT (MOD-0.1 slice 9; spec check01's nm rule): an extent
 * scan decides WHERE a construct ends and WHETHER its shape is present, and
 * that answer must be the same whatever the enabled feature set says — a
 * disabled module's construct is still ITS construct, refused by name, never
 * re-lexed as something else. The mechanical form of that promise is that
 * this object file never links the enabled-set symbol: `nm` shows
 * `pcrec_feature_enabled` in ext.o's undefined list (the gate lives at the
 * seam) and in nobody's here. The scan functions carry `extent_scan` in
 * their names because the check DISCOVERS its population by that convention
 * rather than trusting a hand list.
 *
 * The scans are byte-moves from ext.c (MOD-0.1 slice 9), not rewrites; their
 * load-bearing comments moved with them. Signatures are pure (pat, patlen)
 * on purpose: an extent scan needs no Ctx and must not grow one. */

#include <string.h>

#include "core/internal.h"

/* The K4 three-rule delimiter-pair scan, shared by the doorway and the
 * pair-opens predicate below because two copies of this scan is exactly the
 * duplication SR-2 removed. Returns true with *close_at set when the pair
 * really closes; false when it cannot (an unescaped `]` ends the class, a
 * nested `[<delim>` opener wins — behaviourally identical outcomes, measured
 * byte-identical over 1,239,480 patterns and a 172,246-pattern
 * verdict+message+offset dump, R9/C2 — or the pattern just ends).
 *
 * PCRE2's rule has THREE parts and they must land TOGETHER, which is not a
 * style preference — adding the `]` rule without the escape rule flips
 * `[a[.b\].]` from a correct rejection into an over-acceptance, because the
 * `]` that ends the scan is one the backslash was hiding:
 *
 *   1. an unescaped `]` ends the class, so the pair can no longer close
 *   2. a `[` followed by the SAME delimiter is a NESTED opener and WINS —
 *      PCRE2 abandons the outer one and recognises the inner (recognising
 *      the inner happens later, when p_class reaches that `[` and enters
 *      doorway 4b again)
 *   3. `\]` and `\\` are skipped as a UNIT. A backslash escapes a `]` or
 *      another backslash and NOTHING ELSE. Generalised twice — "skip any
 *      `\X`", then "suppress only a class-ending `]`" — and PC-3's generated
 *      sweep refuted both within minutes. Four measured patterns pin it, and
 *      no weaker rule gets all four:
 *
 *        [[.\.]]      REJECT  `\.` is NOT a unit, so `.]` closes the pair
 *        [[.a\\]x.]   accept  `\\` IS a unit, so the `]` is unescaped and
 *                             ends the class before `.]` is reached
 *        [a[.b\].]    REJECT  `\]` IS a unit, so that `]` does not end
 *                             the class and `.]` closes the pair
 *        [[.b].]      accept  a bare `]` ends the class
 *
 * THE ORDER OF THE CLOSE CHECK AGAINST RULE 1 IS ARBITRARY: the predicates
 * are disjoint whenever the delimiter is not `]`, and registry_check.c
 * forbids a `]` selector. A critic moved the close block after rule 1 and
 * got byte-identical results over the same 1,239,480 patterns (R9/C2-1).
 * Keep the order — it reads well — but do not believe it is load-bearing.
 *
 * The `i < patlen` bound is not load-bearing either: every body inside reads
 * `pat[i + 1]` only after its own `i + 1 < patlen` test (R9/C2). */
bool pcrec_class_delim_extent_scan(const char *pat, size_t patlen, int c2,
                                   size_t from, size_t *close_at)
{
    for (size_t i = from; i < patlen; i++) {
        char ch = pat[i];
        if (ch == '\\' && i + 1 < patlen &&
            (pat[i + 1] == ']' || pat[i + 1] == '\\')) {
            i++;                                            /* rule 3 */
            continue;
        }
        if (ch == (char)c2 && i + 1 < patlen && pat[i + 1] == ']') {
            *close_at = i;                                  /* the closer */
            return true;
        }
        if (ch == '[' && i + 1 < patlen && pat[i + 1] == (char)c2)
            return false;                                   /* rule 2 */
        if (ch == ']') return false;                        /* rule 1 */
    }
    return false;
}

/* Does a delimiter-pair construct actually OPEN at `from`, with `c2` as its
 * delimiter? K4's scan as a PREDICATE, so that a caller which is not the
 * doorway can ask the question without triggering a diagnostic.
 *
 * It exists for range endpoints (R9/SPEC-FA). PCRE2 refuses a range whose
 * endpoint is one of these constructs — `[0-[:digit:]]` is error 150,
 * "invalid range in character class" — and pcrec was reading the `[` as an
 * ordinary literal member and EMITTING A MATCHER. Measured against libpcre2
 * 10.46, and the boundary is exactly this scan rather than "the byte is `[`":
 *
 *   [0-[a]         compiles   `[a` opens nothing
 *   [0-[:]         compiles   `[:` with no `:]` after it opens nothing
 *   [0-[:digit]    compiles   same — the pair never closes
 *   [0-[:digit:]]  err 150    the pair closes, so a construct is the endpoint
 *   [0-[.a.]       err 150    ...even when the CLASS itself never closes
 *   [0-[:foo:]]    err 150    position beats name validity; not "unknown name"
 *
 * The registry lookup asks the tail-less question explicitly (NULL/0): no
 * class-bracket row carries a tail, and a future tailed row must not change
 * this scan's meaning by accident. R14 struck this predicate from D33's
 * deletion list — it survives as the endpoint rule's (bracket, high)
 * deviating cell. */
bool pcrec_ext_class_pair_opens(Ctx *cx, int c2, size_t from)
{
    const RegRow *r = pcrec_registry_find(RK_CLASSBRACKET, c2, NULL, 0);
    if (!r || !(r->flags & RF_CLASS_DELIM)) return false;
    size_t close_at;
    return pcrec_class_delim_extent_scan(cx->pat, cx->patlen, c2, from,
                                         &close_at);
}

/* A verb NAME's extent: it runs to the first of `)`, `:`, `=` or the end of
 * the pattern, and nothing else terminates it — `(*NO_JIT )` is not `NO_JIT`
 * with a trailing space, it is the name `NO_JIT ` and PCRE2 rejects it.
 * Returns the index of the terminator (== patlen when the pattern ends
 * first); the caller derives the name's length and reads the FORM. */
size_t pcrec_verb_name_extent_scan(const char *pat, size_t patlen,
                                   size_t nstart)
{
    size_t i = nstart;
    while (i < patlen && pat[i] != ')' && pat[i] != ':' && pat[i] != '=') i++;
    return i;
}

/* THE BRACE-QUANTIFIER SHAPE (MOD-0.3f, R16 engine critic's finding) — pure
 * over (at, avail), `at` pointing AT the `{`. True iff the brace body is a
 * quantifier by pcrec's own try_quant grammar: `{` sp* digits* sp* then
 * either `}` (digits required), or `,` sp* (`}` with min required | digits+
 * sp* `}` — min optional, `{,n}` is `{0,n}` since PCRE2 10.43). sp is space
 * or tab, exactly try_quant's skip_quant_space. SHAPE only — value errors
 * (too big, out of order) are still quantifier-SHAPED, which matches PCRE2's
 * fallback rule at `\N{`: err 104/105 there prove the quantifier parser
 * claimed the brace (measured 2026-08-12, tests/probes/probe_nbrace.c).
 *
 * ONE HOME, TWO LOAD-BEARING CALLERS, on purpose: try_quant's entry
 * pre-test (so the base tier exercises this scan on every brace it accepts
 * or declines — the corpus, the brace reject pins and the fuzzer all break
 * loudly if the shape drifts from try_quant's decisions) and the `\N{`
 * row's recogniser (which must DECLINE on quantifier-shaped bodies so bare
 * `\N` wins the arbitration and try_quant consumes the brace). A private
 * copy in either caller would be the D24 two-homes drift with K8's
 * whitespace rule waiting inside it. */
bool pcrec_brace_quant_shape(const char *at, size_t avail)
{
    size_t i = 0;
    if (i >= avail || at[i] != '{') return false;
    i++;
    while (i < avail && (at[i] == ' ' || at[i] == '\t')) i++;
    size_t mdig = 0;
    while (i < avail && at[i] >= '0' && at[i] <= '9') { i++; mdig++; }
    while (i < avail && (at[i] == ' ' || at[i] == '\t')) i++;
    if (i < avail && at[i] == '}') return mdig > 0;
    if (i >= avail || at[i] != ',') return false;
    i++;
    while (i < avail && (at[i] == ' ' || at[i] == '\t')) i++;
    if (i < avail && at[i] == '}') return mdig > 0;   /* {m,} needs m */
    size_t ndig = 0;
    while (i < avail && at[i] >= '0' && at[i] <= '9') { i++; ndig++; }
    while (i < avail && (at[i] == ' ' || at[i] == '\t')) i++;
    return ndig > 0 && i < avail && at[i] == '}';     /* {,n} == {0,n} */
}

/* [INLINE-C] 1b THE `(?C` SHAPE — pure over (at, avail), `at` pointing at the
 * byte AFTER the `C`. True iff the text is one of PCRE2's three well-formed
 * callout spellings, each closed by `)`: nothing (`(?C)`, number 0), a
 * decimal number 0..255 (leading zeros allowed: `(?C01)` is 1), or a string
 * opened by one of PCRE2's delimiters `` ` ' " ^ % # $ { `` and closed by the
 * same byte (`}` for `{`), a doubled closing delimiter being one literal
 * byte. Measured against libpcre2 10.46 (inline_c.md §2.3, and the 1b lane's
 * probe): `(?C256)` 138, `(?Cx)`/`(?C!x!)`/`(?C 1)`/`(?C-1)` 182, `(?C1x)`/
 * `(?C"a"x)` 139, `(?C"a` 181, `(?C` 114 — every one of them is NOT this
 * shape, which is what lets the registry's malformed row answer the exact
 * complement (D17: a malformed `(?C` is not a callout, in any module state).
 *
 * ONE HOME, TWO CALLERS: the two `(?C` rows' recognisers, and module
 * `callouts`' port, which reads `out` for the parts. */
bool pcrec_callout_extent_scan(const char *at, size_t avail, PcrecCoScan *out)
{
    PcrecCoScan s = { false, 0, 0, 0, 0, 0 };
    size_t i = 0;
    if (!at || avail == 0) return false;
    if (at[0] == ')') {
        s.end = 1;
    } else if (at[0] >= '0' && at[0] <= '9') {
        while (i < avail && at[i] >= '0' && at[i] <= '9') {
            s.num = s.num * 10 + (at[i] - '0');
            if (s.num > 255) return false;
            i++;
        }
        if (i >= avail || at[i] != ')') return false;
        s.end = i + 1;
    } else {
        static const char delims[] = "`'\"^%#${";
        if (!memchr(delims, at[0], sizeof delims - 1)) return false;
        s.string = true;
        s.close = at[0] == '{' ? '}' : at[0];
        s.str = 1;
        for (i = 1;; i++) {
            if (i >= avail) return false;
            if (at[i] != s.close) continue;
            if (i + 1 < avail && at[i + 1] == s.close) { i++; continue; }
            break;
        }
        s.rawlen = i - 1;
        if (i + 1 >= avail || at[i + 1] != ')') return false;
        s.end = i + 2;
    }
    if (out) *out = s;
    return true;
}

/* [INLINE-C] stage 2 THE `(?C` STRING DECODE (§2.3; review
 * 2026-10-27-r1-ic2 F33), pure: copies the `n` bytes at `raw` (string text as
 * written, from `PcrecCoScan`) into `dst` (room for n + 1) with each doubled
 * `close` written once, NUL-terminates it and returns the decoded length.
 * `*exact` (may be NULL) is true when no byte was undoubled, i.e. every
 * decoded byte is the pattern byte at the same offset. One home for both
 * `(?C` string ports (module `callouts`' binding text, module `code-<lang>`'s
 * segment). */
size_t pcrec_callout_string_decode(const char *raw, size_t n, char close,
                                   char *dst, bool *exact)
{
    size_t k = 0;
    bool ex = true;
    for (size_t i = 0; i < n; i++) {
        dst[k++] = raw[i];
        if (raw[i] == close) { i++; ex = false; }
    }
    dst[k] = 0;
    if (exact) *exact = ex;
    return k;
}

/* [INLINE-C] 1b the two `(?C` rows' recognisers: module `callouts`' row
 * answers for the well-formed shape, the malformed row for its exact
 * complement, so exactly one of them answers for any text and the doorway's
 * arbitration never ties. `at == NULL` is NO TEXT, which is what the group
 * doorway offers a pattern that ENDS at `(?C`: a truncated `(?C` is not a
 * callout, so the malformed row answers it, in every module state (no
 * "requires module" for a text no module makes valid; pattern_language.md
 * §7.11¶3). */
bool pcrec_callout_recognise(const char *at, size_t avail, const char *tail)
{
    (void)tail;
    return at && pcrec_callout_extent_scan(at, avail, NULL);
}

bool pcrec_callout_malformed_recognise(const char *at, size_t avail,
                                       const char *tail)
{
    return !pcrec_callout_recognise(at, avail, tail);
}

/* ---- [INLINE-C] stage 2: embedded code (docs/design/inline_c/inline_c.md §2) ----- */

/* A byte of a language tag or an attribute name (`[a-z0-9_]`). */
static bool code_name_byte(char c)
{
    return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '_';
}

/* The offset of the `:` that ends a code TAG `tag(,attr)*` at the start of
 * `s` (n bytes), or 0 when the text does not begin with exactly that tag
 * followed by a well-shaped attribute list and `:`. An attribute is any
 * non-empty name: WHICH names exist is the port's question (an unknown one
 * is refused by name there), so `c,bogus:` is still code in language `c`.
 * One home for the tag shape, read by the recogniser and the port. */
size_t pcrec_code_tag_extent_scan(const char *s, size_t n, const char *tag)
{
    const size_t tl = strlen(tag);
    if (!s || n <= tl || memcmp(s, tag, tl) != 0) return 0;
    size_t i = tl;
    while (i < n && s[i] == ',') {
        const size_t j = ++i;
        while (i < n && code_name_byte(s[i])) i++;
        if (i == j) return 0;
    }
    return i < n && s[i] == ':' ? i : 0;
}

/* Does the tagged `(?C` string at `at` (the byte after the `C`) carry code
 * in language `tag` (§2.2: the decoded string read first-match, `lang attrs
 * ":"` is code)? The tag bytes are never a PCRE2 delimiter, so the raw
 * string's prefix IS the decoded prefix and no decode is needed here. A
 * string with no `:` after the tag (`(?C"c,consume")`) is a binding named
 * `c`, module `callouts`' (the row this one outranks only on code). */
bool pcrec_code_tagged_recognise(const char *at, size_t avail,
                                 const char *tag)
{
    PcrecCoScan sc;
    if (!at || !pcrec_callout_extent_scan(at, avail, &sc) || !sc.string)
        return false;
    return pcrec_code_tag_extent_scan(at + sc.str, sc.rawlen, tag) != 0;
}
