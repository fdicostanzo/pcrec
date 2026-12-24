/* src/parse/rxt_source.c — [DD-13b.W1.1] the `.rxt` SOURCE parser.
 *
 * THE ONE HEAD PARSER. Design: docs/design/dd13_format/w1_impl.md §1.1's
 * seam ruling and §1.8's output contract; the grammar is
 * docs/design/dd13_format/format_design.md §1.2/§1.3, W1 row of §1.4.
 * Contract: docs/spec/rxt_format.md.
 *
 * WHY THIS FILE EXISTS AT ALL. `--source` must resolve `lib`/`name`/
 * `target`/`config` before it can compile anything, so pcrec needs a
 * reader for the file's HEAD. The tree already has two `.rxt` parsers,
 * both the harness's (tests/harness/run.sh's bash arm chain and
 * tests/harness/verify_rxt.py's `parse_rxt`), and both parse the BODY.
 * The manager's seam ruling keeps it that way: this file owns the HEAD
 * and the whole-file resolution and is the ONLY implementation of it;
 * run.sh gains no head arms and is TOLD the body boundary through
 * `--list-source`'s `line` column. The BODY therefore has three readers
 * on purpose — that duplication is the control C1 compares — and the
 * HEAD has exactly one, which is why §3.1 says plainly that the head has
 * no differential control and names what covers it instead.
 *
 * WHAT W1.1 BUILDS HERE, and what it does not. The head grammar, the
 * body's DIRECTIVE lines, the four W1 head declarations, the three
 * lexical contexts W1 has (head, config body, pattern block), block
 * scalars, `config`'s cascade and its `from` cycle check, and `target`
 * PARSING. It does NOT build: the composer, `target`'s BUILD path,
 * `--emit-composed`, or any `rx_info` change (w1_impl §7.3). A `lib`
 * path is recorded, never opened — [LIB]'s store scan is [LIB]'s.
 *
 * ONE ROW TYPE, NOT FOUR. The note's F2 names `RxtDef`/`RxtTarget`/
 * `RxtConfig` beside `RxtSource`. Every one of them is (kind, name,
 * value, settings, a list) and W1.1 has no consumer that tells them
 * apart — the dump prints them in FILE ORDER, which four arrays cannot
 * express without a fifth structure to interleave them. So there is one
 * `RxtRow` with a kind discriminator, in file order, and typed lookup is
 * a filter over it. That is the general mechanism the house rule asks
 * for rather than four parallel ones (memory
 * `pcrec-general-mechanisms-not-special-cases`); the moment W1.2's
 * target BUILD or W1.3's composer needs a definition-shaped record with
 * fields a row has no place for, it gets one, and D77 says that is when.
 *
 * NO Ctx, SO NO pcrec_ctx_fail. This parser runs BEFORE any compile (the CLI
 * calls it with no pattern in hand), so there is no `Ctx` to longjmp out
 * of and no arena owner to clean up. Errors are returned, not thrown,
 * and every one of them names the FILE, the LINE and the CONSTRUCT
 * (w1_impl §1.3). The arena is this object's own and dies with it.
 */

#include <ctype.h>
#include <errno.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

#include "pcrec.h"
#include "core/internal.h"
#include "core/ksrc.h"
#include "enc/enc.h"
#include "../shared/sha256.h"

/* [LIM-1] (D90, 2026-08-30) THE FOUR CAPS THIS HEAD PARSER HAS ALWAYS HAD
 * (docs/spec/limits.md §3.5) but never NAMED — the survey that built
 * src/core/limits.def found them as bare buffer-size literals
 * (`char name[128]`, an inline `64`) rather than as a table row anywhere.
 * Generated here, the single derivation `pcrec --list-limits` dumps and
 * limits.md §3.5 is checked against — values unchanged: 127-byte identifier
 * caps (a 128-byte buffer, one NUL) and a 64-deep `from` nest. */
#define PCREC_LIMIT_RXT_SOURCE(name, value, unit, kind, override, anchor, desc, default_name) \
    enum { name = (value) };
#include "core/limits.def"
#undef PCREC_LIMIT_RXT_SOURCE

/* ---------------------------------------------------------------- lexer */

/* A line's first whitespace-delimited token IS its kind (format_design
 * §1.2). `frames-buffer=` is the one kind whose spelling runs into its
 * value with no space, so the token ends at '=' as well as at space —
 * exactly how run.sh's own `^frames-buffer=(.*)$` arm reads it. */
static size_t tok_len(const char *s)
{
    size_t i = 0;
    while (s[i] && !isspace((unsigned char)s[i]) && s[i] != '=') i++;
    /* keep the '=' as part of the token for the one kind that has it, so
     * "frames-buffer" and "frames-buffer=" are not two spellings of one
     * thing in the vocabulary tables below. */
    if (s[i] == '=') i++;
    return i;
}

/* True iff the token at the front of `s` (per tok_len) spells `want` exactly. */
static int tok_is(const char *s, const char *want)
{
    size_t n = tok_len(s);
    return strlen(want) == n && !strncmp(s, want, n);
}

/* Advances past spaces/tabs. */
static const char *skip_ws(const char *s)
{
    while (*s == ' ' || *s == '\t') s++;
    return s;
}

/* the value of a `<kind> <value>` line: everything after the kind token
 * and the whitespace behind it. REST-OF-LINE, so trailing bytes are KEPT
 * — `pattern` and `description` are both rest-of-line productions
 * (format_design §1.3), and a pattern's trailing space is data. */
static const char *line_value(const char *line)
{
    return skip_ws(line + tok_len(line));
}

/* ---------------------------------------------- THE STRUCTURE LAYER
 *
 * [DD-13b.W23.1] THE THREE FLAT KEYWORD TABLES ARE GONE. Until this step
 * the format's rules lived HERE, in control flow: `head_vocab`,
 * `config_vocab` and `block_vocab` said which token was legal where, and a
 * chain of `tok_is()` arms below remembered each kind's own cardinality,
 * its own continuation rule and its own idea of what might be indented
 * under it. The ruling (format_design §2.25, Frank's consequence 3) is that
 * those rules are DECLARED and VALIDATED, so the tables are now
 * `src/parse/rxt_schema.def` and this file WALKS them. Nothing here decides
 * what is legal; it decides what a legal line MEANS.
 *
 * THE LAYER A READER WITH NO KEYWORD TABLE SEES (format_design §1.2.1) is
 * four line classes (S0), one attachment rule (S1), one grouping rule (S2)
 * and one opaque-region rule (S3), parameterized by exactly THREE schema
 * columns — the block-opener set, the `value`+`children` prose PAIR, and
 * `children: tree`, the OPEN SUBTREE. Every one of those is a
 * `--list-schema` query, so a generic reader FETCHES the parameters rather
 * than hard-coding them, and this parser reads them from the same table.
 */

typedef enum { LC_BLANK, LC_WS, LC_COMMENT, LC_CONTENT } RxtLineClass;

/* S0 — THE FOUR LINE CLASSES, and the narrow definitions matter:
 *
 *   BLANK is the EMPTY line and nothing else. It closes attachment.
 *   WHITESPACE-ONLY is INERT — no indent is read off it, it attaches to
 *     nothing and nothing attaches to it, no first token is dispatched. A
 *     reader steps over it. (Inside an S3 region it is BYTES like every
 *     other line there, which is what makes it the format's only paragraph
 *     break.) Writing BLANK as "empty or whitespace-only" would have made
 *     every whitespace-only line close attachments and end prose regions,
 *     which all three legs measurably do not do.
 *   A COMMENT is `#` in COLUMN 1. A `#` anywhere else is data. It closes
 *     attachment exactly as a blank does — one rule a reader can remember,
 *     rather than a carve-out.
 *   Everything else is CONTENT, and its INDENT is its count of leading
 *     SPACES. A leading TAB does not open an indent: the caller refuses it
 *     BY NAME (§1.6.1a narrowing (4), TAKEN — a tab inside a VALUE is
 *     still data).
 */
static RxtLineClass line_class(const char *s, size_t *indent)
{
    if (!*s)       { *indent = 0; return LC_BLANK; }
    if (*s == '#') { *indent = 0; return LC_COMMENT; }
    size_t i = 0;
    while (s[i] == ' ') i++;
    *indent = i;
    const char *q = s + i;
    while (*q == ' ' || *q == '\t') q++;
    if (!*q) return LC_WS;
    return LC_CONTENT;
}

/* ONE FRAME PER OPEN ATTACHMENT LEVEL. S1 already required a stack — a
 * reader must know which enclosing level a lesser indent closes back to,
 * which is the one piece of state this layer has always carried — so the
 * OPEN SUBTREE (parameter 3) costs one BIT per frame and no lookahead.
 *
 * `scope` is the scope of the lines AT this level and `base` is what it was
 * before a group opened here: S2 switches a FILE level to BLOCK at the
 * first `pattern`, and the head boundary is exactly that switch, so the two
 * have to be kept apart or a second `pattern` could not re-open a group.
 * `seen` is the cardinality bookkeeping, one entry per schema row holding
 * the line of that kind's first occurrence AT THIS LEVEL IN THIS GROUP —
 * which is why a new group clears it and a new frame allocates a fresh one. */
typedef struct {
    size_t          indent;
    RxtSchemaScope  scope;
    RxtSchemaScope  base;
    /* [DD-13b.W23.3] the scope this frame was opened FROM. It is the one
     * reserved field name a `required-if`/`forbidden-if` condition may
     * name (`parent == block`), which is how ONE `provenance` record
     * serves two parents instead of being two records that rhyme
     * (format_design §2.14, §2.26 item 10). */
    RxtSchemaScope  parent;
    int             tree;     /* inside an OPEN SUBTREE: no dispatch at all */
    RxtRow         *row;      /* the RxtRow this level's lines write into */
    size_t         *seen;
    /* [DD-13b.W23.3] the VALUE of each kind's first occurrence at this
     * level, parallel to `seen`, because a constraint condition names a
     * SIBLING and siblings arrive in any order — `url` may precede the
     * `source authored` that forbids it. So the conditions are evaluated
     * when the frame CLOSES and never at the line, which is also the only
     * point at which `required` can be answered at all. */
    const char    **val;
    /* [DD-13b.W23.3] `unique-by`'s accumulated key tuples for this level,
     * one entry per row that carries the constraint. Not a `seen` column:
     * `seen` answers "has this KIND appeared" and `unique-by` answers "has
     * this KEY appeared", and a kind whose cardinality is `repeat` has as
     * many keys as it has lines. A key's value is the line that gave it. */
    PcrecNames      ukey;
    /* [DD-13b.W23.4] TWO USES, kept in one pair of fields rather than four
     * because they never both apply to the same frame. For a PROVENANCE or
     * VARIANT frame: `open_line` is the sub-block's OWN opener line (the
     * `provenance`/`variant <testee>` line itself, which `f->row->line` —
     * the OWNING block's line — cannot give); `open_value` is the opener's
     * own scalar (a variant's `testee`, NULL for `provenance`, which takes
     * none). For a TREE frame (an `ext` body): the same two name the
     * OPENER ROW's identity for `#section aux`'s `parent_line` (§2.24's
     * normative fact (a), "the opener line ... IS the block's identity") —
     * `open_line` doubles as this level's own `parent_line` and
     * `open_value` is unused there (`consumer` below carries the value a
     * tree frame needs instead, since it is inherited by every descendant
     * rather than read once at the opener). */
    size_t          open_line;
    const char     *open_value;
    /* [DD-13b.W23.4] TREE-FRAME-ONLY: the `ext` body's own accounting,
     * meaningless (and unset) when `tree` is false. `depth` is this
     * level's distance from the `ext` opener (1 for the opener's direct
     * children); `consumer` is the `ext <consumer>` token, inherited
     * unchanged by every descendant frame so a nested line needs no walk
     * back to its root to report it. */
    size_t          depth;
    const char     *consumer;
    /* [FINDINGS] B0 — DATA-frame-only: the KIND keyword that opened the
     * block (`freq`), which selects the `row` key grammar and the legal
     * `serves` derivations; and the last `row` key read, for the
     * strictly-ascending rule (`have_key` false before the first). */
    const char     *open_kind;
    /* [FINDINGS] B1 — DATA-frame-only: this block's index in
     * `RxtSource.fblocks`, where its `serves` lines and counts are kept.
     * [WINDOW-E1] also on a PROVENANCE frame under a data block: the
     * block its stanza is copied onto when it closes. */
    size_t          fbi;
    /* [FINDINGS] B2 — PROVENANCE-frame-only: when the parent frame is a
     * DATA block, that block's kind and line, so a data block's provenance
     * record names ITS block (the frame's `row` is the bundle's). */
    const char     *data_kind;
    size_t          data_line;
    int             have_key;
    unsigned long   last_key;
    size_t          last_key_line;
    /* [FINDINGS] B0 — BUNDLE-frame-only: every (query, encoding) pair a
     * `serves` line anywhere in this bundle has claimed, with its line, so
     * a second claim is refused naming both (r2 M-B1). Kept on the BUNDLE
     * and not on the block because the rule is about the bundle. */
    const char    **claim_q;
    const char    **claim_e;
    size_t         *claim_line;
    size_t          nclaim, claimcap;
} RxtFrame;

/* ------------------------------------------------------------ the parser */

/* [DD-13b.W23.3] A FILE-DECLARED CLOSED SET (`vocabulary <key> <v…>`,
 * format_design §2.15). It is NOT a second mechanism beside the schema: a
 * `closed` constraint whose selector has no FORMAT-declared members reads
 * its set from here, so "what values may this key take" has one answer from
 * one walk regardless of who declared it. A key with no line here keeps
 * FREE-VOCABULARY behaviour exactly, which is what makes the production
 * purely additive. */
typedef struct {
    const char *members;        /* space-separated, as accumulated */
    size_t      line;
} RxtVocab;

typedef struct {
    const char *path;
    Arena *arena;
    pcrec_error *err;
    int failed;
    RxtVocab   *vocab;          /* in file order */
    size_t      vocabcap;
    PcrecNames  vocab_at;       /* a key (no two alike) -> its index there */
    bool            fragment;    /* read as an `include` fragment */
    /* [FINDINGS] B1: BUFFER MODE (design §8.2, r2 M-S12). Non-NULL `buf`
     * means the text is `buf[0..buflen)` and no file is read — and nothing
     * else may be opened either: a `lib` or `include "…"` line is refused,
     * because a buffer opens nothing. The embedded store is parsed this way. */
    const char     *buf;
    size_t          buflen;
    char           *digest;      /* where the file read's SHA-256 goes */
    const struct RxtAsk *by;     /* the line that names this file, or NULL */
} RxtP;

/* Every diagnostic from this file goes through here, so every one of them
 * carries the FILE and the LINE. `pcrec_error.pos` is a PATTERN offset
 * everywhere else in the tree and there is no pattern here, so it is left
 * 0 and the location lives in the text — a file:line is what a `.rxt`
 * author can act on, and inventing a byte offset into a file for a field
 * whose every other reader means "offset into the pattern" would be a
 * second meaning for one field. */
/* [DD-13b.W23.1] THE DIAGNOSTIC CLASS — WHICH RULE WAS VIOLATED, as a
 * machine-read TAG beside the D26-free wording.
 *
 * WHY A TAG AND NOT A SENTENCE. The three-leg differential compares legs
 * A, B and C on every refusal, and leg B refuses EVERY unrecognised line
 * by catch-all fall-through with one sentence — so a VERDICT-only
 * comparison reads "all three legs refuse" for a rule leg B has never
 * heard of, and the one live check on the `all-readers` column would be
 * satisfiable by accident on a population of one message. The class is
 * what gives the differential a RULE to compare instead of an exit code.
 *
 * D26 IS UNTOUCHED AND THE BOUNDARY IS EXACT: the class is a tag a CHECK
 * reads, the sentence beside it is for a human, and D26 governs wording.
 * The tag's POSITION is stable and its SET is closed; `docs/spec/cli.md`
 * states both as the CLI's output contract, which is where it belongs —
 * a machine-parseable stderr field is the CLI's promise and not the
 * format's grammar.
 *
 * FOUR CLASSES, and each names a LAYER rather than a symptom:
 *   structure-attachment  S0/S1/S2/S3 — where a line attaches, or may not
 *   unknown-token-in-scope  the kind has no schema row in this scope, or
 *                           has one whose wave is above this build's
 *   schema-constraint     a declared rule over lines: cardinality, a
 *                         closed set, a uniqueness or resolution rule
 *   value-shape           the line attached and is legal here; its VALUE
 *                         does not parse
 */
typedef enum {
    RXTD_STRUCTURE,
    RXTD_UNKNOWN_TOKEN,
    RXTD_SCHEMA_CONSTRAINT,
    RXTD_VALUE_SHAPE
} RxtDiagClass;

/* The diagnostic CLASS tag rxt_fail prints (see the enum comment above for the
 * four layers) -- the stable, machine-parseable prefix docs/spec/cli.md
 * documents. */
static const char *rxt_diag_class_name(RxtDiagClass c)
{
    switch (c) {
        case RXTD_STRUCTURE:          return "structure-attachment";
        case RXTD_UNKNOWN_TOKEN:      return "unknown-token-in-scope";
        case RXTD_SCHEMA_CONSTRAINT:  return "schema-constraint";
        case RXTD_VALUE_SHAPE:        return "value-shape";
    }
    return "?";
}

static int rxt_fail(RxtP *p, RxtDiagClass cls, size_t line,
                    const char *fmt, ...)
    __attribute__((format(printf, 4, 5)));

/* A path as a message shows it, in at most `max` bytes (8 or more): whole, or
 * with its middle cut out: `%.*s%s%s` of `head`, `path`, `dots`, `tail`. The
 * tail is the larger part, since it holds the file's own name. No character is
 * cut in two. */
typedef struct { int head; const char *dots, *tail; } PathCut;
static PathCut path_cut(const char *path, size_t max)
{
    const size_t n = strlen(path);
    if (n <= max) return (PathCut){ (int)n, "", path + n };
    size_t head = (max - 3) / 3, tail = n - (max - 3 - head);
    while (head && ((unsigned char)path[head] & 0xC0) == 0x80) head--;
    while (((unsigned char)path[tail] & 0xC0) == 0x80) tail++;
    return (PathCut){ (int)head, "...", path + tail };
}

/* Formats a `[<class>] <path>:<line>: <fmt>` diagnostic straight into
 * `p->err->msg` (composed in place, never spliced from a scratch buffer -- see
 * the comment above for why), marks the parse failed, and returns -1 for a
 * caller to propagate. */
static int rxt_fail(RxtP *p, RxtDiagClass cls, size_t line,
                    const char *fmt, ...)
{
    /* The prefix is written FIRST and the body straight after it, rather
     * than formatting the body into a scratch buffer and splicing the two.
     * The splice needs a scratch as large as the destination, so gcc's
     * -Wformat-truncation is right to say the result may not fit — and
     * `make strict` is -Werror. Composing in place has nothing to warn
     * about, allocates nothing, and truncates in the one direction that
     * keeps the file and line (which is what a reader acts on) rather
     * than losing them to a long sentence. */
    char *out = p->err->msg;
    size_t cap = sizeof p->err->msg;
    /* THE TAG LEADS, which is the whole of "a stable, machine-parseable
     * position": a reader takes the bracketed word at the front and stops
     * caring about the rest, and the file:line an author acts on is still
     * the next thing they see. */
    const char *tag = rxt_diag_class_name(cls);
    va_list ap;
    /* A long path gives way to the sentence, which names what is wrong, down
     * to a quarter of the message. */
    va_start(ap, fmt);
    const int body = vsnprintf(NULL, 0, fmt, ap);
    va_end(ap);
    const size_t rest = strlen(tag) + strlen("[] :: ") +
                        (size_t)snprintf(NULL, 0, "%zu", line) + (size_t)(body < 0 ? 0 : body);
    const PathCut c = path_cut(p->path, rest + cap / 4 < cap ? cap - 1 - rest : cap / 4);
    int n = snprintf(out, cap, "[%s] %.*s%s%s:%zu: ", tag, c.head, p->path, c.dots, c.tail, line);
    size_t at = (n < 0) ? 0 : (size_t)n;
    if (at > cap - 1) at = cap - 1;
    va_start(ap, fmt);
    vsnprintf(out + at, cap - at, fmt, ap);
    va_end(ap);
    p->err->pos = 0;
    p->err->input = PCREC_ERR_INPUT_PATTERN;
    p->failed = 1;
    return -1;
}

/* The `lib` or `include` line on whose behalf a file is looked for or read. A
 * NULL `const RxtAsk *` is a file no line names: the operand. */
typedef struct RxtAsk {
    const char *path;
    size_t      line;
} RxtAsk;

/* The knowledge module's allocator over a source's arena, and its refusal of a
 * file that could not be read, under this reader's class tag and naming the
 * line that asks for the file (K256). The reason ends the text and must fit in
 * `pcrec_error.msg`, so a long path of the asking file gives its end. */
typedef struct {
    Arena        *a;
    const RxtAsk *by;
} LibCtx;
static void *lib_alloc(void *ctx, size_t n)
{
    return pcrec_arena_alloc(((LibCtx *)ctx)->a, n);
}
static void lib_unread(void *ctx, int why, const char *said)
{
    const LibCtx *c = ctx;
    const char *tag = rxt_diag_class_name(RXTD_VALUE_SHAPE);
    if (!c->by)
        pcrec_arena_lose(c->a, why, pcrec_sb_fragf(c->a, "[%s] %s", tag, said));
    const char *rest = pcrec_sb_fragf(c->a, ":%zu: %s", c->by->line, said);
    const size_t used = strlen(tag) + strlen("[] ...") + strlen(rest) + 1,
                 cap = sizeof ((pcrec_error *)0)->msg, n = strlen(c->by->path),
                 room = used < cap ? cap - used : 0;
    pcrec_arena_lose(c->a, why, pcrec_sb_fragf(c->a, "[%s] %s%s%s", tag,
                                               n > room ? "..." : "",
                                               c->by->path + (n > room ? n - room : 0),
                                               rest));
}

/* `path`, which the line `by` names, could not be read, for `why` (an
 * `errno`): the end of whatever `a` is being used to read, by its landing. It
 * is never this file's or this line's own refusal, which a reader of fragments
 * may pass over. */
__attribute__((noreturn)) static void rxt_unread(Arena *a, const RxtAsk *by,
                                                 const char *path, int why)
{
    LibCtx ctx = { a, by };
    const KsAlloc al = { lib_alloc, &ctx, lib_unread };
    KsErr err;
    pcrec_ks_unread(&al, path, why, &err);
    pcrec_arena_nomem(a);        /* not reached: `lib_unread` does not return */
}

/* Arena-owned NUL-terminated copy of s[0,n). */
static char *arena_strndup(Arena *a, const char *s, size_t n)
{
    char *d = pcrec_arena_alloc(a, n + 1);
    memcpy(d, s, n);
    d[n] = 0;
    return d;
}

/* arena_strndup over a NUL-terminated string. */
static char *arena_strdup(Arena *a, const char *s)
{
    return arena_strndup(a, s, strlen(s));
}

/* THE SAME VALUE AS line_value, TRAILING WHITESPACE REMOVED, for the
 * kinds whose value is a TOKEN or a LIST rather than rest-of-line.
 *
 * This exists because the OTHER parser accepts what this one would
 * otherwise refuse. run.sh's directive arms all end `[[:space:]]*$`, so
 * `flags i` and `flags i ` are one value there; without this they would
 * be two here, and the two `.rxt` parsers would disagree about a line
 * neither design document distinguishes. MEASURED: 0 corpus directive
 * lines carry trailing whitespace, so the disagreement is unreachable
 * today — which is exactly why it is worth fixing now rather than
 * leaving the two parsers to agree by luck of the corpus (three corpus
 * files DO carry trailing whitespace on other lines, where it is data).
 *
 * Returns an arena copy: once anything is trimmed off the end, the value
 * is no longer a suffix of the line. */
static const char *value_trimmed(RxtP *p, const char *line)
{
    const char *v = line_value(line);
    size_t n = strlen(v);
    while (n && (v[n - 1] == ' ' || v[n - 1] == '\t')) n--;
    return arena_strndup(p->arena, v, n);
}

/* an `ident` is a PCRE2 group name AND a C identifier (format_design
 * §1.3's terminal) — one rule, so a name that can be a group cannot fail
 * to be a struct member later. */
static int ident_ok(const char *s)
{
    if (!*s) return 0;
    if (!isalpha((unsigned char)*s) && *s != '_') return 0;
    for (const char *p = s + 1; *p; p++)
        if (!isalnum((unsigned char)*p) && *p != '_') return 0;
    return 1;
}

/* [DD-13b.W1.3] A DEFINITION NAME IS NOT AN IDENTIFIER, AND THAT IS THE
 * MANAGER'S RULING (2026-09-03, `dd13b syntax is the manager's`), taken on
 * the bench's O-13 §4(a): of the bench's pattern ids, all but a handful
 * carry a `-` (`cls-upto-64`, `ctx-lazy-256`, `w-512`), so requiring an
 * identifier here would mean every set that ever became an `.rxt` source
 * had to carry a name map beside it — a second place a pattern's identity
 * is written, which is the shape this project refuses everywhere else.
 *
 * SO A BLOCK'S `name`, AND A `target` ROW'S DEFINITION REFERENCE, ADMIT
 * `-` AND `.` AFTER THE FIRST BYTE. The first byte stays `[A-Za-z_]`
 * because the MAPPED name (below) must be a C identifier and no mapping
 * can repair a leading digit or `-`.
 *
 * IT DOES NOT WIDEN A GROUP NAME, and the boundary is worth stating where
 * a reader meets the rule: a block's `name` lives in the FILE namespace
 * (w1_impl DECIDED (7)), never in the pattern's group namespace, so
 * `(?&some-id)` is still refused by PCRE2's own name grammar
 * (`pcrec_group_name_scan`, mod_recursion.c) and D26 makes that PCRE2's
 * rule rather than one this format may widen.
 *
 * **[DD-13b.W23.3, D100] A `-`/`.` DEFINITION IS NOW CALLABLE — THROUGH ITS
 * DERIVED IDENTIFIER, AND THE OLD BOUNDARY IS REPEALED.** This comment
 * used to end "…therefore BUILDABLE as a target and NOT CALLABLE from a
 * pattern", recorded as a feature: a library meant to be composed simply
 * avoided the wide spelling. §2.22 measured that unusable — every id in
 * all five pcrec-bench sets is a hyphenated slug, so the regime-membership
 * mechanism the format owes them had no spelling at all — and D100 accepts
 * the loss of the deliberately-non-callable declaration. `(?&cls_upto_64)`
 * reaches `name cls-upto-64` because `rxt_compose.c`'s lookup maps every
 * definition's name through `pcrec_rxt_prefix_from_name` below and compares
 * THAT; the SPELLING `(?&cls-upto-64)` is still refused, by PCRE2's own
 * grammar, which is the half D26 keeps. Two definitions whose mapped names
 * collide make a call to the shared identifier a refusal naming both — see
 * `rxt_compose.c`'s `def_by_name`, where the rule and its narrowing live.
 *
 * THREE PARSERS READ THIS GRAMMAR AND THEY MOVE TOGETHER (D94's rule
 * applied to a grammar rather than to a number): leg A is here, leg B is
 * `tests/harness/run.sh`'s `^name[[:space:]]+(...)` arm, leg C is
 * `tests/harness/verify_rxt.py`'s `NAME_RE`. C1's three-parser
 * differential is what makes them agree; a fourth reader cannot be added
 * quietly. */
static int defname_ok(const char *s)
{
    if (!*s) return 0;
    if (!isalpha((unsigned char)*s) && *s != '_') return 0;
    for (const char *p = s + 1; *p; p++)
        if (!isalnum((unsigned char)*p) && *p != '_' && *p != '-' && *p != '.')
            return 0;
    return 1;
}

/* [RXT-READERS] A `var` / `var-unset` LINE'S SHAPE, in the one grammar all
 * three legs enforce: `var <ident> "<value>"` and `var-unset <ident>`. The
 * generic qualified-value check only sees that SOME value is present, so
 * `var 1x "v"` and `var a b` reached the dump here while `run.sh` and
 * `verify_rxt.py` refused them. The value's escapes are the driver's to
 * decode; this checks the quoting and nothing inside it. */
static int var_line_ok(RxtP *p, size_t line, const char *tok, int has_value)
{
    const char *kind = has_value ? "var" : "var-unset";
    const char *v = value_trimmed(p, tok);
    size_t n = 0;
    while (v[n] && v[n] != ' ' && v[n] != '\t') n++;
    if (!ident_ok(arena_strndup(p->arena, v, n)))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'%s' wants a variable name -- a letter or '_' then "
                        "letters, digits or '_' (got '%s')", kind, v);
    const char *rest = skip_ws(v + n);
    if (!has_value) {
        if (*rest)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'var-unset' wants a bare variable name (got "
                            "'%s')", v);
        return 0;
    }
    size_t rl = strlen(rest);
    if (rest == v + n || rl < 2 || rest[0] != '"' || rest[rl - 1] != '"')
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'var' wants a name then a double-quoted value -- "
                        "var <name> \"<value>\" (got '%s')", v);
    return 0;
}

/* [FINDINGS] B0: an ANALYSIS name — `[a-z][a-z0-9_-]*`, LOWERCASE ONLY
 * (r2 M-S6). A bundle name becomes a `-I DIR/<name>.rxt` directory entry
 * matched byte for byte, so `Log` and `log` must never both be spellable:
 * on a case-insensitive filesystem they would name one file. Narrower than
 * `defname_ok` on purpose (no uppercase, no `.`). [FINDINGS] B2: the rule's
 * one home is `pcrec_ks_name_ok` (shared/ks_name.h, [KNOW-SRC]), which the
 * resolver and the CLI's `--analysis` ask too. */
/* Refuses a malformed analysis name on `line`, naming WHICH rule failed —
 * an uppercase letter gets the lowercase rule by name, since that is the
 * one an author coming from `defname` will trip over. `what` is the line
 * kind the name sits on (`analysis`, `include`). */
static int analysis_name_check(RxtP *p, size_t line, const char *what,
                               const char *v, size_t n)
{
    if (pcrec_ks_name_ok(v, n)) return 0;
    for (size_t i = 0; i < n; i++)
        if (v[i] >= 'A' && v[i] <= 'Z')
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'%s' names '%.*s': analysis names are LOWERCASE "
                            "(a bundle is found as a directory entry "
                            "<name>.rxt, matched exactly)", what, (int)n, v);
    return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                    "'%s' wants an analysis name — a lowercase letter then "
                    "lowercase letters, digits, '_' or '-' (got '%.*s')",
                    what, (int)n, v);
}

/* [FINDINGS] B0: a data block's `row` KEY grammar, per kind — how many
 * keys come before the count, and their FORM: a byte (`HH`, two lowercase
 * hex digits) or a code point (`U+HHHH`..`U+HHHHHH`, uppercase, B5). Only
 * the kinds this build admits have an entry; `bigram` joins with two byte
 * keys at B4. The closed DERIVATION vocabulary `serves ... via` is checked
 * against is `pcrec_find_deriv` (src/core/findings.c), beside the functions
 * that implement it. */
static const struct {
    const char *kind;
    int         nkeys;
    bool        cp;
} rxt_find_row_keys[] = {
    { "freq",   1, false },
    { "cpfreq", 1, true  },
};

/* Reads one space-delimited word from `*s` into (`*w`, `*n`), advancing
 * past it and the spaces after it; 0 at end of text. */
static int next_word(const char **s, const char **w, size_t *n)
{
    const char *q = *s;
    while (*q == ' ') q++;
    if (!*q) { *s = q; return 0; }
    *w = q;
    while (*q && *q != ' ') q++;
    *n = (size_t)(q - *w);
    while (*q == ' ') q++;
    *s = q;
    return 1;
}

/* Is (`w`, `n`) exactly the NUL-terminated `lit`? */
static int word_is(const char *w, size_t n, const char *lit)
{
    return strlen(lit) == n && !strncmp(w, lit, n);
}

/* [FINDINGS] B0: validates one `serves <query> when <enc>[,<enc>…] via
 * <derivation>` line of a `kind` block (findings design §2.4) and records
 * each (query, encoding) it claims on the enclosing BUNDLE frame `bf`,
 * refusing a pair the bundle already serves, naming both lines (r2 M-B1).
 * The encodings are the compile encodings, read from the ONE encoding
 * registry (`pcrec_enc_by_name`), so a third backend is legal here with no
 * edit. A duplicate encoding on one line is the same collision. */
static int serves_check(RxtP *p, size_t line, const char *kind,
                        RxtFrame *bf, RxtFindBlock *fb, const char *v)
{
    const char *s = v, *q, *w1, *e, *w2, *d;
    size_t qn, w1n, en, w2n, dn, extra_n;
    const char *extra;
    if (!next_word(&s, &q, &qn) || !next_word(&s, &w1, &w1n) ||
        !next_word(&s, &e, &en) || !next_word(&s, &w2, &w2n) ||
        !next_word(&s, &d, &dn) || next_word(&s, &extra, &extra_n) ||
        !word_is(w1, w1n, "when") || !word_is(w2, w2n, "via"))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'serves' wants '<query> when <enc>[,<enc>...] via "
                        "<derivation>' (got '%s')", v);

    int qknown = 0;
    const PcrecFindDeriv *dv = NULL, *x;
    const PcrecFindQuery *fq;
    for (size_t i = 0; (fq = pcrec_find_query(i)); i++)
        if (word_is(q, qn, fq->tag)) qknown = 1;
    for (size_t i = 0; (x = pcrec_find_deriv(i)); i++)
        if (word_is(d, dn, x->name)) dv = x;
    if (!qknown)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'serves' names query '%.*s', which is not a findings "
                        "query (%s)", (int)qn, q,
                        pcrec_find_query_tags(p->arena));
    if (!dv)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'serves' names derivation '%.*s', which is not one "
                        "(unigram, encode-utf8, encode-latin1, markov1)",
                        (int)dn, d);
    if (strcmp(dv->kind, kind) != 0)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'serves ... via %s' is a '%s' derivation; this is a "
                        "'%s' block", dv->name, dv->kind, kind);
    if (!word_is(q, qn, pcrec_find_query(dv->query)->tag))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'via %s' answers '%s', not '%.*s'",
                        dv->name, pcrec_find_query(dv->query)->tag, (int)qn, q);

    const char *qs = arena_strndup(p->arena, q, qn);
    /* [FINDINGS] B1: the block KEEPS the line — (query, encodings, via) —
     * so a reader can ask which block serves a (query, encoding) without a
     * second parse of the value. */
    if (fb->nserves == fb->servecap) {
        size_t nc = fb->servecap ? fb->servecap * 2 : 2;
        RxtServe *nv = pcrec_arena_alloc(p->arena, nc * sizeof *nv);
        if (fb->nserves) memcpy(nv, fb->serves, fb->nserves * sizeof *nv);
        fb->serves = nv;
        fb->servecap = nc;
    }
    fb->serves[fb->nserves++] = (RxtServe){
        qs, arena_strndup(p->arena, e, en), dv->name };
    const char *ep = e, *eend = e + en;
    while (ep <= eend) {
        const char *c = ep;
        while (c < eend && *c != ',') c++;
        const char *enc = arena_strndup(p->arena, ep, (size_t)(c - ep));
        if (!pcrec_enc_by_name(enc)) {
            char menu[64];
            pcrec_enc_names(menu, sizeof menu);
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'serves ... when' names '%s', which is not a "
                            "compile encoding (%s)", enc, menu);
        }
        for (size_t k = 0; k < bf->nclaim; k++)
            if (!strcmp(bf->claim_q[k], qs) && !strcmp(bf->claim_e[k], enc))
                return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                                "'serves %s when ...%s...' is already served "
                                "by line %zu: a bundle answers each (query, "
                                "encoding) from at most one block", qs, enc,
                                bf->claim_line[k]);
        if (bf->nclaim == bf->claimcap) {
            size_t nc = bf->claimcap ? bf->claimcap * 2 : 4;
            const char **nq = pcrec_arena_alloc(p->arena, nc * sizeof *nq);
            const char **ne = pcrec_arena_alloc(p->arena, nc * sizeof *ne);
            size_t *nl = pcrec_arena_alloc(p->arena, nc * sizeof *nl);
            if (bf->nclaim) {
                memcpy(nq, bf->claim_q, bf->nclaim * sizeof *nq);
                memcpy(ne, bf->claim_e, bf->nclaim * sizeof *ne);
                memcpy(nl, bf->claim_line, bf->nclaim * sizeof *nl);
            }
            bf->claim_q = nq; bf->claim_e = ne; bf->claim_line = nl;
            bf->claimcap = nc;
        }
        bf->claim_q[bf->nclaim] = qs;
        bf->claim_e[bf->nclaim] = enc;
        bf->claim_line[bf->nclaim] = line;
        bf->nclaim++;
        ep = c + 1;
    }
    return 0;
}

/* [FINDINGS] B0/B5: reads one `row` KEY `w[0..n)` into `*key`, in its
 * kind's FORM: a byte, two LOWERCASE hex digits; or (`cp`) a code point,
 * `U+` and four to six UPPERCASE hex digits with no leading zero past the
 * fourth — the analyzer's own spelling, so the text stays canonical — naming
 * a Unicode scalar value (never a surrogate, at most U+10FFFF). */
static int row_key(RxtP *p, size_t line, const char *w, size_t n, bool cp,
                   unsigned long *key)
{
    unsigned long k = 0;
    if (!cp) {
        for (size_t j = 0; n == 2 && j < 2; j++) {
            char c = w[j];
            int h = (c >= '0' && c <= '9') ? c - '0'
                  : (c >= 'a' && c <= 'f') ? c - 'a' + 10 : -1;
            if (h < 0) break;
            k = k * 16 + (unsigned long)h;
            if (j == 1) { *key = k; return 0; }
        }
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'row' key '%.*s' is not a byte: two lowercase hex "
                        "digits, 00..ff", (int)n, w);
    }
    bool ok = n >= 6 && n <= 8 && w[0] == 'U' && w[1] == '+' &&
              (n == 6 || w[2] != '0');
    for (size_t j = 2; ok && j < n; j++) {
        char c = w[j];
        int h = (c >= '0' && c <= '9') ? c - '0'
              : (c >= 'A' && c <= 'F') ? c - 'A' + 10 : -1;
        if (h < 0) ok = false;
        else k = k * 16 + (unsigned long)h;
    }
    if (!ok || k > 0x10FFFF)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'row' key '%.*s' is not a code point: U+ then four "
                        "to six uppercase hex digits, no leading zero past "
                        "the fourth, U+0000..U+10FFFF", (int)n, w);
    if (k >= 0xD800 && k <= 0xDFFF)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'row' key '%.*s' is a surrogate, not a Unicode "
                        "scalar value: decoded text never holds one",
                        (int)n, w);
    *key = k;
    return 0;
}

/* [FINDINGS] B0: validates one `row <key>... <count>` line of data frame
 * `f` (findings design §2.3): the kind's key arity and form (`row_key`), the
 * keys (read as one big-endian number) STRICTLY ascending across the block,
 * and the count a canonical decimal — no leading zero, and never 0 itself,
 * because an absent row IS a zero count — at most `PCREC_MAX_FIND_COUNT`.
 * A `freq` row lands in the block's 256 `counts`; a `cpfreq` row is
 * appended to its `cps` (B5), at most `PCREC_MAX_FIND_CPFREQ_ROWS` of them. */
static int row_check(RxtP *p, size_t line, RxtFrame *f, RxtFindBlock *fb,
                     const char *v)
{
    int nkeys = 0;
    bool cp = false;
    for (size_t i = 0; i < sizeof rxt_find_row_keys / sizeof *rxt_find_row_keys; i++)
        if (!strcmp(rxt_find_row_keys[i].kind, f->open_kind)) {
            nkeys = rxt_find_row_keys[i].nkeys;
            cp = rxt_find_row_keys[i].cp;
        }
    if (!nkeys)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "internal: no 'row' key grammar for a '%s' block",
                        f->open_kind);

    const char *s = v, *w;
    const char *form = cp ? "code-point" : "byte";
    size_t n;
    unsigned long key = 0;
    for (int k = 0; k < nkeys; k++) {
        unsigned long one = 0;  /* every r == 0 path of row_key writes it; gcc 13 can't see that */
        if (!next_word(&s, &w, &n))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'row' in a '%s' block wants %d %s key(s) then "
                            "a count (got '%s')", f->open_kind, nkeys, form, v);
        int r = row_key(p, line, w, n, cp, &one);
        if (r != 0) return r;
        key = key * 256 + one;
    }
    const char *extra;
    size_t extra_n;
    if (!next_word(&s, &w, &n) || next_word(&s, &extra, &extra_n))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'row' in a '%s' block wants %d %s key(s) then a "
                        "count (got '%s')", f->open_kind, nkeys, form, v);
    for (size_t j = 0; j < n; j++)
        if (!isdigit((unsigned char)w[j]))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'row' count '%.*s' is not a decimal integer",
                            (int)n, w);
    if (w[0] == '0')
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'row' count '%.*s' is not canonical: a zero count "
                        "is written by omitting the row, and a count has no "
                        "leading zero", (int)n, w);
    if (f->have_key && key <= f->last_key)
        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                        "'row' keys are strictly ascending, and this key does "
                        "not follow line %zu's", f->last_key_line);
    /* [FINDINGS] B1: the count's ceiling, by the limit's name (design §9),
     * checked digit by digit so no overflow can hide one. It keeps every
     * derivation's arithmetic inside `uint64_t` (§2.5). */
    unsigned long long c = 0;
    for (size_t j = 0; j < n; j++) {
        c = c * 10 + (unsigned long long)(w[j] - '0');
        if (c > PCREC_MAX_FIND_COUNT)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'row' count '%.*s' exceeds PCREC_MAX_FIND_COUNT "
                            "(%llu)", (int)n, w,
                            (unsigned long long)PCREC_MAX_FIND_COUNT);
    }
    if (!cp) {
        fb->counts[key] = c;
    } else {
        if (fb->ncps == PCREC_MAX_FIND_CPFREQ_ROWS)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "a 'cpfreq' block carries more than "
                            "PCREC_MAX_FIND_CPFREQ_ROWS (%d) rows",
                            PCREC_MAX_FIND_CPFREQ_ROWS);
        if (fb->ncps == fb->cpcap) {
            size_t nc = fb->cpcap ? fb->cpcap * 2 : 64;
            PcrecFindCp *nv = pcrec_arena_alloc(p->arena, nc * sizeof *nv);
            if (fb->ncps) memcpy(nv, fb->cps, fb->ncps * sizeof *nv);
            fb->cps = nv;
            fb->cpcap = nc;
        }
        fb->cps[fb->ncps++] = (PcrecFindCp){ (uint32_t)key, c };
    }
    f->have_key = 1;
    f->last_key = key;
    f->last_key_line = line;
    return 0;
}

/* [FINDINGS] B5: refuses, at the close of data block `fb`, a `serves` line
 * whose derivation would put more than `PCREC_MAX_FIND_COUNT` on one byte —
 * the bound every row count already obeys, applied to the counts a compile
 * would actually normalize, by the ONE derivation function the compile runs
 * (`pcrec_find_derive_counts`). Only a `cpfreq` block can: `unigram` is the
 * identity on counts the row check already bounded. */
static int fblock_close_check(RxtP *p, const RxtFindBlock *fb)
{
    unsigned long long c[256];
    for (size_t j = 0; fb->cps && j < fb->nserves; j++)
        if (pcrec_find_derive_counts(fb->serves[j].via, fb->counts, fb->cps,
                                     fb->ncps, c, NULL) == -1)
            return rxt_fail(p, RXTD_VALUE_SHAPE, fb->line,
                            "this '%s' block's 'via %s' derives a byte count "
                            "over PCREC_MAX_FIND_COUNT (%llu)", fb->kind,
                            fb->serves[j].via,
                            (unsigned long long)PCREC_MAX_FIND_COUNT);
    return 0;
}

/* [FINDINGS] B0 (D123-8 item 2, r2 M-B2): a config names its analysis with
 * its own `analysis` line, never with `--analysis` in its raw `pcrec`
 * flags. Split on spaces and tabs exactly as the CLI's `raw_split` splits
 * the joined text before re-parsing it, so the two see the same tokens. */
static int pcrec_raw_analysis_check(RxtP *p, size_t line, const char *raw)
{
    const char *s = raw;
    while (*s) {
        while (*s == ' ' || *s == '\t') s++;
        const char *w = s;
        while (*s && *s != ' ' && *s != '\t') s++;
        size_t n = (size_t)(s - w);
        if ((n == 10 && !strncmp(w, "--analysis", 10)) ||
            (n > 10 && !strncmp(w, "--analysis=", 11)))
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "'pcrec' may not carry '--analysis': a config "
                            "names its analysis with its own 'analysis' "
                            "line");
        /* [MEASURE-SET] M0: the same rule for the measurement set */
        if ((n == 10 && !strncmp(w, "--measures", 10)) ||
            (n > 10 && !strncmp(w, "--measures=", 11)))
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "'pcrec' may not carry '--measures': a config "
                            "names its measurement set with its own "
                            "'measures' line");
        /* [INLINE-C] stage 2 (inline_c.md §5.1): code is enabled by the
         * INVOKER, never by a file, and a config can itself be reached
         * through `include`/`lib`; `--code-header` follows it, since a
         * header line is code (§3.3). */
        if ((n == 12 && !strncmp(w, "--allow-code", 12)) ||
            (n > 12 && !strncmp(w, "--allow-code=", 13)))
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "'pcrec' may not carry '--allow-code': code is "
                            "enabled by --allow-code on the command line, "
                            "not by a features list or a file");
        if ((n == 13 && !strncmp(w, "--code-header", 13)) ||
            (n > 13 && !strncmp(w, "--code-header=", 14)))
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "'pcrec' may not carry '--code-header': a "
                            "file names its headers with its own "
                            "'code-header' line");
    }
    return 0;
}

/* THE SAME RULE, over a BOUNDED span rather than a NUL-terminated string
 * (r46sem finding 8): `config_list_ok` used to copy each element into a
 * fixed `char save[128]` before calling `ident_ok` on it, so an element
 * over 127 bytes silently returned "invalid list" with no diagnostic that
 * named the cap. Checking the span directly needs no buffer, no copy, and
 * no cap at all — an identifier inside a config list has no length limit
 * of its own, only the ones `config`/`target`'s own names have (see
 * `parse_config`/`parse_target` below, and docs/spec/limits.md). */
static int ident_ok_n(const char *s, size_t n)
{
    if (!n) return 0;
    if (!isalpha((unsigned char)s[0]) && s[0] != '_') return 0;
    for (size_t i = 1; i < n; i++)
        if (!isalnum((unsigned char)s[i]) && s[i] != '_') return 0;
    return 1;
}

/* ---- the name index ([K213]) ---- */

/* The slot holding `key`, or the empty slot it would take. */
static PcrecNameSlot *names_slot(const PcrecNames *m, const char *key,
                                 size_t len, size_t *probes)
{
    /* The low bits of FNV-1a depend on the low bits of its state alone, so
     * names that agree in them are easy to write; the high half is folded in
     * before the mask (r308 F9). */
    uint64_t i = pcrec_ks_fnv1a(pcrec_ks_fnv_basis, key, len);
    for (i ^= i >> 32;; i++) {
        PcrecNameSlot *s = &m->slot[i & (m->cap - 1)];
        if (probes) ++*probes;
        if (!s->key || (s->len == len && !memcmp(s->key, key, len))) return s;
    }
}

size_t pcrec_names_get(const PcrecNames *m, const char *key, size_t len,
                       size_t *probes)
{
    if (!m->n) return SIZE_MAX;
    const PcrecNameSlot *s = names_slot(m, key, len, probes);
    return s->key ? s->val : SIZE_MAX;
}

size_t pcrec_names_add(Arena *a, PcrecNames *m, const char *key, size_t len,
                       size_t val)
{
    if (2 * (m->n + 1) > m->cap) {
        PcrecNames g = { .cap = m->cap ? 2 * m->cap : 16, .n = m->n };
        g.slot = pcrec_arena_alloc(a, g.cap * sizeof *g.slot);
        for (size_t i = 0; i < m->cap; i++)
            if (m->slot[i].key)
                *names_slot(&g, m->slot[i].key, m->slot[i].len, NULL) = m->slot[i];
        *m = g;
    }
    PcrecNameSlot *s = names_slot(m, key, len, NULL);
    if (!s->key) { *s = (PcrecNameSlot){ key, len, val }; m->n++; }
    return s->val;
}

/* [DD-13b.W1.3] THE NAME -> PREFIX MAPPING, and it has ONE HOME because
 * the collision refusal is stated OVER it: `-` and `.` become `_`, every
 * other byte is copied. A second copy of this loop would be a second
 * answer to "do these two names collide", which is the whole question the
 * refusal exists to answer.
 *
 * It is total on every name `defname_ok` admits, and it is NOT injective —
 * `a-b` and `a.b` both map to `a_b`. That is not a defect to design away
 * (a mapping that never collided would have to mangle the name a reader
 * wrote); it is the reason the refusal exists, and the reason the
 * diagnostic names BOTH definitions rather than only the prefix they
 * share. Writes into `dst`, which must hold `strlen(name) + 1`. */
void pcrec_rxt_prefix_from_name(const char *name, char *dst, size_t dstsz)
{
    size_t j = 0;
    for (const char *q = name; *q && j + 1 < dstsz; q++)
        dst[j++] = (*q == '-' || *q == '.') ? '_' : *q;
    dst[j] = 0;
}

/* `config-list` = ident { "," [ws] ident } — accepted as written, stored
 * as written (the dump is AS-WRITTEN, §1.8), but VALIDATED here so a
 * malformed list is refused at the declaration rather than at whatever
 * later pass first tries to walk it.
 *
 * [DD-13b.W1.1 r46sem finding 2] A TAB ANYWHERE IN THE LIST IS REFUSED,
 * never accepted as a separator. `skip_ws` (below) treats space and tab
 * identically, because it has to for the ordinary "a, b" case between
 * items — so without this a list value could carry a literal tab through
 * to columns 13/14 of `--list-source`'s TSV UNESCAPED (they are not among
 * the three escaped columns, §1.8), splitting the row and shifting every
 * later field. Ruled: a tab inside a comma list is never what an author
 * means, so the construct refuses rather than the dump growing a fourth
 * escaped column for two fields that should never need one. */
static int config_list_ok(const char *s)
{
    if (!*s) return 0;
    if (strchr(s, '\t')) return 0;
    for (;;) {
        s = skip_ws(s);
        const char *start = s;
        while (*s && *s != ',' && !isspace((unsigned char)*s)) s++;
        if (s == start) return 0;
        if (!ident_ok_n(start, (size_t)(s - start))) return 0;
        s = skip_ws(s);
        if (!*s) return 1;
        if (*s != ',') return 0;
        s++;
    }
}

/* THE SAME TRAILING-WHITESPACE RULE `value_trimmed` GIVES A TOKEN VALUE
 * (r46sem finding 21), for a raw span that is not itself a `line_value`
 * call — `with`/`from`'s list text, which is a SUBSTRING of the
 * declaration line rather than "everything after the keyword". Without
 * this, `target t = d with a, b  ` (two trailing spaces) stored the
 * spaces into column 13 of the dump, and two files differing only in
 * trailing whitespace on this line produced different TSV bytes — exactly
 * what the C1 byte-for-byte differential exists to notice. */
static const char *rtrim_ws(Arena *a, const char *s)
{
    size_t n = strlen(s);
    while (n && (s[n - 1] == ' ' || s[n - 1] == '\t')) n--;
    return arena_strndup(a, s, n);
}

/* -------------------------------------------------------- file slurping */

/* The file is read whole and split into NUL-terminated lines, because
 * every production here needs to look at the NEXT line (indentation is
 * continuation, §1.2) and a line-at-a-time reader would need a pushback
 * of its own. `\r\n` is trimmed to `\n`: a `.rxt` file edited on Windows
 * must not make every value end in an invisible byte. */
typedef struct { char **v; size_t n; } RxtLines;

static int split_lines(RxtP *p, char *buf, size_t got, RxtLines *out);

/* Reads the whole `.rxt` file into an arena buffer and splits it into a
 * NUL-terminated line array (\r\n trimmed to \n), so every production can look
 * ahead a line for indentation continuation. Refuses BY NAME rather than
 * silently: not a regular file (a directory reads as empty on Linux
 * otherwise), an embedded NUL anywhere in the file (scanned before the split,
 * since a per-line strlen would already have lost the true length), and any
 * stat/open/seek/read failure. Reads/writes through `p->arena`. */
static int slurp_lines(RxtP *p, RxtLines *out)
{
    char *buf;
    size_t got;
    if (p->buf) {
        /* [FINDINGS] B1: BUFFER MODE — the same bytes a file would give,
         * copied so the split below may write its NULs. */
        buf = pcrec_arena_alloc(p->arena, p->buflen + 2);
        memcpy(buf, p->buf, p->buflen);
        got = p->buflen;
        buf[got] = 0;
        return split_lines(p, buf, got, out);
    }

    /* [DD-13b.W1.1 r46sem finding 23] A DIRECTORY MUST BE REFUSED BY
     * NAME, not silently read as an empty file. On Linux `fopen(dir,
     * "rb")` SUCCEEDS and `fseek`/`ftell` succeed too (a directory has a
     * size), so without this check `fread` returns 0 (EISDIR, previously
     * unchecked), `slurp_lines` reports zero lines, and
     * `pcrec_rxt_source_parse` returns a valid EMPTY `RxtSource` —
     * `pcrec --list-source tests/` printed the header and exited 0. That
     * is the same "an empty successful dump reads as success" shape
     * `--min-files` closes one directory over (r45chk N1), here one level
     * lower. `stat` before `fopen` gives a diagnostic that names the
     * actual problem, rather than relying on `fread`'s EISDIR behaviour
     * (which sets the stream's error indicator on this platform but is
     * not a portable guarantee to lean on for the primary check). */
    struct stat st;
    const KsThere there = pcrec_ks_there(stat(p->path, &st) == 0);
    if (there.is == KS_NOT_KNOWN) rxt_unread(p->arena, p->by, p->path, there.why);
    if (there.is == KS_NOT_THERE)
        return rxt_fail(p, RXTD_VALUE_SHAPE, 0, "cannot stat .rxt source file");
    if (!S_ISREG(st.st_mode))
        return rxt_fail(p, RXTD_VALUE_SHAPE, 0,
                        "not a regular file (a directory or special file "
                        "cannot be a .rxt source)");
    /* The buffer before the FILE: a failed allocation leaves by a jump, and
     * an open FILE live across it would be stranded with its descriptor
     * (`pcrec_ks_meas_read_file` has the same order). So the size is the
     * `stat`'s, and a file whose length is another is refused, never cut
     * short: one that changed since, or one whose `stat` size is not its
     * length (much of /proc and /sys). */
    const size_t sz = (size_t)st.st_size;
    buf = pcrec_arena_alloc(p->arena, sz + 2);
    errno = 0;
    FILE *f = fopen(p->path, "rb");
    const KsThere opened = pcrec_ks_there(f != NULL);
    if (opened.is == KS_NOT_KNOWN) rxt_unread(p->arena, p->by, p->path, opened.why);
    if (!f) {
        return rxt_fail(p, RXTD_VALUE_SHAPE, 0, "cannot open .rxt source file");
    }
    got = fread(buf, 1, sz, f);
    const bool whole = got == sz && getc(f) == EOF;
    const bool failed = ferror(f);
    const int why = failed ? pcrec_ks_there(false).why : 0;
    fclose(f);
    if (why) rxt_unread(p->arena, p->by, p->path, why);
    if (failed) return rxt_fail(p, RXTD_VALUE_SHAPE, 0, "error reading .rxt source file");
    if (!whole)
        return rxt_fail(p, RXTD_VALUE_SHAPE, 0,
                        "the .rxt source file's length is not its stated size, "
                        "%zu bytes (it changed while it was read, or it is a "
                        "file with no fixed length)", sz);
    buf[got] = 0;
    /* [INLINE-C] stage 3 (inline_c.md §5.5): the digest a pin is checked
     * against is of THESE bytes, the ones the split below parses: one read,
     * no second open, no window between hashing and parsing. */
    if (p->digest) pcrec_sha256_hex((const unsigned char *)buf, got, p->digest);
    return split_lines(p, buf, got, out);
}

/* Refuses an embedded NUL by name, then splits `buf[0..got)` (NUL at
 * `buf[got]`) into NUL-terminated lines with `\r\n` trimmed — the half of
 * `slurp_lines` a file and a buffer share. */
static int split_lines(RxtP *p, char *buf, size_t got, RxtLines *out)
{

    /* [RXTNUL] A NUL BYTE ANYWHERE IN THE FILE IS REFUSED BY NAME, BEFORE
     * THE FILE IS SPLIT INTO LINES. Below this point every production
     * reads a NUL-terminated C string handed out of `v[]`, so without
     * this scan a NUL mid-line silently truncates whatever value it
     * falls inside — `pattern ab<NUL>cd` parsed as `ab`, exit 0, no
     * diagnostic (the bench's own M1 measurement,
     * docs/design/dd13_format/bench_rxt_needs_v1.md §1.9/§2.7, ranked
     * this refusal ABOVE `pattern-esc` itself: "a missing capability is
     * a known limit, a silent truncation is a trap"). The format is
     * line-oriented text and NUL has no representation in any production
     * today — the scan costs one pass over bytes already in hand, and it
     * runs BEFORE the line split rather than being caught line by line,
     * because a per-line strlen() would already have thrown the true
     * length away. A future `pattern-esc` escape production would carry
     * a NUL as a DECODED escape value, never as a raw file byte, so this
     * refusal does not narrow that grammar. */
    for (size_t i = 0; i < got; i++) {
        if (buf[i] != 0) continue;
        size_t line = 1;
        for (size_t j = 0; j < i; j++) if (buf[j] == '\n') line++;
        return rxt_fail(p, RXTD_VALUE_SHAPE, line, "embedded NUL byte in .rxt source file");
    }

    /* count lines first, then fill — one pass each, no realloc dance */
    size_t nl = 0;
    for (size_t i = 0; i < got; i++) if (buf[i] == '\n') nl++;
    if (got && buf[got - 1] != '\n') nl++;
    char **v = pcrec_arena_alloc(p->arena, (nl + 1) * sizeof *v);

    size_t k = 0;
    char *s = buf;
    for (size_t i = 0; i <= got; i++) {
        if (i == got) {
            if (s < buf + got) v[k++] = s;
            break;
        }
        if (buf[i] == '\n') {
            buf[i] = 0;
            if (i > 0 && buf[i - 1] == '\r') buf[i - 1] = 0;
            v[k++] = s;
            s = buf + i + 1;
        }
    }
    out->v = v;
    out->n = k;
    return 0;
}

/* ------------------------------------------------------- the productions */

/* [FINDINGS] B1: opens one DATA block of the bundle `owner` (the
 * `analysis` row its frame attaches under) at `line` — a `freq` block with a
 * zeroed 256-entry count table, a `cpfreq` one with no rows yet — and returns
 * its index in `src->fblocks`. */
static size_t fblock_push(Arena *a, RxtSource *src, size_t line,
                          const RxtRow *owner, const char *kind)
{
    if (src->nfblocks == src->fblockcap) {
        size_t nc = src->fblockcap ? src->fblockcap * 2 : 4;
        RxtFindBlock *nv = pcrec_arena_alloc(a, nc * sizeof *nv);
        if (src->nfblocks) memcpy(nv, src->fblocks, src->nfblocks * sizeof *nv);
        src->fblocks = nv;
        src->fblockcap = nc;
    }
    RxtFindBlock *fb = &src->fblocks[src->nfblocks];
    memset(fb, 0, sizeof *fb);
    fb->line = line;
    fb->bundle = owner ? owner->name : NULL;
    fb->kind = kind;
    if (!strcmp(kind, "freq"))
        fb->counts = pcrec_arena_alloc(a, 256 * sizeof *fb->counts);
    return src->nfblocks++;
}

/* Appends a zero-initialized row of `kind` at `line` to `src->rows`, growing
 * the arena-backed array (doubling from 16) as needed;
 * budget_steps/budget_frames start at -1 (unset), everything else at zero. */
static RxtRow *row_push(RxtP *p, RxtSource *src, RxtDeclKind kind, size_t line)
{
    if (src->nrows == src->rowcap) {
        size_t cap = src->rowcap ? src->rowcap * 2 : 16;
        RxtRow *nv = pcrec_arena_alloc(p->arena, cap * sizeof *nv);
        if (src->nrows) memcpy(nv, src->rows, src->nrows * sizeof *nv);
        src->rows = nv;
        src->rowcap = cap;
    }
    RxtRow *r = &src->rows[src->nrows++];
    memset(r, 0, sizeof *r);
    r->kind = kind;
    r->line = line;
    r->budget_steps = -1;
    r->budget_frames = -1;
    return r;
}

/* S3 — AN OPAQUE REGION (format_design §1.2.1). Reads the region a
 * prose-region-opening line introduces; `*i` enters at the opener and
 * leaves at the last line of the region, so the caller's loop `++` lands
 * on the first line after it.
 *
 * THE EXTENT IS STRUCTURAL AND IS THE ONLY STRUCTURAL FACT ABOUT THE
 * REGION: it runs from the next line up to, and not including, the FIRST
 * of a CONTENT line whose indent is <= the opener's, a BLANK line, or a
 * COMMENT line. A whitespace-only line ends nothing and is bytes. Every
 * line inside is BYTES — S0 does not classify it for dispatch, S1 does not
 * attach it, S2 does not test it — so a reader can find a region's end
 * without tokenising a single line inside it, which is the falsifiable
 * form of the rule.
 *
 * THE COMMENT AND BLANK BOUNDARIES ARE LOAD-BEARING rather than tidy: the
 * transparent reading (a comment is skipped and the region continues) can
 * produce an opener with TWO DISJOINT prose regions, a shape the
 * single-extent rule cannot express at all.
 *
 * THE DEDENT IS A BYTE COUNT, WHICH IS WHY A SHALLOWER LINE MUST BE
 * REFUSED RATHER THAN SILENTLY STRIPPED (K57, docs/dev/known_issues.md,
 * FIXED). The dedent depth is set by the FIRST continuation line; every
 * later line in the region is stripped by that same byte count, which is
 * only safe when the byte count being removed is entirely whitespace. A
 * CONTENT line whose own leading whitespace run is SHORTER than that
 * depth would have real bytes deleted — the design (format_design.md
 * §1.2.1 S3 / §1.2.5's `prose-value`) states the region's EXTENT but
 * deliberately leaves this decode case to the implementer ("the choice is
 * the implementer's"), and the manager's standing ruling for this shape
 * (a value the decode cannot represent) is REFUSAL BY NAME, class
 * `value-shape` — never silent loss, never silent reinterpretation. A
 * WHITESPACE-ONLY line is exempt: format_design.md §1.2.5's paragraph
 * break decodes to an empty line whatever its own width, and this fix
 * must not narrow that. `prose_dedent.rxtin` used to assert the byte-loss
 * value with K57 named beside it and now asserts this refusal instead. */
static int read_prose_region(RxtP *p, RxtLines *L, size_t *i,
                             size_t opener_indent, const char **out)
{
    size_t start = *i + 1;
    size_t end = start;
    while (end < L->n) {
        size_t ind = 0;
        RxtLineClass c = line_class(L->v[end], &ind);
        if (c == LC_BLANK || c == LC_COMMENT) break;
        if (c == LC_CONTENT && ind <= opener_indent) break;
        end++;                       /* CONTENT deeper than the opener, or WS */
    }
    if (end == start)
        return rxt_fail(p, RXTD_STRUCTURE, *i + 1,
                        "block scalar '|' has no indented continuation lines "
                        "(a '|' value is the indented lines below it)");

    size_t indent = 0;
    while (L->v[start][indent] == ' ' || L->v[start][indent] == '\t') indent++;

    /* K57's fix: any CONTENT line (one with a non-whitespace byte) whose
     * own leading whitespace run is shorter than `indent` cannot be
     * dedented by a byte count without deleting content. Checked as its
     * own pass, before any stripping, so a refused file never even
     * partially decodes. */
    for (size_t k = start; k < end; k++) {
        const char *ln = L->v[k];
        size_t lw = 0;
        while (ln[lw] == ' ' || ln[lw] == '\t') lw++;
        if (!ln[lw]) continue;        /* whitespace-only: the paragraph break */
        if (lw < indent)
            return rxt_fail(p, RXTD_VALUE_SHAPE, k + 1,
                            "block scalar '|' continuation is indented %zu, "
                            "less than the block's own indent %zu set by line "
                            "%zu -- dedenting would delete content",
                            lw, indent, start + 1);
    }

    size_t total = 0;
    for (size_t k = start; k < end; k++) {
        size_t len = strlen(L->v[k]);
        total += (len > indent ? len - indent : 0) + 1;
    }
    char *buf = pcrec_arena_alloc(p->arena, total + 1);
    size_t at = 0;
    for (size_t k = start; k < end; k++) {
        const char *ln = L->v[k];
        size_t len = strlen(ln);
        size_t skip = len < indent ? len : indent;
        memcpy(buf + at, ln + skip, len - skip);
        at += len - skip;
        buf[at++] = '\n';
    }
    if (at) at--;                     /* no trailing newline on the value */
    buf[at] = 0;
    *out = buf;
    *i = end - 1;                     /* caller's loop does the ++ */
    return 0;
}

/* A PROSE VALUE, and the TRIGGER IS PARAMETERIZED — which is the whole of
 * what makes S3 a declared device rather than a value rule this file
 * remembers. A region opens only when ALL THREE hold: the line's KIND is
 * prose-region-opening (`value: prose` AND `children: prose`, read as a
 * PAIR off the schema), its value with trailing spaces and tabs TRIMMED is
 * exactly the single byte `|`, and it is not inside an OPEN SUBTREE.
 *
 * Without the FIRST condition `pattern |` — a legal pattern, the
 * alternation of two empties — becomes a refusal. Without the SECOND,
 * `description | ` (one trailing space) is a literal where all three legs
 * make it the block form. Without the THIRD, an aux body's `separator |`
 * swallows its own siblings.
 *
 * The one-line form stores the value AS WRITTEN, untrimmed: `description`
 * is a rest-of-line production and its trailing space is data. Only the
 * `|` TEST trims. */
static int prose_value(RxtP *p, RxtLines *L, size_t *i,
                       const RxtSchemaRow *row, size_t indent, int in_tree,
                       const char **out)
{
    /* THE INDENT IS SUBTRACTED FIRST, and it is load-bearing rather than
     * tidy: `tok_len` stops at the first whitespace byte, so on an INDENTED
     * line it measures ZERO and `line_value` hands back the whole line
     * including its kind. Every W1 caller sat at indent 0 and could not
     * see it; a `variant`'s `note |` sits at indent 2 and the region would
     * silently not open, leaving its own continuation to reach S1 as an
     * orphan ([DD-13b.W23.3]). */
    const char *v = line_value(L->v[*i] + indent);
    size_t n = strlen(v);
    while (n && (v[n - 1] == ' ' || v[n - 1] == '\t')) n--;
    if (!in_tree && pcrec_rxt_schema_prose_region(row) && n == 1 && v[0] == '|')
        return read_prose_region(p, L, i, indent, out);
    *out = arena_strdup(p->arena, v);
    return 0;
}

/* A SETTINGS LINE — `flags`/`features`/`encoding`/`engine`/`budget`.
 * ONE implementation, used by both the `config` body and a pattern
 * block, because they are the same production in format_design §1.3
 * (`config-line`'s five middle rows are annotated "as a pattern
 * block's"). Two implementations would be two chances to disagree about
 * what `budget frames=` means. `features only` is accepted only where
 * `allow_only` says so — it is a BLOCK line (M14), not a config one. */
static int parse_setting(RxtP *p, RxtRow *r, size_t line, const char *l,
                         int allow_only)
{
    const char *v = value_trimmed(p, l);

    if (tok_is(l, "flags")) {
        /* [DD-13b.W1.1 r46sem finding 3] ONLY `i` IS DEFINED
         * (docs/spec/rxt_format.md, tests/harness/run.sh's own arm) — this
         * leg used to accept any run of letters, which made a corpus block
         * `flags xmz` dump `flags=xmz` here while leg B hard-errors it,
         * the exact "three parsers, three answers, on a line the spec
         * rules" class this step's remedy targets. */
        if (!*v) return rxt_fail(p, RXTD_VALUE_SHAPE, line, "'flags' needs its letters");
        /* [UCP] `u` is `--ucp`; each letter at most once, either order. */
        if (strcmp(v, "i") != 0 && strcmp(v, "u") != 0 &&
            strcmp(v, "iu") != 0 && strcmp(v, "ui") != 0)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "unknown flag letter(s) '%s' (only 'i' and 'u' "
                            "are defined)", v);
        r->flags = arena_strdup(p->arena, v);
        return 0;
    }
    if (tok_is(l, "features")) {
        if (allow_only) {
            /* `features only <list>` (M14): the list REPLACES rather than
             * unions with the config's. Parsed here so the dump's
             * `features_only` column is a fact about the line and not a
             * guess a later resolver makes. */
            if (!strncmp(v, "only", 4) &&
                (v[4] == ' ' || v[4] == '\t')) {
                r->features_only = 1;
                v = skip_ws(v + 4);
            }
        }
        if (!*v) return rxt_fail(p, RXTD_VALUE_SHAPE, line, "'features' needs a module list");
        for (const char *q = v; *q; q++)
            if (!isalnum((unsigned char)*q) && *q != ',' && *q != '_' &&
                *q != '-')
                return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                                "'features' takes a comma-separated module "
                                "list (got '%s')", v);
        r->features = arena_strdup(p->arena, v);
        return 0;
    }
    if (tok_is(l, "encoding")) {
        if (!ident_ok(v))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'encoding' needs an encoding name (got '%s')", v);
        r->encoding = arena_strdup(p->arena, v);
        return 0;
    }
    if (tok_is(l, "engine")) {
        /* [DD-13b.W1.1 r46sem finding 4, RULED] ONLY `vm` FOR W1.1 — the
         * smaller change; `dfa` arrives when a test needs it (D77). This
         * leg used to accept `dfa` while leg B (`tests/harness/run.sh`)
         * already refused it, which is a D80 defect on its face: the two
         * parsers disagreed about a directive the format's own spec
         * paragraph (docs/spec/rxt_format.md) already ruled in `vm`'s
         * favor — only the `--list-source` COLUMN TABLE contradicted it,
         * fixed in the same change as this. */
        if (strcmp(v, "vm"))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "unknown 'engine' value '%s' (only vm is "
                            "defined)", v);
        r->engine = arena_strdup(p->arena, v);
        return 0;
    }
    /* [OPT-DIAL] `tune <position>` — the speed-vs-size dial, in the
     * IDENTICAL vocabulary the CLI's `--tune=` takes (D93's own framing:
     * a config block's directives are the format's named axes). Both
     * spellings on equal terms, and the ORDINAL is legal here with no `=`
     * problem to solve — the `=` form is a command-line requirement about
     * argv, not a property of the value.
     *
     * VALIDATED HERE BY THE ONE PARSER (`src/core/tune.c`), never by a
     * second list of five tokens: a token set spelled twice is a token set
     * that will one day be spelled differently. The value is kept AS
     * WRITTEN so `--list-source` reports the author's own spelling. */
    if (tok_is(l, "tune")) {
        int pos = 0;
        if (pcrec_tune_parse(v, &pos) != 0)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'tune' wants -2..2 or one of min-size, size, "
                            "balanced, speed, max-speed (got '%s')", v);
        r->tune = arena_strdup(p->arena, v);
        return 0;
    }
    if (tok_is(l, "budget")) {
        long *slot = NULL;
        const char *num = NULL;
        if (!strncmp(v, "steps=", 6))       { slot = &r->budget_steps;  num = v + 6; }
        else if (!strncmp(v, "frames=", 7)) { slot = &r->budget_frames; num = v + 7; }
        else
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "unknown 'budget' spec '%s' (want steps=<n> or "
                            "frames=<n>)", v);
        /* [DD-13b.W1.1 r46sem finding 12] LEG B's ALPHABET IS `[0-9]+`
         * with no sign and no leading space; this leg used to accept a
         * leading `+` (strtol's own grammar) AND silently clamp an
         * overflowing value to LONG_MAX with `errno` never checked, so
         * `budget steps=99999999999999999999` reported
         * `9223372036854775807` in the dump with no diagnostic at all.
         * Requiring the FIRST byte to be a bare digit closes the sign/
         * leading-whitespace gap in one test (strtol's own whitespace
         * skip and its `+`/`-` prefix are both non-digit first bytes);
         * checking `errno == ERANGE` closes the overflow. */
        if (!isdigit((unsigned char)*num))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'budget' wants a non-negative integer with no "
                            "sign or leading space (got '%s')", num);
        errno = 0;
        char *end = NULL;
        long n = strtol(num, &end, 10);
        if (!end || *end || end == num || n < 0 || errno == ERANGE)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'budget' wants a non-negative integer (got '%s')",
                            num);
        *slot = n;
        return 0;
    }
    return rxt_fail(p, RXTD_VALUE_SHAPE, line, "internal: '%s' is not a settings line", l);
}

/* WAVE REFUSAL, RE-BASED ON THE SCHEMA'S `wave` COLUMN. The keyword is
 * REAL and in the spec; what it is not is built. Saying "unknown" here
 * sends a reader hunting a typo in a word they just read in the format
 * design — K14's shape, and MEASURED on the pre-W23 binary, where
 * `vocabulary` read "not a file-level directive".
 *
 * The LIST of such keywords is now DERIVED rather than hand-kept: a row
 * whose `wave` exceeds `PCREC_RXT_WAVE_BUILT` refuses here, so a withdrawn
 * production cannot be forgotten in a hand-kept list because there is no
 * hand-kept list. */
static int refuse_wave(RxtP *p, size_t line, const RxtSchemaRow *row,
                       RxtSchemaScope scope)
{
    if (row->wave == PCREC_RXT_WAVE_RESERVED)
        return rxt_fail(p, RXTD_UNKNOWN_TOKEN, line,
                        "'%s' is a RESERVED %s keyword: the format owns the "
                        "word and no build parses it (the keyword is real, "
                        "not a typo)",
                        row->kind, pcrec_rxt_scope_context(scope));
    return rxt_fail(p, RXTD_UNKNOWN_TOKEN, line,
                    "'%s' is a wave-%d %s declaration and is NOT IN THIS "
                    "BUILD (this pcrec implements wave %d of the .rxt format; "
                    "the keyword is real, not a typo)",
                    row->kind, row->wave, pcrec_rxt_scope_context(scope),
                    PCREC_RXT_WAVE_BUILT);
}

/* Formats "'<token>' is not a(n) %s directive" for a kind with no schema row in
 * `scope` -- RXTD_UNKNOWN_TOKEN. */
static int unknown_token(RxtP *p, size_t line, const char *l,
                         RxtSchemaScope scope)
{
    size_t n = tok_len(l);
    const char *ctx = pcrec_rxt_scope_context(scope);
    return rxt_fail(p, RXTD_UNKNOWN_TOKEN, line, "'%.*s' is not %s %s directive",
                    (int)n, l, strchr("aeiou", ctx[0]) ? "an" : "a", ctx);
}

/* CARDINALITY, ENFORCED GENERICALLY FROM THE COLUMN. Six settings kinds
 * silently LAST-WON on the pre-W23 binary while a seventh in the same
 * family refused, so any value the schema writes is a compatibility
 * decision and writing none was the worst of the three available outcomes
 * (§2.25.2's ruled table; corpus + bench population of every refusal: 0).
 * ONE refusal site, so the six cannot acquire six wordings. */
static int refuse_cardinality(RxtP *p, size_t line, const RxtSchemaRow *row,
                              RxtSchemaScope scope, size_t first)
{
    return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line, "a %s has one '%s' (already given on line %zu)",
                    pcrec_rxt_scope_noun(scope), row->kind, first);
}

/* ---- [DD-13b.W23.3] THE SCHEMA'S OTHER TWO COLUMNS, ENFORCED ----------
 *
 * W23.1 landed the table and enforced `cardinality` generically from its
 * column; `value` and `constraints` were DECLARED and nothing read them,
 * which the `.def`'s own header said rather than implying otherwise. This
 * is the half that reads them, and it is generic for the same reason the
 * cardinality site is: fourteen productions arrive in one step, and
 * fourteen hand-written refusals would be fourteen wordings for four rules.
 *
 * WHAT IS CHECKED WHERE, and the split is forced rather than chosen:
 *   - `value` at the LINE. A shape is a property of the line's own text.
 *   - `constraints` at the FRAME CLOSE, because every condition names a
 *     SIBLING and siblings arrive in any order — `url` may precede the
 *     `source authored` that forbids it — and because `required` cannot be
 *     answered before the last line of the scope has been read.
 *   - `unique-by` at the LINE, because it is the one constraint whose
 *     subject is a line rather than a scope, and refusing at the SECOND
 *     occurrence is what lets the diagnostic name both.
 */

/* THE VALUE SHAPE, CHECKED GENERICALLY AND HONESTLY.
 *
 * It asserts what is UNIFORM across every row carrying a shape and nothing
 * more: `none` takes no value, `int` takes digits, `optional-int` digits
 * or nothing, every other shape takes
 * a non-empty value — except `prose`, whose empty form is legal and shipped
 * (a block `description` with a trailing space and no text, the r46
 * finding-13 cell). The PRECISE grammar of a `token`, a `list` or a
 * `qualified-line` stays with the production that owns it, and that is a
 * boundary rather than a shortcut: `lib "a path"` is a `token` row whose
 * value carries a space, so a generic no-whitespace test would refuse a
 * shipped spelling. A check that over-claims is worse here than one that
 * under-claims, because `--list-schema` publishes the column and a reader
 * would act on it. */
static int check_value_shape(RxtP *p, const RxtSchemaRow *row, size_t line,
                             const char *v)
{
    switch (row->value) {
        case RXT_VAL_NONE:
            if (*v)
                return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                                "'%s' takes no value (got '%s')", row->kind, v);
            return 0;
        case RXT_VAL_OPT_INT:
            if (!*v) return 0;
            /* fall through */
        case RXT_VAL_INT:
            if (!*v || !isdigit((unsigned char)*v))
                return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                                "'%s' wants a non-negative integer (got '%s')",
                                row->kind, v);
            for (const char *q = v; *q; q++)
                if (!isdigit((unsigned char)*q))
                    return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                                    "'%s' wants a non-negative integer (got "
                                    "'%s')", row->kind, v);
            return 0;
        case RXT_VAL_PROSE:
        case RXT_VAL_RAW:
        case RXT_VAL_CASE:
            return 0;
        case RXT_VAL_TOKEN:
        case RXT_VAL_LINE:
        case RXT_VAL_LIST:
        case RXT_VAL_PAIR:
        case RXT_VAL_SUBJECT:
        case RXT_VAL_QUALIFIED:
            if (!*v)
                return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                                "'%s' needs a value (its shape is '%s')",
                                row->kind, pcrec_rxt_value_name(row->value));
            return 0;
    }
    return 0;
}

/* Is `needle` (length `nlen`) one of `set`'s space-separated words? */
static int word_in_set(const char *set, const char *needle, size_t nlen)
{
    const char *s = set;
    while (*s) {
        while (*s == ' ') s++;
        const char *w = s;
        while (*s && *s != ' ') s++;
        if ((size_t)(s - w) == nlen && !strncmp(w, needle, nlen)) return 1;
    }
    return 0;
}

/* The set the file declared for `key`, or NULL. */
static const RxtVocab *vocab_lookup(const RxtP *p, const char *key, size_t klen)
{
    const size_t k = pcrec_names_get(&p->vocab_at, key, klen, NULL);
    return k == SIZE_MAX ? NULL : &p->vocab[k];
}

/* Records the set `members` that line `line` declares for `key`. The schema's
 * `unique-by first-word` refused a second line for one key before this. */
static void vocab_add(RxtP *p, const char *key, const char *members, size_t line)
{
    const size_t n = p->vocab_at.n;
    if (n == p->vocabcap) {
        const size_t nc = n ? 2 * n : 8;
        RxtVocab *nv = pcrec_arena_alloc(p->arena, nc * sizeof *nv);
        if (n) memcpy(nv, p->vocab, n * sizeof *nv);
        p->vocab = nv; p->vocabcap = nc;
    }
    p->vocab[n] = (RxtVocab){ members, line };
    pcrec_names_add(p->arena, &p->vocab_at, key, strlen(key), n);
}

/* `closed`'s membership test for ONE (selector, value) pair. The FORMAT
 * members come from the clause's own remaining words; with none, the set is
 * whatever a `vocabulary <selector>` line declared, and with no such line
 * the key is FREE — §2.15's compatibility rule, which is what keeps this
 * production purely additive. */
static int closed_check(RxtP *p, size_t line, const char *kind,
                        const char *sel, size_t sellen,
                        const char *fmt_members,
                        const char *val, size_t vlen)
{
    if (*fmt_members) {
        if (word_in_set(fmt_members, val, vlen)) return 0;
        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                        "'%s' value '%.*s' is not in the closed set for "
                        "'%.*s' (declared here: %s)",
                        kind, (int)vlen, val, (int)sellen, sel, fmt_members);
    }
    const RxtVocab *vo = vocab_lookup(p, sel, sellen);
    if (!vo) return 0;            /* free vocabulary — §2.15's own rule */
    if (word_in_set(vo->members, val, vlen)) return 0;
    return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                    "'%s' value '%.*s' is not in the '%.*s' vocabulary "
                    "declared on line %zu (%s)",
                    kind, (int)vlen, val, (int)sellen, sel, vo->line,
                    vo->members);
}

/* `closed` over a whole row's value, in the two forms the `.def` header
 * declares: a per-ROW selector, and `per-key` for a LIST of `key=value`
 * items whose OWN key selects the set. A `qualified-line`'s value is
 * checked at its QUALIFIER, because a qualified line's first component is
 * what the shape exists to name. */
static int closed_apply(RxtP *p, const RxtSchemaRow *row, size_t line,
                        const char *arg, size_t arglen, const char *v)
{
    const char *sel = arg;
    size_t sellen = 0;
    while (sellen < arglen && arg[sellen] != ' ') sellen++;
    const char *members = arg + sellen;
    while (*members == ' ' && (size_t)(members - arg) < arglen) members++;
    size_t mlen = arglen - (size_t)(members - arg);
    char mbuf[128];
    if (mlen >= sizeof mbuf) mlen = sizeof mbuf - 1;
    memcpy(mbuf, members, mlen);
    mbuf[mlen] = 0;

    if (sellen == 7 && !strncmp(sel, "per-key", 7)) {
        /* each `key=value` item carries its own set */
        const char *q = v;
        while (*q) {
            while (*q == ' ' || *q == ',' || *q == '\t') q++;
            if (!*q) break;
            const char *item = q;
            while (*q && *q != ' ' && *q != ',' && *q != '\t') q++;
            const char *eq = memchr(item, '=', (size_t)(q - item));
            if (!eq) continue;    /* a BARE label is keyless, never checked */
            if (closed_check(p, line, row->kind, item, (size_t)(eq - item),
                             "", eq + 1, (size_t)(q - eq - 1)) != 0)
                return -1;
        }
        return 0;
    }

    const char *val = v;
    size_t vlen = strlen(v);
    if (row->value == RXT_VAL_QUALIFIED) {
        /* A qualified line's QUALIFIER is its first token, space-
         * delimited — `under <convention> <case-line>`, §2.17's own
         * production. There is no colon in the spelling; the first
         * version of this read stopped at one and would have taken a
         * colon inside a SUBJECT as the qualifier's end. */
        vlen = 0;
        while (val[vlen] && val[vlen] != ' ' && val[vlen] != '\t') vlen++;
    }
    return closed_check(p, line, row->kind, sel, sellen, mbuf, val, vlen);
}

/* `under`'s KEY TUPLE — the ONE named parser-code exception §2.25.3
 * records, and its reason is that three of the four components
 * (convention, subject, kind, startpos) live INSIDE the value rather than
 * on lines of their own. `value: qualified-line` already means this parser
 * decomposes the value, so the components are in hand at the site that has
 * them; a declared extractor would be a second description of a
 * decomposition performed anyway. A SECOND `qualified-line` production with
 * a different key is D77's trigger to make it declarative.
 *
 * The tuple is rendered as ONE string with a separator no component can
 * contain, so the comparison is a `strcmp` and the refusal can print it. */
static const char *under_key(Arena *a, const char *v)
{
    /* `under <convention> <case-line>` — SPACE-SEPARATED, no colon
     * (format_design §2.17's own production, and the spelling both
     * harness legs implement: leg B's arm has no colon and leg C REFUSES
     * the colon form by name). The first token is the qualifier and the
     * rest of the line is an UNCHANGED `m`/`n`/`ms`/`ns`/`mc` line.
     *
     * The first version of this function read the convention with
     * `strchr(v, ':')`, which on the real spelling found no colon, left
     * the convention EMPTY and slid the whole tuple one component left —
     * so two `under` lines differing only in SUBJECT or in STARTPOS were
     * refused as duplicates while the refusing fixture still went red for
     * an unrelated reason. Found by the spec lane MEASURING the
     * production against all three legs rather than reading it.
     *
     * The tuple takes the convention, the case kind, the startpos when
     * written, and the quoted subject; everything after the subject is
     * the EXPECTATION, which is the thing two `under` lines are allowed
     * to disagree about only by being two different keys. */
    const char *conv = v;
    size_t convlen = 0;
    while (conv[convlen] && conv[convlen] != ' ' && conv[convlen] != '\t')
        convlen++;
    const char *rest = skip_ws(conv + convlen);

    const char *kind = rest;
    size_t kindlen = 0;
    while (kind[kindlen] && kind[kindlen] != ' ' && kind[kindlen] != '\t')
        kindlen++;
    const char *q = skip_ws(kind + kindlen);
    const char *sp = q;
    size_t splen = 0;
    while (isdigit((unsigned char)sp[splen])) splen++;
    if (splen) q = skip_ws(sp + splen);
    const char *subj = q;
    size_t subjlen = 0;
    if (*subj == '"') {
        subjlen = 1;
        while (subj[subjlen]) {
            if (subj[subjlen] == '\\' && subj[subjlen + 1]) { subjlen += 2; continue; }
            if (subj[subjlen] == '"') { subjlen++; break; }
            subjlen++;
        }
    } else {
        while (subj[subjlen] && subj[subjlen] != ' ' && subj[subjlen] != '\t')
            subjlen++;
    }

    size_t n = convlen + kindlen + splen + subjlen + 8;
    char *out = pcrec_arena_alloc(a, n);
    snprintf(out, n, "%.*s\x01%.*s\x01%.*s\x01%.*s",
             (int)convlen, conv, (int)kindlen, kind,
             (int)splen, sp, (int)subjlen, subj);
    return out;
}

/* ---- the condition grammar `<field> <op> [value]` ---------------------
 *
 * ONE reader for `required-if` and `forbidden-if`, because they share the
 * grammar and differ only in which OUTCOME the condition governs — which is
 * exactly why they are two kinds and not one kind with a negated operator
 * (§2.25.3). `parent` is the one reserved field name; every other field
 * names a SIBLING ROW in this scope. */
/* Evaluates one `<field> <op> [value]` condition (shared by
 * required-if/forbidden-if, see the banner above) against frame `f`: `field`
 * is either the reserved word `parent` or a sibling row's kind in this scope;
 * `op` is `present`/`==`/`!=`. An absent field satisfies no comparison but
 * `present` itself. */
static int cond_holds_one(const RxtFrame *f, const RxtSchemaRow *rowbase,
                          size_t nrows, const char *arg, size_t arglen)
{
    const char *fld = arg;
    size_t fldlen = 0;
    while (fldlen < arglen && fld[fldlen] != ' ') fldlen++;
    const char *op = fld + fldlen;
    while ((size_t)(op - arg) < arglen && *op == ' ') op++;
    size_t oplen = 0;
    while ((size_t)(op - arg) + oplen < arglen && op[oplen] != ' ') oplen++;
    const char *want = op + oplen;
    while ((size_t)(want - arg) < arglen && *want == ' ') want++;
    size_t wantlen = arglen - (size_t)(want - arg);

    const char *have = NULL;
    if (fldlen == 6 && !strncmp(fld, "parent", 6)) {
        have = pcrec_rxt_scope_name(f->parent);
    } else {
        for (size_t i = 0; i < nrows; i++) {
            if (rowbase[i].scope != f->scope) continue;
            if (strlen(rowbase[i].kind) != fldlen ||
                strncmp(rowbase[i].kind, fld, fldlen)) continue;
            if (f->seen[i]) have = f->val[i] ? f->val[i] : "";
            break;
        }
    }

    if (oplen == 7 && !strncmp(op, "present", 7)) return have != NULL;
    if (!have) return 0;          /* an absent field satisfies no comparison */
    int eq = strlen(have) == wantlen && !strncmp(have, want, wantlen);
    if (oplen == 2 && !strncmp(op, "==", 2)) return eq;
    if (oplen == 2 && !strncmp(op, "!=", 2)) return !eq;
    return 0;
}

/* Evaluates a condition that may JOIN several `<field> <op> [value]`
 * conjuncts with ` and ` ([FINDINGS] B0, findings design §0.10): it holds
 * when every conjunct holds. ` and ` is never a legal field, operator or
 * compared value (all three are single words), so the split is exact. */
static int cond_holds(const RxtFrame *f, const RxtSchemaRow *rowbase,
                      size_t nrows, const char *arg, size_t arglen)
{
    const char *end = arg + arglen;
    const char *s = arg;
    for (;;) {
        const char *cut = NULL;
        for (const char *q = s; q + 5 <= end; q++)
            if (!strncmp(q, " and ", 5)) { cut = q; break; }
        const char *stop = cut ? cut : end;
        if (!cond_holds_one(f, rowbase, nrows, s, (size_t)(stop - s)))
            return 0;
        if (!cut) return 1;
        s = cut + 5;
    }
}

/* EVERY CONSTRAINT THAT RANGES OVER A SCOPE, EVALUATED WHEN THE SCOPE
 * CLOSES. `close_line` is the line that closed it (or the last line of the
 * file), which is where a MISSING-line refusal has to point: there is no
 * offending line to blame, so it blames the record. */
static int frame_constraints(RxtP *p, const RxtFrame *f,
                             const RxtSchemaRow *rowbase, size_t nrows,
                             size_t close_line)
{
    for (size_t i = 0; i < nrows; i++) {
        const RxtSchemaRow *row = &rowbase[i];
        if (row->scope != f->scope || !*row->constraints) continue;
        const char *cur = row->constraints;
        RxtConstraintKind k;
        const char *arg;
        size_t arglen;
        int rc;
        while ((rc = pcrec_rxt_constraint_next(&cur, &k, &arg, &arglen)) != 0) {
            if (rc < 0)
                return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, close_line,
                                "internal: '%s' carries a constraint clause "
                                "naming no known kind", row->kind);
            switch (k) {
                case RXT_C_REQUIRED:
                    if (!f->seen[i])
                        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, close_line,
                                        "a %s needs a '%s' line",
                                        pcrec_rxt_scope_noun(f->scope),
                                        row->kind);
                    break;
                case RXT_C_REQUIRED_IF:
                    if (!f->seen[i] && cond_holds(f, rowbase, nrows, arg, arglen))
                        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, close_line,
                                        "a %s must carry '%s' when %.*s",
                                        pcrec_rxt_scope_noun(f->scope),
                                        row->kind, (int)arglen, arg);
                    break;
                case RXT_C_FORBIDDEN_IF:
                    if (f->seen[i] && cond_holds(f, rowbase, nrows, arg, arglen))
                        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, f->seen[i],
                                        "a %s may not carry '%s' when %.*s",
                                        pcrec_rxt_scope_noun(f->scope),
                                        row->kind, (int)arglen, arg);
                    break;
                case RXT_C_EXACTLY_ONE_OF: {
                    /* Evaluated ONCE per clause and not once per member row:
                     * every member carries the same clause, so counting from
                     * the clause's own word list keeps one answer. */
                    size_t have = 0, first = 0;
                    const char *s = arg;
                    while ((size_t)(s - arg) < arglen) {
                        while ((size_t)(s - arg) < arglen && *s == ' ') s++;
                        const char *w = s;
                        while ((size_t)(s - arg) < arglen && *s != ' ') s++;
                        size_t wlen = (size_t)(s - w);
                        if (!wlen) break;
                        for (size_t j = 0; j < nrows; j++) {
                            if (rowbase[j].scope != f->scope) continue;
                            if (strlen(rowbase[j].kind) != wlen ||
                                strncmp(rowbase[j].kind, w, wlen)) continue;
                            if (f->seen[j]) { have++; if (!first) first = j + 1; }
                            break;
                        }
                    }
                    if (i + 1 != first && have) break;   /* one report only */
                    if (have != 1)
                        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, close_line,
                                        "a %s needs exactly one of %.*s (it "
                                        "has %zu)",
                                        pcrec_rxt_scope_noun(f->scope),
                                        (int)arglen, arg, have);
                    break;
                }
                case RXT_C_CLOSED:
                case RXT_C_UNIQUE_BY:
                case RXT_C_FUNCTIONAL_BINDING:
                case RXT_C_NKINDS:
                    break;        /* per-LINE constraints; see line_constraints */
            }
        }
    }
    return 0;
}

/* The two constraints whose subject is a LINE. `closed` could be evaluated
 * at the close with the others and deliberately is not: its refusal names an
 * offending VALUE, and a value has a line. */
static int line_constraints(RxtP *p, RxtFrame *f, const RxtSchemaRow *row,
                            size_t line, const char *v)
{
    const char *cur = row->constraints;
    RxtConstraintKind k;
    const char *arg;
    size_t arglen;
    int rc;
    while ((rc = pcrec_rxt_constraint_next(&cur, &k, &arg, &arglen)) != 0) {
        if (rc < 0)
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "internal: '%s' carries a constraint clause "
                            "naming no known kind", row->kind);
        if (k == RXT_C_CLOSED) {
            if (closed_apply(p, row, line, arg, arglen, v) != 0) return -1;
            continue;
        }
        if (k != RXT_C_UNIQUE_BY) continue;

        const char *key;
        if (arglen == 9 && !strncmp(arg, "under-key", 9)) {
            key = under_key(p->arena, v);
        } else if (arglen == 10 && !strncmp(arg, "first-word", 10)) {
            size_t n = 0;
            while (v[n] && v[n] != ' ' && v[n] != '\t') n++;
            key = arena_strndup(p->arena, v, n);
        } else {
            key = v;              /* `value` — the whole trimmed value */
        }
        /* The stored key is PREFIXED with the row's own kind, so two rows
         * carrying `unique-by` in one scope cannot collide with each
         * other's keys — a uniqueness rule is per row, not per scope. */
        size_t need = strlen(row->kind) + 1 + strlen(key) + 1;
        char *full = pcrec_arena_alloc(p->arena, need);
        snprintf(full, need, "%s\x01%s", row->kind, key);

        const size_t had = f->ukey.n;
        const size_t first = pcrec_names_add(p->arena, &f->ukey, full, need - 1,
                                             line);
        if (f->ukey.n == had)
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "duplicate '%s': its %.*s repeats one already "
                            "given on line %zu", row->kind,
                            (int)arglen, arg, first);
    }
    return 0;
}

/* ---- [DD-13b.W23.4] the four `#section` record pushes -----------------
 *
 * Each mirrors `row_push`'s own growable-array shape exactly (arena-owned,
 * doubling capacity), so there is one pattern for "a section array that
 * grows" rather than four independently-invented ones. */

/* Appends a zero-initialized RxtProv to `src->provs`, growing the arena-backed
 * array (doubling from 8) as needed -- row_push's own shape, for the #section
 * provenance record. */
static RxtProv *prov_push(Arena *a, RxtSource *src)
{
    if (src->nprovs == src->provcap) {
        size_t cap = src->provcap ? src->provcap * 2 : 8;
        RxtProv *nv = pcrec_arena_alloc(a, cap * sizeof *nv);
        if (src->nprovs) memcpy(nv, src->provs, src->nprovs * sizeof *nv);
        src->provs = nv;
        src->provcap = cap;
    }
    RxtProv *r = &src->provs[src->nprovs++];
    memset(r, 0, sizeof *r);
    return r;
}

/* Appends a zero-initialized RxtVariant to `src->variants`, growing (doubling
 * from 8) as needed -- the #section variant record. */
static RxtVariant *variant_push(Arena *a, RxtSource *src)
{
    if (src->nvariants == src->variantcap) {
        size_t cap = src->variantcap ? src->variantcap * 2 : 8;
        RxtVariant *nv = pcrec_arena_alloc(a, cap * sizeof *nv);
        if (src->nvariants) memcpy(nv, src->variants, src->nvariants * sizeof *nv);
        src->variants = nv;
        src->variantcap = cap;
    }
    RxtVariant *r = &src->variants[src->nvariants++];
    memset(r, 0, sizeof *r);
    return r;
}

/* Appends a zero-initialized RxtCase to `src->cases`, growing (doubling from
 * 32) as needed -- the #section cases record. */
static RxtCase *case_push(Arena *a, RxtSource *src)
{
    if (src->ncases == src->casecap) {
        size_t cap = src->casecap ? src->casecap * 2 : 32;
        RxtCase *nv = pcrec_arena_alloc(a, cap * sizeof *nv);
        if (src->ncases) memcpy(nv, src->cases, src->ncases * sizeof *nv);
        src->cases = nv;
        src->casecap = cap;
    }
    RxtCase *r = &src->cases[src->ncases++];
    memset(r, 0, sizeof *r);
    return r;
}

/* Appends a zero-initialized RxtAux to `src->auxes`, growing (doubling from
 * 16) as needed -- the #section aux record. */
static RxtAux *aux_push(Arena *a, RxtSource *src)
{
    if (src->nauxes == src->auxcap) {
        size_t cap = src->auxcap ? src->auxcap * 2 : 16;
        RxtAux *nv = pcrec_arena_alloc(a, cap * sizeof *nv);
        if (src->nauxes) memcpy(nv, src->auxes, src->nauxes * sizeof *nv);
        src->auxes = nv;
        src->auxcap = cap;
    }
    RxtAux *r = &src->auxes[src->nauxes++];
    memset(r, 0, sizeof *r);
    return r;
}

/* [DD-13b.W23.4] reads a PROVENANCE or VARIANT frame's own value for
 * `name`, the same (scope, kind-name) match `cond_holds` above already
 * does for a constraint's own field reference — one lookup shape, two
 * customers, so the two cannot read a field differently. Returns NULL for
 * a field never seen; `f->val[i]` itself is never NULL once `f->seen[i]`
 * is set (empty string is the "seen but blank" case, PROSE's own empty
 * form). */
static const char *frame_field(const RxtFrame *f, const RxtSchemaRow *rowbase,
                               size_t nrows, const char *name)
{
    size_t nlen = strlen(name);
    for (size_t i = 0; i < nrows; i++) {
        if (rowbase[i].scope != f->scope) continue;
        if (strlen(rowbase[i].kind) != nlen || strncmp(rowbase[i].kind, name, nlen))
            continue;
        return f->seen[i] ? (f->val[i] ? f->val[i] : "") : NULL;
    }
    return NULL;
}

/* [DD-13b.W23.4] a closing PROVENANCE or VARIANT frame becomes ONE
 * `#section` row — called from `RXT_CLOSE_FRAME` after `frame_constraints`
 * has already passed, so a record missing a `required` field never reaches
 * here at all. [FINDINGS] B2: a DATA frame's declarations are kept on its
 * block. [KNOW-SRC] K3: a BUNDLE frame's `description` is kept on its
 * `analysis` row. A no-op for every other scope (CONFIG/FILE frames close through
 * the same macro and carry nothing to report). */
static void close_section_frame(Arena *a, RxtSource *src,
                                const RxtSchemaRow *rowbase, size_t nrows,
                                const RxtFrame *f)
{
    if (f->scope == RXT_SCOPE_PROVENANCE) {
        RxtProv *r = prov_push(a, src);
        r->line = f->open_line;
        r->block_line = f->row ? f->row->line : 0;
        r->block_name = f->row ? f->row->name : NULL;
        r->source        = frame_field(f, rowbase, nrows, "source");
        r->url           = frame_field(f, rowbase, nrows, "url");
        r->ref           = frame_field(f, rowbase, nrows, "ref");
        r->retrieved     = frame_field(f, rowbase, nrows, "retrieved");
        r->license       = frame_field(f, rowbase, nrows, "license");
        r->license_note  = frame_field(f, rowbase, nrows, "license-note");
        r->fidelity      = frame_field(f, rowbase, nrows, "fidelity");
        r->adaptation    = frame_field(f, rowbase, nrows, "adaptation");
        r->attribution   = frame_field(f, rowbase, nrows, "attribution");
        r->bytes         = frame_field(f, rowbase, nrows, "bytes");
        r->sha256        = frame_field(f, rowbase, nrows, "sha256");
        r->data_kind     = f->data_kind;
        r->data_line     = f->data_line;
        if (f->data_kind) {   /* [WINDOW-E1] a data block's own stanza */
            RxtFindBlock *fb = &src->fblocks[f->fbi];
            fb->prov_source   = r->source;
            fb->prov_bytes    = r->bytes;
            fb->prov_fidelity = r->fidelity;
        }
    } else if (f->scope == RXT_SCOPE_DATA) {
        /* [FINDINGS] B2: a data block's DECLARATIONS, for
         * `--list-analysis`'s `declarations` section (design §5.2). */
        RxtFindBlock *fb = &src->fblocks[f->fbi];
        fb->encoding = frame_field(f, rowbase, nrows, "encoding");
        fb->question = frame_field(f, rowbase, nrows, "question");
        fb->reader   = frame_field(f, rowbase, nrows, "reader");
        fb->analyzer = frame_field(f, rowbase, nrows, "analyzer");
    } else if (f->scope == RXT_SCOPE_BUNDLE && f->row) {
        /* [KNOW-SRC] K3: a bundle's own `description` (as written; prose, so
         * untrimmed or block-scalar), for the analysis kind's canonical and
         * decoded views. `--list-source` reports a row's `description` for
         * pattern rows only, so this moves no dump. */
        f->row->description = frame_field(f, rowbase, nrows, "description");
    } else if (f->scope == RXT_SCOPE_VARIANT) {
        RxtVariant *r = variant_push(a, src);
        r->line = f->open_line;
        r->block_line = f->row ? f->row->line : 0;
        r->block_name = f->row ? f->row->name : NULL;
        r->testee = f->open_value;
        r->kind        = frame_field(f, rowbase, nrows, "kind");
        r->text        = frame_field(f, rowbase, nrows, "text");
        r->groups      = frame_field(f, rowbase, nrows, "groups");
        r->note        = frame_field(f, rowbase, nrows, "note");
        r->unsupported = frame_field(f, rowbase, nrows, "unsupported");
    }
}

/* [DD-13b.W23.4] is `kind` one of the nine real CASE-kind spellings? An
 * `under` line's wrapped case-line is free text until this says so — the
 * schema has already routed us here on the OUTER `under` row alone, so
 * nothing has checked that its tail actually names a real kind. */
static int is_case_kind(const char *kind)
{
    static const char *const k[] = {
        "m", "n", "ms", "ns", "mc", "mg", "gu", "g", "gp"
    };
    for (size_t i = 0; i < sizeof k / sizeof *k; i++)
        if (!strcmp(kind, k[i])) return 1;
    return 0;
}

/* [DD-13b.W23.4] parses a CASE-kind line's BODY (everything after the kind
 * word) into `c`. Best-effort and STRUCTURAL only — see `RxtCase`'s own
 * comment: a shape this does not recognise leaves the corresponding field
 * NULL rather than raising anything. `rest` points at (or past) the
 * separating whitespace right after the kind word. */
static void parse_case_body(const char *rest, const char *kind, RxtCase *c,
                            Arena *a)
{
    const char *s = skip_ws(rest);

    /* `ms`/`ns` carry an explicit startpos BEFORE the subject; `m`/`n`/`mc`/
     * `gu` are all "search from byte offset 0" (rxt_format.md's own words
     * for each), so their startpos is the implicit constant. `g`/`gp` have
     * no startpos of their own — see the field's comment in internal.h. */
    if (!strcmp(kind, "ms") || !strcmp(kind, "ns")) {
        const char *w = s;
        while (isdigit((unsigned char)*s)) s++;
        if (s > w) c->startpos = arena_strndup(a, w, (size_t)(s - w));
        s = skip_ws(s);
    } else if (!strcmp(kind, "m") || !strcmp(kind, "n") || !strcmp(kind, "mc") ||
               !strcmp(kind, "mg") || !strcmp(kind, "gu")) {
        c->startpos = "0";
    }

    /* `gu`'s own code word precedes ITS subject; every other subject-
     * bearing kind's subject comes first (there is nothing before it). */
    if (!strcmp(kind, "gu")) {
        const char *w = s;
        while (*s && !isspace((unsigned char)*s)) s++;
        if (s > w) c->giveup = arena_strndup(a, w, (size_t)(s - w));
        s = skip_ws(s);
    }

    /* `g`/`gp` carry NO subject at all — they attach to a preceding `m`/
     * `ms` case and read a `<slot>` in the subject's place, below. */
    int has_subject = strcmp(kind, "g") && strcmp(kind, "gp");
    if (has_subject) {
        if (*s == '@') {
            /* `@file:"path"` — the ONE spelling `docs/spec/rxt_format.md`'s
             * "Named subjects" section defines; anything else past '@' is
             * left unrecognised (subject/subject_form stay NULL) rather
             * than guessed at. */
            static const char pfx[] = "@file:";
            size_t plen = sizeof pfx - 1;
            if (!strncmp(s, pfx, plen) && s[plen] == '"') {
                c->subject_form = "file";
                const char *q = s + plen + 1;
                const char *qs = q;
                while (*q && *q != '"') { if (*q == '\\' && q[1]) q++; q++; }
                c->subject = arena_strndup(a, qs, (size_t)(q - qs));
                s = *q ? q + 1 : q;
            } else {
                while (*s && !isspace((unsigned char)*s)) s++;
            }
        } else if (*s == '"') {
            /* the quoted text, INCLUDING its quotes, AS WRITTEN — `lib`'s
             * own "recorded, never decoded" convention one production
             * over: the escapes inside are the format's, not a second
             * vocabulary this parser must understand to report the field. */
            c->subject_form = "inline";
            const char *qs = s;
            const char *q = s + 1;
            while (*q && *q != '"') { if (*q == '\\' && q[1]) q++; q++; }
            if (*q == '"') q++;
            c->subject = arena_strndup(a, qs, (size_t)(q - qs));
            s = q;
        }
        s = skip_ws(s);
        /* `[as <id>] [sha256 <hex64>]`, independently optional, `as`
         * before `sha256` when both are written. */
        if (!strncmp(s, "as", 2) && isspace((unsigned char)s[2])) {
            s = skip_ws(s + 2);
            const char *w = s;
            while (*s && !isspace((unsigned char)*s)) s++;
            c->subject_id = arena_strndup(a, w, (size_t)(s - w));
            s = skip_ws(s);
        }
        if (!strncmp(s, "sha256", 6) &&
            (isspace((unsigned char)s[6]) || !s[6])) {
            s = skip_ws(s + 6);
            const char *w = s;
            while (*s && !isspace((unsigned char)*s)) s++;
            c->sha256 = arena_strndup(a, w, (size_t)(s - w));
            s = skip_ws(s);
        }
    }

    /* the KIND-SPECIFIC TAIL. */
    if (!strcmp(kind, "m") || !strcmp(kind, "ms")) {
        const char *w = s;
        while (isdigit((unsigned char)*s)) s++;
        if (s > w) c->start = arena_strndup(a, w, (size_t)(s - w));
        s = skip_ws(s);
        w = s;
        while (isdigit((unsigned char)*s)) s++;
        if (s > w) c->end = arena_strndup(a, w, (size_t)(s - w));
    } else if (!strcmp(kind, "mc") || !strcmp(kind, "mg")) {
        const char *w = s;
        while (isdigit((unsigned char)*s)) s++;
        if (s > w) c->count = arena_strndup(a, w, (size_t)(s - w));
    } else if (!strcmp(kind, "g") || !strcmp(kind, "gp")) {
        const char *w = s;
        while (isdigit((unsigned char)*s)) s++;
        if (s > w) c->slot = arena_strndup(a, w, (size_t)(s - w));
        s = skip_ws(s);
        w = s;
        if (*s == '-') s++;
        while (isdigit((unsigned char)*s)) s++;
        if (s > w) c->start = arena_strndup(a, w, (size_t)(s - w));
        s = skip_ws(s);
        w = s;
        if (*s == '-') s++;
        while (isdigit((unsigned char)*s)) s++;
        if (s > w) c->end = arena_strndup(a, w, (size_t)(s - w));
    }
    /* `n`/`ns`/`gu` have no further tail. */
}

/* ---- [DD-13b.W23.3] a WRAPPED one-line value (`children: prose` on a row
 * whose own `value` is NOT prose) ---------------------------------------
 *
 * S1's attachment says the indented lines under such a row ARE that line's
 * value; S3's `|` region is the form that applies when the value shape is
 * PROSE too. `vocabulary` is the one row in this build where the two differ
 * — a long closed set wraps (§2.15) — so the join is a SPACE and each
 * continuation line is trimmed, because the value is a LIST of words and a
 * newline inside one would make a member nobody can write.
 *
 * The EXTENT is `read_prose_region`'s, deliberately shared rather than
 * re-derived: two spellings of "where does a continuation end" is exactly
 * the drift S3 was declared to remove. */
/* Joins `first` (the opener line's own tail) with every following indented
 * continuation line, space-separated and trimmed, up to read_prose_region's
 * own extent rule (blank/comment/dedent) -- the wrapped-value form for a row
 * whose declared `value` is not itself prose (see the banner above). Advances
 * `*i` to the last consumed line; the caller's loop does the increment. */
static int read_wrapped_value(RxtP *p, RxtLines *L, size_t *i,
                              size_t opener_indent, const char *first,
                              const char **out)
{
    size_t end = *i + 1;
    while (end < L->n) {
        size_t ind = 0;
        RxtLineClass c = line_class(L->v[end], &ind);
        if (c == LC_BLANK || c == LC_COMMENT) break;
        if (c == LC_CONTENT && ind <= opener_indent) break;
        end++;
    }
    if (end == *i + 1) { *out = first; return 0; }

    size_t total = strlen(first) + 1;
    for (size_t k = *i + 1; k < end; k++) total += strlen(L->v[k]) + 1;
    char *buf = pcrec_arena_alloc(p->arena, total + 1);
    size_t at = strlen(first);
    memcpy(buf, first, at);
    for (size_t k = *i + 1; k < end; k++) {
        const char *ln = skip_ws(L->v[k]);
        size_t len = strlen(ln);
        while (len && (ln[len - 1] == ' ' || ln[len - 1] == '\t')) len--;
        if (!len) continue;
        buf[at++] = ' ';
        memcpy(buf + at, ln, len);
        at += len;
    }
    buf[at] = 0;
    *out = buf;
    *i = end - 1;                     /* caller's loop does the ++ */
    return 0;
}

/* `oracle <engine-ref>[/<version>]` (§2.9, widened at W23 from a bare
 * engine name). pcrec KNOWS no oracles, so this validates the SHAPE and
 * resolves nothing: an engine ref is an identifier and a version is a
 * dotted/hyphenated run after a single `/`. Naming an oracle pcrec cannot
 * reach is a labelled skip in the harness, never a refusal here. */
static int oracle_ref_ok(RxtP *p, size_t line, const char *v)
{
    /* `oracle none <reason>` is the SECOND spelling (§2.9), and it is not
     * an engine-ref at all: it declares a counted, PRINTED skip and
     * carries the reason as rest-of-line prose. R-RXT-7's obligation
     * rides it (an exclusion still owes an upstream_issues entry), which
     * is why the reason is required rather than optional — a skip with
     * no stated reason is the silent pass the production exists to
     * replace. */
    if (!strncmp(v, "none", 4) && (v[4] == ' ' || v[4] == '\t')) {
        if (!*skip_ws(v + 4))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'oracle none' needs a reason (the skip is "
                            "counted and PRINTED, and an exclusion owes an "
                            "upstream_issues.md entry)");
        return 0;
    }
    if (!strcmp(v, "none"))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'oracle none' needs a reason after it");
    const char *slash = strchr(v, '/');
    /* THE ENGINE HALF IS A `defname`, NOT AN `ident`, for the reason
     * `variant`'s testee name is: real engine names are hyphenated slugs
     * (`pcre2-dfa`, `pcre2-interp`), and a grammar that admits a testee
     * called `pcre2-dfa` while refusing an ORACLE called `pcre2-dfa`
     * would be two answers to one question. pcrec resolves neither. */
    size_t nlen = slash ? (size_t)(slash - v) : strlen(v);
    char *nm = arena_strndup(p->arena, v, nlen);
    if (!defname_ok(nm))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'oracle' wants an engine reference, optionally "
                        "'/<version>' (got '%s')", v);
    if (!slash) return 0;
    if (!slash[1])
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'oracle %s' has a '/' with no version after it", v);
    for (const char *q = slash + 1; *q; q++)
        if (!isalnum((unsigned char)*q) && *q != '.' && *q != '-' && *q != '_')
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'oracle' version '%s' wants letters, digits, "
                            "'.', '-' or '_'", slash + 1);
    return 0;
}

/* A `tag` LIST: each item is a BARE LABEL or a `key=value` with NO
 * WHITESPACE in either half (§2.15, and r58 R3 which REMOVED the quoted
 * `tag-prose` alternative — a tag value is one word, and a sentence lives
 * in `variant note` where its own production is). A bare label is KEYLESS
 * and therefore never vocabulary-checked; `closed per-key` above says so by
 * skipping items with no `=`. */
static int tag_list_ok(RxtP *p, size_t line, const char *v)
{
    const char *q = v;
    size_t nitem = 0;
    while (*q) {
        while (*q == ' ' || *q == '\t' || *q == ',') q++;
        if (!*q) break;
        const char *item = q;
        while (*q && *q != ' ' && *q != '\t' && *q != ',') q++;
        size_t len = (size_t)(q - item);
        const char *eq = memchr(item, '=', len);
        size_t klen = eq ? (size_t)(eq - item) : len;
        if (!ident_ok_n(item, klen))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'tag' item '%.*s' is not a label or "
                            "key=value (a key is a letter or '_' then "
                            "letters, digits or '_')", (int)len, item);
        if (eq && eq + 1 == item + len)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'tag' item '%.*s' has a '=' with no value",
                            (int)len, item);
        nitem++;
    }
    if (!nitem)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line, "'tag' needs at least one "
                        "label or key=value item");
    return 0;
}

/* ---- [DD-13b.W23.3] `pattern-esc`'s DECODER, and it is pcrec's ONCE ----
 *
 * The format's OWN subject escape vocabulary and no second vocabulary
 * (format_design §2.19; `docs/spec/rxt_format.md`'s escape table). The
 * `--pattern-esc` CLI flag routes an operand through THIS function, so the
 * CLI, `--source` and `--list-source` decode identically by construction
 * rather than by three tables that agree today.
 *
 * `\x00` IS REFUSED BY NAME AND THE NAME IS K9. `pcrec_compile` takes no
 * pattern length, so a NUL-bearing pattern would compile as its prefix and
 * report success — the same silent-wrong-artifact trap the whole-file NUL
 * refusal closes for a `pattern` line. Expressing a NUL pattern is a KNOWN
 * LIMIT with a named owner and a stated lifting trigger, not a silence. */
/* Decodes a `pattern-esc` double-quoted operand into an arena-owned byte
 * string, through the format's ONE escape vocabulary (\" \\ \n \t \r \f \v
 * \xHH -- see the banner above for why the CLI, --source and --list-source all
 * route through this one function). Writes an error into `err`/`errsz` and
 * returns -1 for a bad quote, an unescaped quote, a trailing backslash, a
 * malformed \x, or \x00 (refused by name, K9 -- a NUL-bearing pattern would
 * otherwise compile as its own prefix). */
int pcrec_rxt_decode_escaped(const char *v, Arena *a, const char **out,
                             char *err, size_t errsz)
{
    size_t n = strlen(v);
    if (n < 2 || v[0] != '"' || v[n - 1] != '"') {
        snprintf(err, errsz, "an escaped pattern is double-quoted text "
                 "(got '%s')", v);
        return -1;
    }
    const char *s = v + 1;
    size_t len = n - 2;
    char *buf = pcrec_arena_alloc(a, len + 1);
    size_t at = 0;
    for (size_t i = 0; i < len; i++) {
        if (s[i] != '\\') {
            if (s[i] == '"') {
                snprintf(err, errsz, "an unescaped '\"' ends the quoted text "
                         "(write \\\" for a literal quote)");
                return -1;
            }
            buf[at++] = s[i];
            continue;
        }
        if (i + 1 >= len) {
            snprintf(err, errsz, "a trailing backslash escapes nothing");
            return -1;
        }
        char c = s[++i];
        switch (c) {
            case '"':  buf[at++] = '"';  break;
            case '\\': buf[at++] = '\\'; break;
            case 'n':  buf[at++] = '\n'; break;
            case 't':  buf[at++] = '\t'; break;
            case 'r':  buf[at++] = '\r'; break;
            case 'f':  buf[at++] = '\f'; break;
            case 'v':  buf[at++] = '\v'; break;
            case 'x': {
                if (i + 2 >= len || !isxdigit((unsigned char)s[i + 1]) ||
                    !isxdigit((unsigned char)s[i + 2])) {
                    snprintf(err, errsz, "'\\x' wants exactly two hex digits");
                    return -1;
                }
                char hx[3] = { s[i + 1], s[i + 2], 0 };
                long b = strtol(hx, NULL, 16);
                i += 2;
                if (b == 0) {
                    snprintf(err, errsz,
                             "'\\x00' is refused (K9): the compile entry takes "
                             "no pattern length, so a NUL-bearing pattern "
                             "compiles as its prefix and reports success. "
                             "Lifts with rx_info.pattern_len");
                    return -1;
                }
                buf[at++] = (char)b;
                break;
            }
            default:
                snprintf(err, errsz, "unknown escape '\\%c' (the vocabulary is "
                         "\\\" \\\\ \\n \\t \\r \\f \\v \\xHH)", c);
                return -1;
        }
    }
    buf[at] = 0;
    *out = buf;
    return 0;
}

/* `config <name> [from a,b]` and its indented body. */
static int parse_config(RxtP *p, RxtSource *src, RxtLines *L, size_t *i,
                        RxtRow **out)
{
    size_t line = *i + 1;
    const char *v = line_value(L->v[*i]);
    char name[RXT_CONFIG_NAME_MAX + 1];
    const char *e = v;
    while (*e && !isspace((unsigned char)*e)) e++;
    size_t nlen = (size_t)(e - v);
    if (!nlen)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line, "'config' needs a name");
    /* [DD-13b.W1.1 r46sem finding 8] A DISTINCT DIAGNOSTIC NAMING THE CAP.
     * This used to fall into the SAME "needs a name" message a genuinely
     * missing name gets — which tells an author with a too-long name a
     * FALSE thing about their line (it has a name; it is too long), worse
     * than no message at all. docs/spec/limits.md carries the 128-byte
     * identifier cap this and the two `target` fields below share. */
    if (nlen >= sizeof name)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'config' name is too long (%zu bytes, max %zu)",
                        nlen, sizeof name - 1);
    memcpy(name, v, nlen); name[nlen] = 0;
    if (!ident_ok(name))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'config' name '%s' is not an identifier", name);

    RxtRow *r = row_push(p, src, RXT_DECL_CONFIG, line);
    r->name = arena_strdup(p->arena, name);

    const char *rest = skip_ws(e);
    if (*rest) {
        if (strncmp(rest, "from", 4) || !isspace((unsigned char)rest[4]))
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "'config %s' takes only 'from <list>' after its "
                            "name (got '%s')", name, rest);
        const char *list = skip_ws(rest + 4);
        if (!config_list_ok(list))
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "'config %s from' needs a comma-separated config "
                            "list (got '%s')", name, list);
        r->from_list = rtrim_ws(p->arena, list);
    }

    /* duplicate config names are a tier-2 refusal naming BOTH sites
     * (w1_impl §1.3) — a namespace collision the author can only fix if
     * they are told where the other one is. */
    const size_t k = pcrec_names_add(&src->arena, &src->config_rows, r->name,
                                     strlen(r->name), src->nrows - 1);
    if (k != src->nrows - 1)
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "duplicate config name '%s' (already declared "
                            "on line %zu)", name, src->rows[k].line);

    /* THE BODY IS NO LONGER READ HERE. Until W23.1 this function
     * consumed its own indented continuation, with its own idea of what a
     * body line may be and its own vocabulary table; now S1 ATTACHES those
     * lines and the schema says which are legal in the `config` scope. The
     * function's job shrank to the HEADER, which is what "the schema
     * decides where structure begins and ends" costs a production that
     * used to decide for itself. `*i` is left ON the header line. */
    *out = r;
    return 0;
}

/* `target <prefix> = <definition> [with c1,c2]`. PARSED, never built:
 * W1.1 resolves no definition and emits no artifact (§7.3). The
 * definition name is checked to be an identifier and nothing more —
 * "no such definition" is W1.2's refusal, because W1.1 has no definition
 * set to search. */
static int parse_target(RxtP *p, RxtSource *src, RxtLines *L, size_t *i)
{
    size_t line = *i + 1;
    const char *v = line_value(L->v[*i]);
    const char *eq = strchr(v, '=');
    if (!eq)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'target' wants '<prefix> = <definition>' (no '=' on "
                        "the line)");
    char prefix[RXT_TARGET_PREFIX_MAX + 1];
    const char *pe = eq;
    while (pe > v && isspace((unsigned char)pe[-1])) pe--;
    size_t plen = (size_t)(pe - v);
    /* [DD-13b.W1.3] `target = <definition>` — THE PREFIX OMITTED MEANS
     * "derive it from the definition name". It is the exporter's form: a
     * bench set's ids carry `-`, a C prefix cannot, and writing the
     * mapping out by hand 33 times is 33 chances to write it differently
     * once. An EMPTY left side is now this shorthand and no longer the
     * "needs a prefix" refusal; a left side that is present is checked
     * exactly as before, so nothing an author already wrote changes
     * meaning.
     *
     * It does not repeal format_design §2.7's "every other file builds
     * nothing unless it says so": this IS the file saying so. A `name`d
     * block alone still declares a definition and builds nothing. */
    int derived = (plen == 0);
    prefix[0] = 0;
    const char *gap = derived ? "" : " ";   /* 'target =' or 'target p =' */
    if (!derived) {
        /* [DD-13b.W1.1 r46sem finding 8] see parse_config's twin above: a
         * distinct diagnostic naming the cap, not the "needs a prefix"
         * message a genuinely missing prefix gets. */
        if (plen >= sizeof prefix)
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'target' prefix is too long (%zu bytes, max %zu)",
                            plen, sizeof prefix - 1);
        memcpy(prefix, v, plen); prefix[plen] = 0;
        if (!ident_ok(prefix))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'target' prefix '%s' is not an identifier (it "
                            "becomes the generated symbols' prefix)", prefix);
    }

    const char *rest = skip_ws(eq + 1);
    char def[RXT_TARGET_DEF_MAX + 1];
    const char *de = rest;
    while (*de && !isspace((unsigned char)*de)) de++;
    size_t dlen = (size_t)(de - rest);
    if (!dlen)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'target %s%s=' needs a definition name", prefix, gap);
    /* [DD-13b.W1.1 r46sem finding 8] see the two twins above. */
    if (dlen >= sizeof def)
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'target %s%s=' definition name is too long (%zu "
                        "bytes, max %zu)", prefix, gap, dlen, sizeof def - 1);
    memcpy(def, rest, dlen); def[dlen] = 0;
    /* [DD-13b.W1.3] `defname_ok`: a target names a DEFINITION, which is a
     * file-namespace name and may carry `-`/`.`. The PREFIX above stays an
     * identifier — it is what the emitted symbols are built from. */
    if (!defname_ok(def))
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'target %s' definition name '%s' is not a definition "
                        "name (a letter or '_' then letters, digits, '_', '-' "
                        "or '.')",
                        derived ? "=" : prefix, def);
    if (derived) {
        pcrec_rxt_prefix_from_name(def, prefix, sizeof prefix);
        if (!ident_ok(prefix))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'target = %s' cannot derive a prefix: '%s' is not "
                            "an identifier even with '-' and '.' mapped to "
                            "'_'", def, prefix);
    }

    RxtRow *r = row_push(p, src, RXT_DECL_TARGET, line);
    r->name = arena_strdup(p->arena, prefix);
    r->value = arena_strdup(p->arena, def);

    const char *tail = skip_ws(de);
    if (*tail) {
        if (strncmp(tail, "with", 4) || !isspace((unsigned char)tail[4]))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'target %s' takes only 'with <list>' after the "
                            "definition (got '%s')", prefix, tail);
        const char *list = skip_ws(tail + 4);
        if (!config_list_ok(list))
            return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                            "'target %s with' needs a comma-separated config "
                            "list (got '%s')", prefix, list);
        r->with_list = rtrim_ws(p->arena, list);
    }

    /* [DD-13b.W1.3] THE COLLISION REFUSAL, and the mapping made it reachable
     * from two DIFFERENT names. `a-b` and `a.b` are distinct definitions and
     * both map to `a_b`; before the mapping the only way to collide was to
     * write one prefix twice, so naming the prefix alone was a complete
     * answer. It is not any more — a reader shown only `a_b` cannot tell
     * which two of their names produced it — so the diagnostic names BOTH
     * definitions when they differ, and keeps the old sentence when they do
     * not. Two shapes, one check, because they are one collision.
     *
     * MEASURED (2026-09-03, over every `patterns` directory under
     * `/home/duxevents/pcrec-bench/bench`): across the bench's 90 ids the mapping
     * produces exactly one collision, `floor`, and it is CROSS-SET (each of
     * the four sets carries its own `floor.rx`) — so no single-set export
     * collides, and the refusal fires exactly where sets are merged, which
     * is where it should. */
    const RxtRow *mine = &src->rows[src->nrows - 1];
    const size_t k = pcrec_names_add(&src->arena, &src->target_rows, mine->name,
                                     strlen(mine->name), src->nrows - 1);
    if (k != src->nrows - 1) {
            if (strcmp(src->rows[k].value, def) != 0)
                return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                                "definitions '%s' and '%s' (line %zu) both map "
                                "to target prefix '%s'; a name's '-'/'.' "
                                "become '_', so give one an explicit prefix",
                                def, src->rows[k].value, src->rows[k].line,
                                prefix);
            return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                            "duplicate target prefix '%s' (already declared "
                            "on line %zu)", prefix, src->rows[k].line);
        }
    return 0;
}

/* A `config … from` CYCLE is the visited set of the expansion walk, not a
 * separate pass (w1_impl §1.5). W1.1 does not materialise the composition
 * (the dump is AS-WRITTEN), so what runs here is the walk's REACHABILITY
 * half alone: every named config exists, and no chain returns to its
 * start. The refusal names the cycle's members, per §1.3's table. */
static RxtRow *config_by_name(RxtSource *src, const char *name, size_t len)
{
    const size_t i = pcrec_names_get(&src->config_rows, name, len, NULL);
    return i == SIZE_MAX ? NULL : &src->rows[i];
}

/* Walks a `config ... from` chain's REACHABILITY (the composition itself is
 * never materialised, per the comment above): refuses a cycle (naming every
 * member from the closing point) or a nesting depth past RXT_FROM_NEST_MAX,
 * and refuses a `from` name that names no config declared in this file.
 * `stack[0..depth)` is the path taken so far.
 *
 * `clean[i]` is 1 + the greatest depth at which row `i` has been walked
 * without a refusal, 0 if never. A config reached again no deeper is not
 * walked again: nothing under it can refuse (a clean subtree holds no cycle,
 * and depth only fails deeper), so the first refusal is unchanged and the
 * work is bounded by RXT_FROM_NEST_MAX walks per `from` edge. Without it two
 * `from` names per level doubled the work at each level ([K213]). */
static int config_walk(RxtP *p, RxtSource *src, RxtRow *r,
                       RxtRow **stack, size_t depth, size_t *clean,
                       size_t *walks)
{
    for (size_t d = 0; d < depth; d++) {
        if (stack[d] != r) continue;
        /* name every member from the point the cycle closes */
        char members[512];
        size_t at = 0;
        for (size_t k = d; k < depth && at + 1 < sizeof members; k++) {
            int w = snprintf(members + at, sizeof members - at, "%s -> ",
                             stack[k]->name);
            /* snprintf returns what it WOULD have written; letting that
             * past `at` would make the next `sizeof members - at` wrap to
             * an enormous size_t and hand snprintf a bogus bound. */
            if (w < 0) break;
            at += (size_t)w;
            if (at >= sizeof members) { at = sizeof members - 1; break; }
        }
        snprintf(members + at, sizeof members - at, "%s", r->name);
        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, r->line,
                        "'config %s from' is a cycle: %s", r->name, members);
    }
    if (depth >= RXT_FROM_NEST_MAX)
        return rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, r->line,
                        "'config %s from' nests more than %d deep",
                        r->name, RXT_FROM_NEST_MAX);
    const size_t at_row = (size_t)(r - src->rows);
    if (clean[at_row] > depth) return 0;
    ++*walks;
    stack[depth] = r;
    if (!r->from_list) { clean[at_row] = depth + 1; return 0; }
    const char *s = r->from_list;
    while (*s) {
        s = skip_ws(s);
        const char *start = s;
        while (*s && *s != ',' && !isspace((unsigned char)*s)) s++;
        RxtRow *dep = config_by_name(src, start, (size_t)(s - start));
        if (!dep)
            return rxt_fail(p, RXTD_VALUE_SHAPE, r->line,
                            "'config %s from' names '%.*s', which is not a "
                            "config declared in this file", r->name,
                            (int)(s - start), start);
        if (config_walk(p, src, dep, stack, depth + 1, clean, walks) != 0)
            return -1;
        s = skip_ws(s);
        if (*s == ',') s++;
    }
    clean[at_row] = depth + 1;
    return 0;
}

/* [DD-13b.W23.3a] Forward declarations: `include`'s resolution runs INSIDE
 * `pcrec_rxt_source_parse` below (§1.10.2 rule 2 — resolution must be
 * visible to `--list-source`, which never calls `pcrec_rxt_source_resolve`),
 * but the three helpers it needs are defined further down, in `lib`'s own
 * "path resolution" section, where they have lived since W1.2. Moving them
 * would be a bigger diff for no reason; declaring them here is the smaller
 * one. */
static bool path_is_file(Arena *a, const RxtAsk *by, const char *p);
static const char *path_dir(Arena *a, const char *path);
static const char *include_path(Arena *a, RxtSource *from, const char *value);
static const char *reach_real(Arena *a, const char *path);

/* ------------------------------------------------------------- the entry */

/* Reads `path` and returns its `.rxt` HEAD as written — every `lib`/
 * `name`/`target`/`config` row plus every pattern block, in file order —
 * or NULL with `err` filled. Touches no OTHER filesystem path (no `lib`
 * resolution, no composition): that is `pcrec_rxt_source_resolve`'s job,
 * kept separate so `--list-source`'s dump stays a pure function of this
 * one file's bytes. Runs before any `Ctx` exists, so every error is
 * RETURNED rather than raised through `pcrec_ctx_fail` — see the file header for
 * why. The structure layer (S0-S3, the attachment stack `st` below) is the
 * dispatch; `rxt_schema.def`'s rows say what is legal where. */
/* [FINDINGS] B1: a BUFFER to parse in place of a file (see `RxtP.buf`). */
typedef struct {
    const char  *text;
    size_t       len;
} RxtBufIn;

static RxtSource *parse_src(const char *path, const RxtAsk *by, pcrec_error *err,
                            bool fragment, const RxtBufIn *bin,
                            const RxtSource *first, int *why);

/* `realpath(3)`'s malloc'd answer, held by `a` from the moment it exists, or
 * NULL with `errno` set where the path names nothing. */
static const char *rxt_realpath(Arena *a, const RxtAsk *by, const char *path)
{
    void **slot = pcrec_arena_hold(a);
    errno = 0;
    *slot = realpath(path, NULL);
    const KsThere there = pcrec_ks_there(*slot != NULL);
    if (there.is == KS_NOT_KNOWN) rxt_unread(a, by, path, there.why);
    return *slot;
}

/* [INLINE-C] stage 3 THE PIN (inline_c.md §5.3): splits an `include`/`lib`
 * value AS WRITTEN into its path reference (`"path"`, or `<store>` where
 * `close` admits it) and an optional `sha256 <hex64>` after it, the one
 * content-pin spelling the format has (§1.6¶7's: keyword then value,
 * exactly 64 hex digits, either case). `*path` is the reference with its
 * delimiters, `*pin` the digits as written or NULL. A value with no closing
 * delimiter is returned whole as the path (the caller's own shape check
 * names it); anything after the path but a well-formed pin is refused by
 * value shape. 0, or -1 with the refusal raised. */
static int path_pin(RxtP *p, size_t line, const char *kind, const char *v,
                    const char **path, const char **pin)
{
    *path = v;
    *pin = NULL;
    const char close = v[0] == '"' ? '"' : v[0] == '<' ? '>' : 0;
    const char *e = close ? strchr(v + 1, close) : NULL;
    if (!e || !e[1]) return 0;
    const char *rest = skip_ws(e + 1);
    if (rest == e + 1) return 0;          /* `"a"b`: the shape check's */
    if (tok_is(rest, "sha256")) {
        const char *h = skip_ws(rest + 6);
        size_t n = 0;
        while (isxdigit((unsigned char)h[n])) n++;
        if (h != rest + 6 && n == 64 && !h[n]) {
            *path = arena_strndup(p->arena, v, (size_t)(e + 1 - v));
            *pin = h;
            return 0;
        }
        return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                        "'%s' pin wants 'sha256' then exactly 64 hex digits "
                        "(got '%s')", kind, rest);
    }
    return rxt_fail(p, RXTD_VALUE_SHAPE, line,
                    "'%s' takes a path and at most 'sha256 <hex64>' after it "
                    "(got '%s')", kind, rest);
}

/* Why a run over `a` that was reading `path` came back false, said in `err`:
 * what the one that gave up said, or that memory ran out. */
static void source_lost(const Arena *a, const char *path, pcrec_error *err)
{
    RxtP p = { .path = path, .err = err };
    rxt_fail(&p, RXTD_VALUE_SHAPE, 0, "out of memory reading .rxt source file");
    if (a->said) snprintf(err->msg, sizeof err->msg, "%s", a->said);
}

/* The fragments read for one entry file, and for the `lib` files whose
 * closure shares the set: each file once, however many lines name it
 * ([K217]). `entry_cycle` says one of them includes the entry file itself;
 * another entry would have to read that file as a fragment, so such a set is
 * not shared. */
struct RxtFrags {
    Arena       arena;
    PcrecNames  at;            /* file_key -> index in `v` */
    RxtSource **v;
    size_t      n, cap;
    bool        entry_cycle;
};

/* The identity of the file spelled `cand` with real path `rp`, `*len` bytes:
 * the real path, and after a NUL the directory the file's own `include` and
 * `lib` lines resolve in when `cand` is a symlink from another one. A
 * symlink with no real path to be had is its own key (`reach_real`). */
static const char *file_key(Arena *a, const RxtAsk *by, const char *cand,
                            const char *rp, size_t *len)
{
    struct stat st;
    *len = strlen(rp);
    const KsThere there = pcrec_ks_there(lstat(cand, &st) == 0);
    if (there.is == KS_NOT_KNOWN) rxt_unread(a, by, cand, there.why);
    if (there.is == KS_NOT_THERE || !S_ISLNK(st.st_mode) || !strcmp(cand, rp))
        return rp;
    const char *own = path_dir(a, cand);
    const char *dir = rxt_realpath(a, by, *own ? own : ".");
    if (!dir) return rp;
    const size_t nd = strlen(dir), base = (size_t)(strrchr(rp, '/') - rp);
    char *key = pcrec_arena_alloc(a, *len + 1 + nd);
    memcpy(key, rp, *len + 1);
    memcpy(key + *len + 1, dir, nd);
    if (nd != base || memcmp(dir, rp, nd) != 0) *len += 1 + nd;
    return key;
}

/* [FINDINGS] B0 (r2 M-B3): reads every fragment `entry`'s `include` lines
 * reach, depth first in line order, into `fr`, and points each row at its
 * file. A fragment holds pattern blocks and `include` lines and nothing else
 * (format_design §2.5): one holding any other file-level line refuses the
 * entry, named by the fragment's own file:line, and ONLY that refusal
 * propagates; a fragment broken in another way stays leg B's [resolution]
 * class, whose rule 3 lets the entry's own body still run
 * (docs/spec/rxt_format.md). A file already in `fr` is not read again: it
 * was read to its end or is on the current chain (a cycle), and either way
 * nothing below it can refuse that has not refused already. A file's own
 * refusal comes after its earlier `include` lines, as if each were read at
 * its line. The walk's stack is `up`/`cur` in the sources. -1 with `err`
 * filled when the entry or the fragment rule refused, else 0. A fragment that
 * could not be read is neither: it goes to `fr->arena`'s landing. */
static int read_fragments(RxtSource *entry, RxtFrags *fr, pcrec_error *err)
{
    const char *self = NULL;     /* asked at the first `include` line: a buffer
                                  * has none, and names no file */
    const size_t had = fr->n;
    size_t lines = 0;
    int rc = entry->failed ? -1 : 0;
    entry->up = NULL;
    entry->cur = 0;
    for (RxtSource *s = entry; s; ) {
        if (s->cur == s->nrows) {
            if (s->refusal) { *err = *s->refusal; rc = -1; break; }
            s = s->up;
            continue;
        }
        RxtRow *r = &s->rows[s->cur++];
        if (r->kind != RXT_DECL_INCLUDE) continue;
        if (!lines++) self = rxt_realpath(&fr->arena, NULL, entry->path);
        if (self && !strcmp(self, r->name)) {
            fr->entry_cycle = true;
            r->file = entry;
            continue;
        }
        const RxtAsk by = { s->path, r->line };
        const char *cand = include_path(&fr->arena, s, r->value);
        size_t klen;
        const char *key = file_key(&fr->arena, &by, cand, r->name, &klen);
        const size_t k = pcrec_names_add(&fr->arena, &fr->at, key, klen, fr->n);
        if (k < fr->n) { r->file = fr->v[k]; continue; }

        if (fr->n == fr->cap) {   /* the room first: `f` is `fr`'s at once */
            fr->cap = fr->cap ? 2 * fr->cap : 8;
            RxtSource **v = pcrec_arena_alloc(&fr->arena, fr->cap * sizeof *v);
            if (fr->n) memcpy(v, fr->v, fr->n * sizeof *v);
            fr->v = v;
        }
        pcrec_error ferr = { 0 };
        int why;
        RxtSource *f = parse_src(cand, &by, &ferr, true, NULL, NULL, &why);
        if (!f)
            pcrec_arena_lose(&fr->arena, why, arena_strdup(&fr->arena, ferr.msg));
        fr->v[fr->n++] = f;
        r->file = f;
        f->up = s;
        f->cur = 0;
        s = f;
    }
    if (lines) pcrec_walk_trace("fragread", (int)(fr->n - had), (long long)lines);
    return rc;
}

/* `read_fragments` as a `pcrec_arena_run` body. */
typedef struct {
    RxtSource   *src;
    RxtFrags    *fr;
    pcrec_error *err;
    int          rc;
} FragJob;
static void frag_body(void *ud)
{
    FragJob *j = ud;
    j->rc = read_fragments(j->src, j->fr, j->err);
}

/* Reads an entry file (or `bin`), or the library the line `by` names (its own
 * lines from `first` when that is not NULL), and its fragments, into `shared` when it is
 * not NULL, else into a set the source owns. NULL with `err` filled, and
 * `*why` (NULL: not asked): 0 when the file was read and is refused for what
 * it holds or lacks, else the `errno` it or a fragment could not be read for,
 * which is no answer about the file. */
static RxtSource *parse_entry(const char *path, const RxtAsk *by, pcrec_error *err,
                              const RxtBufIn *bin, const RxtSource *first,
                              RxtFrags *shared, int *why)
{
    pcrec_error local;
    int unasked;
    if (!err) err = &local;
    if (!why) why = &unasked;
    RxtSource *src = parse_src(path, by, err, false, bin, first, why);
    if (!src) return NULL;
    if (!shared) shared = src->frags = calloc(1, sizeof *shared);
    if (shared) {
        FragJob j = { .src = src, .fr = shared, .err = err };
        if (pcrec_arena_run(&shared->arena, frag_body, &j)) {
            if (j.rc == 0) return src;
            pcrec_rxt_source_free(src);
            return NULL;
        }
        *why = shared->arena.why;
        source_lost(&shared->arena, path, err);
    } else {
        *why = ENOMEM;
        source_lost(&(Arena){ 0 }, path, err);
    }
    pcrec_rxt_source_free(src);
    return NULL;
}

RxtSource *pcrec_rxt_source_parse(const char *path, pcrec_error *err, int *why)
{
    return parse_entry(path, NULL, err, NULL, NULL, NULL, why);
}

RxtSource *pcrec_rxt_source_parse_buf(const char *name, const char *text,
                                      size_t len, pcrec_error *err, int *why)
{
    RxtBufIn bin = { text, len };
    return parse_entry(name, NULL, err, &bin, NULL, NULL, why);
}

/* One `parse_src`, as a `pcrec_arena_run` body over the source's arena. */
typedef struct {
    RxtSource      *src;
    const char     *path;
    const RxtAsk   *by;
    pcrec_error    *err;
    bool            fragment;
    const RxtBufIn *bin;
    const RxtSource *first;      /* the read to take the lines from, or NULL */
} ParseJob;
static void parse_lines(RxtSource *src, const char *path, const RxtAsk *by,
                        pcrec_error *err, bool fragment, const RxtBufIn *bin);
static void relink_lines(RxtSource *src, const char *path, const RxtAsk *by,
                         pcrec_error *err, const RxtSource *first);
static void parse_body(void *ud)
{
    const ParseJob *j = ud;
    if (j->first) relink_lines(j->src, j->path, j->by, j->err, j->first);
    else parse_lines(j->src, j->path, j->by, j->err, j->fragment, j->bin);
}

/* Parses one file's own lines, opening no other file but to see that an
 * `include` names one. A source whose lines refuse comes back too, `failed`
 * set and `err` filled, holding the rows before the refusal: the fragments
 * its earlier `include` lines name are still read (`read_fragments`). A
 * refusal by the fragment rule (`fragment`: no file-level line but
 * `include`) is kept in `refusal`. `bin` non-NULL is BUFFER MODE
 * ([FINDINGS] B1): `path` is then only the name diagnostics cite. NULL only
 * where it could not be read (K227, K234): `*why` is then the `errno`, else 0,
 * and `err` says so. `first` non-NULL is this same file, read before through
 * another link: nothing is opened (`relink_lines`). */
static RxtSource *parse_src(const char *path, const RxtAsk *by, pcrec_error *err,
                            bool fragment, const RxtBufIn *bin,
                            const RxtSource *first, int *why)
{
    err->msg[0] = 0;
    err->pos = 0;
    *why = 0;

    RxtSource *src = calloc(1, sizeof *src);
    if (!src) {
        *why = ENOMEM;
        source_lost(&(Arena){ 0 }, path, err);
        return NULL;
    }
    ParseJob j = { src, path, by, err, fragment, bin, first };
    if (pcrec_arena_run(&src->arena, parse_body, &j)) return src;
    *why = src->arena.why;
    source_lost(&src->arena, path, err);
    pcrec_rxt_source_free(src);
    return NULL;
}

/* The real path of the file the `include` value `v` names on line `line` of
 * `src`, whose next row it is, or NULL with the refusal raised.
 *
 * A second `include` of the SAME resolved real path is a refusal naming BOTH
 * sites (`format_design.md` §2.5) — the closure-wide rule's own slice that ONE
 * file's own parse can decide without walking anything else (two DIFFERENT
 * spellings inside this file that resolve to the SAME real path). The
 * transitive, cross-file half of the rule is legs B and C's, over the closures
 * they walk. */
static const char *include_real(RxtP *p, RxtSource *src, size_t line, const char *v)
{
    const char *cand = include_path(&src->arena, src, v);
    const RxtAsk here = { src->path, line };
    if (!path_is_file(&src->arena, &here, cand)) {
        rxt_fail(p, RXTD_VALUE_SHAPE, line,
                 "'include %s' names no readable file (looked "
                 "for %s)", v, cand);
        return NULL;
    }
    const char *rp = rxt_realpath(&src->arena, &here, cand);
    if (!rp) {
        rxt_fail(p, RXTD_VALUE_SHAPE, line,
                 "'include %s' could not be resolved: %s", v,
                 strerror(errno));
        return NULL;
    }
    const size_t k = pcrec_names_add(&src->arena, &src->include_rows, rp,
                                     strlen(rp), src->nrows);
    if (k != src->nrows) {
        rxt_fail(p, RXTD_SCHEMA_CONSTRAINT, line,
                 "'include %s' names the same file as line "
                 "%zu's 'include %s'", v, src->rows[k].line,
                 src->rows[k].value);
        return NULL;
    }
    return rp;
}

/* The lines of a file read before, `first`, as the link `path` from another
 * directory gives them, into the empty `src`: the same rows, their text and
 * their digest from that one read (K255), but each `include` line resolved
 * beside the link, as if the file were read there. `first` outlives `src`. */
static void relink_lines(RxtSource *src, const char *path, const RxtAsk *by,
                         pcrec_error *err, const RxtSource *first)
{
    RxtP p = { .path = path, .arena = &src->arena, .err = err, .by = by };
    src->path = arena_strdup(&src->arena, path);
    memcpy(src->sha256, first->sha256, sizeof src->sha256);
    src->first_pattern_line = first->first_pattern_line;
    src->rowcap = first->nrows;
    src->rows = pcrec_arena_alloc(&src->arena, first->nrows * sizeof *src->rows);
    for (; src->nrows < first->nrows; src->nrows++) {
        RxtRow *r = &src->rows[src->nrows];
        *r = first->rows[src->nrows];
        if (r->kind != RXT_DECL_INCLUDE) continue;
        r->file = NULL;
        r->name = include_real(&p, src, r->line, r->value);
        if (!r->name) { src->failed = true; return; }
    }
    pcrec_walk_trace("relink", (int)src->nrows, (long long)src->nrows);
}

/* `parse_src`'s lines, into the empty `src`. */
static void parse_lines(RxtSource *src, const char *path, const RxtAsk *by,
                        pcrec_error *err, bool fragment, const RxtBufIn *bin)
{
    src->path = arena_strdup(&src->arena, path);

    RxtP p = { .path = path, .arena = &src->arena, .err = err, .failed = 0,
               .fragment = fragment,
               .buf = bin ? bin->text : NULL, .buflen = bin ? bin->len : 0,
               .digest = src->sha256, .by = by };
    RxtLines L = { 0 };
    if (slurp_lines(&p, &L) != 0) goto fail;

    RxtRow *block = NULL;             /* the open pattern block, if any */

    /* THE ATTACHMENT STACK, arena-backed and grown rather than capped. S1
     * already required one — a reader must know which enclosing level a
     * lesser indent closes back to — so the OPEN SUBTREE marks one frame
     * and adds no memory the layer did not already carry. It needs no
     * limit of its own: each level costs at least one more leading space,
     * so the depth is bounded by the line it is reached on. */
    RxtFrame *st = NULL;
    size_t ndepth = 0, depthcap = 0;
    size_t nrows = pcrec_rxt_schema_nrows();
    const RxtSchemaRow *rowbase = pcrec_rxt_schema_rows(NULL);

#define RXT_PUSH_FRAME(IND, SCOPE, BASE, TREE, ROW)                        \
    do {                                                                   \
        if (ndepth == depthcap) {                                          \
            size_t nc = depthcap ? depthcap * 2 : 8;                       \
            RxtFrame *nv = pcrec_arena_alloc(&src->arena, nc * sizeof *nv);      \
            if (ndepth) memcpy(nv, st, ndepth * sizeof *nv);               \
            st = nv; depthcap = nc;                                        \
        }                                                                  \
        memset(&st[ndepth], 0, sizeof st[ndepth]);                         \
        st[ndepth].indent = (IND);                                         \
        st[ndepth].scope  = (SCOPE);                                       \
        st[ndepth].base   = (BASE);                                        \
        st[ndepth].parent = ndepth ? st[ndepth - 1].scope                  \
                                   : RXT_SCOPE_NSCOPES;                    \
        st[ndepth].tree   = (TREE);                                        \
        st[ndepth].row    = (ROW);                                         \
        st[ndepth].seen   = pcrec_arena_alloc(&src->arena, nrows * sizeof(size_t)); \
        st[ndepth].val    = pcrec_arena_alloc(&src->arena, nrows * sizeof(char *)); \
        ndepth++;                                                          \
    } while (0)

/* A frame CLOSES when a lesser indent pops it, when a new group replaces
 * its contents, when a BLANK line or a COMMENT closes every attachment
 * (S0), and at end of file — FOUR sites, one helper, because the
 * scope-ranging constraints have to be answered at every one of them or a
 * record missing a `required` line at the foot of a file goes unreported.
 *
 * [O-29 FIX, 2026-09-16] The blank/comment site is the one this comment
 * used to leave out, and the omission was not editorial: the code itself
 * skipped the macro there, closing every open frame with a raw `ndepth =
 * 1` reset instead of calling it. S0's own rule ("a BLANK and a COMMENT
 * each close every open attachment") is silent about WHAT closing an
 * attachment costs — `frame_constraints` re-checked, and for a
 * PROVENANCE/VARIANT frame, `close_section_frame` pushing its
 * `#section` row — and a bare `ndepth = 1` pays neither. A provenance or
 * variant sub-block that is the last content before a blank line or a
 * comment (which is how two `pattern` blocks are ordinarily separated)
 * closed silently, exit 0, its record never pushed — pcrec-bench's O-29.
 * The fix is not a fifth mechanism: it is this same macro, called in a
 * loop exactly like the dedent-pop and EOF sites already do. */
#define RXT_CLOSE_FRAME(F, LINE)                                            \
    do {                                                                    \
        if (!(F)->tree) {                                                   \
            if (frame_constraints(&p, (F), rowbase, nrows, (LINE)) != 0)    \
                goto fail;                                                  \
            if ((F)->scope == RXT_SCOPE_DATA &&                             \
                fblock_close_check(&p, &src->fblocks[(F)->fbi]) != 0)       \
                goto fail;                                                  \
            close_section_frame(&src->arena, src, rowbase, nrows, (F));    \
        }                                                                   \
    } while (0)

    RXT_PUSH_FRAME(0, RXT_SCOPE_FILE, RXT_SCOPE_FILE, 0, NULL);

    /* the immediately preceding CONTENT line, which is the only line a
     * deeper one may attach to (S1) */
    size_t last_indent = 0;
    int last_was_content = 0;
    const RxtSchemaRow *last_row = NULL;
    RxtRow *last_rxtrow = NULL;
    /* [DD-13b.W23.4] the most recently DISPATCHED row's own line and value
     * — refreshed on every schema-dispatched line (below), so whichever
     * row a following indented line attaches under, these two are ITS
     * opener's own facts, never a stale earlier one's. `cur_route` is the
     * `frames-buffer=` route live for the CURRENT pattern block, reset at
     * every new block; `last_aux_line` is the line of the most recently
     * emitted `#section aux` row, which an aux tree's own deeper push
     * reads as its `parent_line` (see the S1 tree-continuation site). */
    size_t last_row_line = 0;
    const char *last_row_value = NULL;
    const char *cur_route = "default";
    size_t last_aux_line = 0;

    for (size_t i = 0; i < L.n; i++) {
        const char *l = L.v[i];
        size_t line = i + 1;
        size_t indent = 0;
        RxtLineClass lc = line_class(l, &indent);

        /* S0: a WHITESPACE-ONLY line is INERT, a BLANK and a COMMENT each
         * close every open attachment and return to indent 0.
         *
         * [O-29 FIX] "close every open attachment" is RXT_CLOSE_FRAME's
         * fourth site (see its own comment above), not a bare depth
         * reset: every frame between here and the file level is popped
         * through the SAME macro the dedent-pop while loop and the EOF
         * loop use, top-down, so a PROVENANCE/VARIANT frame still open
         * at a blank line or a comment gets its `constraints` checked
         * and its `#section` row pushed exactly as it would at any
         * other closing site. */
        if (lc == LC_WS) continue;
        if (lc == LC_BLANK || lc == LC_COMMENT) {
            while (ndepth > 1) {
                RXT_CLOSE_FRAME(&st[ndepth - 1], line);
                ndepth--;
            }
            last_was_content = 0;
            last_row = NULL;
            last_rxtrow = NULL;
            continue;
        }

        /* §1.6.1a narrowing (4), TAKEN: indentation is SPACES. A tab in
         * the indentation region is refused BY NAME rather than silently
         * counted, because the two spellings have no agreed depth and a
         * file mixing them has no defined tree under any depth rule. A tab
         * inside a VALUE is still data and is untouched. */
        if (l[indent] == '\t') {
            rxt_fail(&p, RXTD_STRUCTURE, line,
                     "indentation is spaces; this line is indented with a "
                     "TAB (a tab inside a value is still data, but a tab "
                     "in the indentation has no agreed depth)");
            goto fail;
        }

        /* ---- S1: ATTACHMENT ---- */
        if (last_was_content && indent > last_indent) {
            /* a CHILD of the line above. What may be indented under a
             * kind is the `children` column and nothing else. */
            if (st[ndepth - 1].tree) {
                /* [DD-13b.W23.4] a DEEPER tree level — this frame's own
                 * `#section aux` accounting is inherited from the frame
                 * that was just open (now `st[ndepth - 2]`, the push
                 * below having not yet run): `parent_line` is the line of
                 * the aux row most recently emitted (which is exactly the
                 * row this new, deeper level attaches under — S1's own
                 * invariant), `depth` and `consumer` descend from the
                 * parent frame unchanged. */
                size_t pdepth = st[ndepth - 1].depth;
                const char *pconsumer = st[ndepth - 1].consumer;
                RXT_PUSH_FRAME(indent, RXT_SCOPE_NSCOPES, RXT_SCOPE_NSCOPES,
                               1, NULL);
                st[ndepth - 1].depth = pdepth + 1;
                st[ndepth - 1].open_line = last_aux_line;
                st[ndepth - 1].consumer = pconsumer;
            } else if (last_row && pcrec_rxt_schema_open_subtree(last_row)) {
                /* [DD-13b.W23.4] the FIRST tree level, opened directly off
                 * an `ext` line: `open_line`/`consumer` come from that
                 * line's own facts, captured when it was dispatched
                 * (`last_row_line`/`last_row_value`), not from this
                 * child's. */
                RXT_PUSH_FRAME(indent, RXT_SCOPE_NSCOPES, RXT_SCOPE_NSCOPES,
                               1, last_rxtrow);
                st[ndepth - 1].depth = 1;
                st[ndepth - 1].open_line = last_row_line;
                st[ndepth - 1].consumer = last_row_value;
            } else {
                RxtSchemaScope cs = pcrec_rxt_schema_child_scope(last_row);
                if (cs == RXT_SCOPE_NSCOPES) {
                    if (last_row)
                        rxt_fail(&p, RXTD_STRUCTURE, line,
                                 "indented line continues nothing ('%s' "
                                 "takes no continuation)", last_row->kind);
                    else
                        rxt_fail(&p, RXTD_STRUCTURE, line,
                                 "indented line continues nothing (the "
                                 "declaration above it takes no "
                                 "continuation)");
                    goto fail;
                }
                RXT_PUSH_FRAME(indent, cs, cs, 0, last_rxtrow);
                /* [DD-13b.W23.4] a PROVENANCE or VARIANT sub-block: its
                 * own opener line/value, for `close_section_frame` to
                 * report as `line`/`testee` once the frame closes. A
                 * no-op cost for CONFIG/DATA child frames, which read
                 * neither field. */
                st[ndepth - 1].open_line = last_row_line;
                st[ndepth - 1].open_value = last_row_value;
                st[ndepth - 1].open_kind = last_row->kind;
                if (cs == RXT_SCOPE_DATA)
                    st[ndepth - 1].fbi = fblock_push(&src->arena, src,
                                                     last_row_line,
                                                     last_rxtrow,
                                                     last_row->kind);
                if (ndepth >= 2 && st[ndepth - 2].scope == RXT_SCOPE_DATA) {
                    st[ndepth - 1].data_kind = st[ndepth - 2].open_kind;
                    st[ndepth - 1].data_line = st[ndepth - 2].open_line;
                    st[ndepth - 1].fbi = st[ndepth - 2].fbi;
                }
            }
        } else {
            while (ndepth > 1 && indent < st[ndepth - 1].indent) {
                RXT_CLOSE_FRAME(&st[ndepth - 1], line);
                ndepth--;
            }
            if (indent != st[ndepth - 1].indent) {
                /* [DD-13b.W23.3] THIS BRANCH HELD THREE DIFFERENT MISTAKES
                 * UNDER ONE SENTENCE, and splitting them is the finding
                 * rather than the tidying. "Indented line continues
                 * nothing (the declaration above it takes no
                 * continuation)" is TRUE of the case one arm up — a
                 * deeper indent under a childless kind — and false here
                 * in two distinct ways:
                 *
                 *   (a) NOTHING IS OPEN. A blank line, a column-1 comment
                 *       or the start of the file closes every attachment,
                 *       so there is no declaration above to take or
                 *       refuse a continuation. Legs B and C have said so
                 *       in their own words since W23.2; leg A did not.
                 *   (b) A RAGGED DEDENT — the line closes back to a depth
                 *       NOBODY OPENED, shallower than the level it left
                 *       and deeper than the one below it. Inside an OPEN
                 *       SUBTREE, where no kind takes or refuses
                 *       continuation at all, the shared sentence named a
                 *       rule the subtree does not have.
                 *
                 * The repairs differ (delete the indent; match an
                 * enclosing depth), which is the test for whether two
                 * refusals want one sentence or two. */
                if (!last_was_content)
                    rxt_fail(&p, RXTD_STRUCTURE, line,
                             "this line is indented and nothing above it is "
                             "open to attach it to (a blank line, a comment "
                             "or the start of the file closes every "
                             "attachment)");
                else
                    rxt_fail(&p, RXTD_STRUCTURE, line,
                             "this line is indented %zu, which closes back "
                             "to a depth nothing opened (the enclosing level "
                             "is indented %zu); indentation must return to a "
                             "depth already open",
                             indent, st[ndepth - 1].indent);
                goto fail;
            }
        }

        RxtFrame *f = &st[ndepth - 1];
        last_indent = indent;
        last_was_content = 1;
        last_row = NULL;
        last_rxtrow = f->row;

        /* Inside an OPEN SUBTREE nothing is dispatched: S2's opener set is
         * empty there, S3 never opens there, no schema row exists for any
         * line below the opener, and the unknown-token rule is VACUOUS
         * rather than excepted. pcrec parses the structure, dumps it
         * faithfully, and interprets nothing.
         *
         * [DD-13b.W23.4] "DUMPS IT FAITHFULLY" IS THIS. `#section aux`'s
         * three normative facts (format_design §2.24 at 3.4.1): the key
         * is the line's first token, the value is everything after the
         * separating whitespace VERBATIM to end of line (empty for a bare
         * key — the same rest-of-line reading `line_value` already gives
         * `pattern`/`description`), and row order is source order, which
         * falls out for free from pushing one row per line as it is read. */
        if (f->tree) {
            const char *tok = l + indent;
            size_t klen = 0;
            while (tok[klen] && !isspace((unsigned char)tok[klen])) klen++;
            RxtAux *ar = aux_push(&src->arena, src);
            ar->line = line;
            ar->block_line = block ? block->line : 0;
            ar->block_name = block ? block->name : NULL;
            ar->consumer = f->consumer;
            ar->depth = f->depth;
            ar->key = arena_strndup(&src->arena, tok, klen);
            /* rest-of-line VERBATIM past the key and its separating
             * whitespace — `tok_len`'s '=' special case (for
             * `frames-buffer=`) does not apply to an aux key, which is
             * free text pcrec resolves against nothing, so the value is
             * read off `klen` directly rather than through `line_value`. */
            ar->value = arena_strdup(&src->arena, skip_ws(tok + klen));
            ar->parent_line = f->open_line;
            last_aux_line = line;
            continue;
        }

        const char *tok = l + indent;
        size_t tlen = tok_len(tok);

        /* ---- S2: GROUPING. The opener set is a scope-free query. ---- */
        const RxtSchemaRow *row = NULL;
        const RxtSchemaRow *op = pcrec_rxt_schema_opener(tok, tlen);
        RxtSchemaScope gscope = pcrec_rxt_schema_group_scope(f->base);
        if (op && gscope != RXT_SCOPE_NSCOPES) {
            if (op->wave > PCREC_RXT_WAVE_BUILT) {
                refuse_wave(&p, line, op, f->scope);
                goto fail;
            }
            /* A NEW GROUP REPLACES THIS LEVEL'S CONTENTS, so the previous
             * group's scope-ranging constraints are answered HERE — the
             * third of RXT_CLOSE_FRAME's three sites, and the one a reader
             * misses, because nothing is popped. */
            if (f->scope == gscope) RXT_CLOSE_FRAME(f, line);
            f->scope = gscope;
            f->parent = f->base;
            memset(f->seen, 0, nrows * sizeof *f->seen);
            memset(f->val, 0, nrows * sizeof *f->val);
            f->ukey = (PcrecNames){ 0 };
            row = op;
        } else {
            row = pcrec_rxt_schema_row(f->scope, tok, tlen);
        }

        if (!row) {
            /* An indented `#` is a structure error naming the RULE, not
             * "'#' is not a directive": indentation is what makes the
             * difference, and a reader in the one region where it is
             * structural needs to be told which rule they met. */
            if (*tok == '#') {
                rxt_fail(&p, RXTD_STRUCTURE, line,
                         "a comment must start in column 1 (this '#' is "
                         "indented, and indentation inside a '%s' body is "
                         "continuation, not commentary — "
                         "format_design.md's lexical rule)",
                         pcrec_rxt_scope_name(f->scope));
                goto fail;
            }
            /* THE HEAD BOUNDARY, named. A head keyword down here is not an
             * unknown token — it is a real declaration in the wrong place,
             * and the reader needs to be told about the boundary rather
             * than about their spelling. */
            if (f->base == RXT_SCOPE_FILE && f->scope != RXT_SCOPE_FILE &&
                pcrec_rxt_schema_row(RXT_SCOPE_FILE, tok, tlen)) {
                rxt_fail(&p, RXTD_STRUCTURE, line,
                         "'%.*s' is a file-level declaration and the head "
                         "ENDED at the first 'pattern' line (line %zu); "
                         "nothing file-level may appear after it",
                         (int)tlen, tok, src->first_pattern_line);
                goto fail;
            }
            unknown_token(&p, line, tok, f->scope);
            goto fail;
        }

        if (row->wave > PCREC_RXT_WAVE_BUILT) {
            refuse_wave(&p, line, row, f->scope);
            goto fail;
        }

        /* THE FRAGMENT RULE (format_design §2.5; [FINDINGS] B0, r2 M-B3):
         * a file read as an `include` fragment holds pattern blocks and
         * `include` lines and nothing else, so every other FILE-scope
         * line — `analysis` among them — is refused here, attributed to
         * the fragment's own line. `read_fragments` propagates this
         * refusal, and only this one, to the entry. */
        if (p.fragment && f->scope == RXT_SCOPE_FILE && !tok_is(tok, "include")) {
            rxt_fail(&p, RXTD_SCHEMA_CONSTRAINT, line,
                     "'%.*s' is a file-level line in an include fragment; a "
                     "fragment holds pattern blocks and include lines only",
                     (int)tlen, tok);
            src->refusal = pcrec_arena_alloc(&src->arena, sizeof *err);
            *src->refusal = *err;
            goto fail;
        }

        /* ---- CARDINALITY, from the column ---- */
        size_t ridx = (size_t)(row - rowbase);
        /* `one` is `at-most-one` at the LINE plus `required` at the close
         * ([FINDINGS] B0: until then a second `question` in a data block
         * was accepted and silently lost, the first one kept). */
        if ((row->cardinality == RXT_CARD_AT_MOST_ONE ||
             row->cardinality == RXT_CARD_ONE) && f->seen[ridx]) {
            refuse_cardinality(&p, line, row, f->scope, f->seen[ridx]);
            goto fail;
        }
        if (!f->seen[ridx]) f->seen[ridx] = line;
        last_row = row;

        /* ---- [DD-13b.W23.3] THE `value` AND `constraints` COLUMNS ----
         *
         * Read here, once, for every kind in every scope — the same
         * placement `cardinality` already has, and for the same reason: a
         * per-production copy of this would be fourteen wordings for four
         * rules. A row whose value is REST-OF-LINE (`pattern`, `pcrec`,
         * `description`) keeps every byte; everything else is compared
         * TRIMMED, because run.sh's arms all end `[[:space:]]*$` and two
         * parsers disagreeing about a trailing space is the class W1.1
         * closed once already. */
        {
            const char *sv = (row->value == RXT_VAL_RAW ||
                              row->value == RXT_VAL_PROSE ||
                              row->value == RXT_VAL_CASE)
                                 ? line_value(tok)
                                 : value_trimmed(&p, tok);
            if (check_value_shape(&p, row, line, sv) != 0) goto fail;
            if (!f->val[ridx]) f->val[ridx] = sv;
            if (*row->constraints &&
                line_constraints(&p, f, row, line, sv) != 0) goto fail;
            /* [DD-13b.W23.4] THIS row's own line/value, for a following
             * indented line to capture as ITS opener's facts (a
             * `provenance`/`variant`/`ext` sub-block's own `line`/
             * `testee`/`consumer`) if it turns out to open one. Refreshed
             * on every dispatched row, so it is always the immediately
             * preceding one's, never stale. */
            last_row_line = line;
            last_row_value = sv;
        }

        /* ---- the VALUE, which is the only thing left for code ---- */
        if (f->scope == RXT_SCOPE_FILE) {
            if (row == pcrec_rxt_schema_row(RXT_SCOPE_FILE, "config", 6)) {
                RxtRow *cr = NULL;
                if (parse_config(&p, src, &L, &i, &cr) != 0) goto fail;
                last_rxtrow = cr;
                continue;
            }
            if (tok_is(tok, "target")) {
                if (parse_target(&p, src, &L, &i) != 0) goto fail;
                continue;
            }
            if (p.buf && (tok_is(tok, "lib") || tok_is(tok, "include"))) {
                /* [FINDINGS] B1 (design §8.2, r2 M-S12): a buffer opens
                 * nothing, so neither head line that names a file may
                 * appear in one. */
                rxt_fail(&p, RXTD_STRUCTURE, line,
                         "'%.*s' in a buffer-parsed source: a buffer opens "
                         "nothing", (int)tlen, tok);
                goto fail;
            }
            if (tok_is(tok, "lib")) {
                const char *written = value_trimmed(&p, tok);
                const char *v, *pin;
                if (path_pin(&p, line, "lib", written, &v, &pin) != 0)
                    goto fail;
                /* a `path-ref` is C's own two spellings: "local" or
                 * <store>. Both are RECORDED here and neither is opened:
                 * this parser touches no filesystem at all, which is what
                 * keeps `--list-source` a pure function of the file's
                 * bytes. */
                size_t n = strlen(v);
                if (n < 2 || !((v[0] == '"' && v[n - 1] == '"') ||
                               (v[0] == '<' && v[n - 1] == '>'))) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'lib' wants a path reference, either \"local\" "
                             "or <store-name> (got '%s')", v);
                    goto fail;
                }
                RxtRow *r = row_push(&p, src, RXT_DECL_LIB, line);
                r->value = arena_strdup(&src->arena, v);
                r->pin = pin;
                r->written = written;
                last_rxtrow = r;
                continue;
            }
            if (tok_is(tok, "description")) {
                const char *text = NULL;
                if (prose_value(&p, &L, &i, row, indent, 0, &text) != 0)
                    goto fail;
                RxtRow *r = row_push(&p, src, RXT_DECL_DESCRIPTION, line);
                r->value = text;
                last_rxtrow = r;
                continue;
            }
            /* ---- [DD-13b.W23.3] THE HEAD DECLARATIONS ----
             *
             * Every one of them is RECOGNISED, value-checked and DROPPED:
             * §2.2's boundary for this step is that new productions parse
             * and are not yet REPORTED, so none of them pushes an `RxtRow`
             * and the dump's shape is untouched until W23.4. The single
             * exception is `vocabulary`, which is remembered because a
             * `closed` constraint one scope down has to read it. */
            if (tok_is(tok, "include")) {
                /* A PATH, in `lib`'s own quoted spelling and no other, so
                 * the format has ONE way to write a path (docs/spec/
                 * rxt_format.md's own `include` row: `<store>` is refused
                 * by value shape, unlike `lib`).
                 *
                 * [DD-13b.W23.3a] UNLIKE EVERY OTHER HEAD DECLARATION IN
                 * THIS BLOCK, this one IS resolved here, against the
                 * filesystem, at PARSE time. §1.10.2 rule 2 is why:
                 * `--list-source` is the ONLY call legs B and C ever make
                 * over an `include` line (they never parse the keyword
                 * itself), so a resolution that only `--source`'s later
                 * `pcrec_rxt_source_resolve` could see would leave them
                 * nothing to read. This row therefore breaks the
                 * "`--list-source` is a pure function of the file's bytes"
                 * property `lib` keeps — a departure §1.10.2 argues for
                 * directly, since an include path has TWO counterparts
                 * (all three legs must resolve it) where a `lib`/definition
                 * resolution has none. */
                const char *written = value_trimmed(&p, tok);
                const char *v, *pin;
                if (path_pin(&p, line, "include", written, &v, &pin) != 0)
                    goto fail;
                size_t n = strlen(v);
                if (n < 3 || v[0] != '"' || v[n - 1] != '"') {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'include' wants a double-quoted path (got '%s')",
                             v);
                    goto fail;
                }
                const char *rp = include_real(&p, src, line, v);
                if (!rp) goto fail;
                RxtRow *r = row_push(&p, src, RXT_DECL_INCLUDE, line);
                r->value = arena_strdup(&src->arena, v);
                r->name = rp;
                r->pin = pin;
                r->written = written;
                last_rxtrow = r;
                continue;
            }
            if (tok_is(tok, "vocabulary")) {
                const char *v = NULL;
                if (read_wrapped_value(&p, &L, &i, indent,
                                       value_trimmed(&p, tok), &v) != 0)
                    goto fail;
                size_t klen = 0;
                while (v[klen] && v[klen] != ' ') klen++;
                if (!ident_ok_n(v, klen)) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'vocabulary' wants a key then its values (got "
                             "'%s')", v);
                    goto fail;
                }
                const char *key = arena_strndup(&src->arena, v, klen);
                const char *members = arena_strdup(&src->arena, skip_ws(v + klen));
                vocab_add(&p, key, members, line);
                if (!*members) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'vocabulary %s' declares no values (a closed set "
                             "with no members can never be satisfied)", key);
                    goto fail;
                }
                /* [DD-13b.W23.4] name=key, value=the escaped member list
                 * (format_design §2.24's own words for this row). */
                {
                    RxtRow *r = row_push(&p, src, RXT_DECL_VOCABULARY, line);
                    r->name = key;
                    r->value = members;
                }
                continue;
            }
            if (tok_is(tok, "oracle")) {
                const char *v = value_trimmed(&p, tok);
                if (oracle_ref_ok(&p, line, v) != 0) goto fail;
                row_push(&p, src, RXT_DECL_ORACLE, line)->value = v;
                continue;
            }
            if (tok_is(tok, "tag")) {
                const char *v = value_trimmed(&p, tok);
                if (tag_list_ok(&p, line, v) != 0) goto fail;
                row_push(&p, src, RXT_DECL_TAG, line)->value = v;
                continue;
            }
            if (tok_is(tok, "code-header")) {
                /* [INLINE-C] stage 2 `code-header <lang> <header>`
                 * (rxt_format.md §1.1): the shape is the one reader
                 * `--code-header` also uses; whether code is GRANTED is the
                 * compile's, which knows the invoker's `--allow-code`. */
                const char *v = value_trimmed(&p, tok);
                const char *sp = strchr(v, ' ');
                const char *why = "wants a language and a header, e.g. "
                                  "'code-header c \"octet.h\"'";
                if (sp) {
                    const char *lang = arena_strndup(&src->arena, v,
                                                     (size_t)(sp - v));
                    const char *hdr = skip_ws(sp);
                    why = pcrec_code_header_check(lang, hdr);
                    if (!why) {
                        RxtRow *cr = row_push(&p, src, RXT_DECL_CODE_HEADER,
                                              line);
                        cr->name = lang;
                        cr->value = hdr;
                        continue;
                    }
                }
                StrBuf eb = { 0 };
                pcrec_sb_echo(&eb, v);
                rxt_fail(&p, RXTD_VALUE_SHAPE, line, "'code-header': %s "
                         "(got %s)", why, pcrec_sb_echoed(&eb));
                pcrec_sb_free(&eb);
                goto fail;
            }
            if (tok_is(tok, "use")) {
                const char *v = value_trimmed(&p, tok);
                if (!config_list_ok(v)) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'use' wants a comma-separated config list (got "
                             "'%s')", v);
                    goto fail;
                }
                row_push(&p, src, RXT_DECL_USE, line)->value = v;
                continue;
            }
            if (tok_is(tok, "analysis")) {
                /* [FINDINGS] B0: a BUNDLE opener. Its body (BUNDLE scope)
                 * attaches under the row pushed here, so a bundle-scope
                 * `include <x>` lands in this row's `value` and a kind
                 * block's `provenance` reports this bundle as its block. */
                const char *v = value_trimmed(&p, tok);
                if (analysis_name_check(&p, line, "analysis", v,
                                        strlen(v)) != 0)
                    goto fail;
                RxtRow *r = row_push(&p, src, RXT_DECL_ANALYSIS, line);
                r->name = v;
                last_rxtrow = r;
                continue;
            }
            if (tok_is(tok, "ext")) {
                /* An `ext` block is named by its CONSUMER, which pcrec
                 * resolves against nothing at all (§2.27: the consumer
                 * namespace is free); leg A checks only that it is a
                 * name. */
                const char *v = value_trimmed(&p, tok);
                if (!defname_ok(v)) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'%.*s' wants a name — a letter or '_' then "
                             "letters, digits, '_', '-' or '.' (got '%s')",
                             (int)tlen, tok, v);
                    goto fail;
                }
                /* [DD-13b.W23.4] THE OPENER ROW, unconditionally — an
                 * `ext` block with no children still identifies itself
                 * (format_design §2.24 at 3.4.1, normative fact (a)): "the
                 * opener line ... IS the block's identity". */
                RxtAux *ar = aux_push(&src->arena, src);
                ar->line = line;
                ar->consumer = v;
                ar->key = "ext";
                ar->value = v;
                continue;
            }
            unknown_token(&p, line, tok, f->scope);
            goto fail;
        }

        if (f->scope == RXT_SCOPE_CONFIG) {
            if (tok_is(tok, "analysis")) {
                /* [FINDINGS] B0: names ONE analysis (a bundle); the name
                 * GRAMMAR is checked here. B2: kept on the config row, and
                 * composed later-wins by `cfg_merge` like `engine`. */
                const char *v = value_trimmed(&p, tok);
                if (analysis_name_check(&p, line, "analysis", v,
                                        strlen(v)) != 0)
                    goto fail;
                if (f->row) f->row->analysis = v;
                continue;
            }
            if (tok_is(tok, "measures")) {
                /* [MEASURE-SET] M0: names ONE measurement set — a NAME,
                 * NAME@REV or FILE by spelling (docs/spec/measures.md §5);
                 * the compile resolves it. Composed like `analysis`. */
                const char *v = value_trimmed(&p, tok);
                if (!*v) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'measures' needs a set name or a file");
                    goto fail;
                }
                if (f->row) f->row->measures = v;
                continue;
            }
            RxtRow *cr = f->row;
            if (tok_is(tok, "pcrec")) {
                const char *raw = line_value(tok);
                if (!*raw) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line, "'pcrec' needs at least one flag");
                    goto fail;
                }
                if (pcrec_raw_analysis_check(&p, line, raw) != 0) goto fail;
                /* ACCUMULATE, and it JOINS rather than replacing — the
                 * same rule `cfg_merge` already applies ACROSS configs,
                 * applied within one body so there is one answer to "what
                 * does a second `pcrec` line mean" instead of two. */
                if (cr->pcrec_raw) {
                    size_t n = strlen(cr->pcrec_raw) + 1 + strlen(raw) + 1;
                    char *j = pcrec_arena_alloc(&src->arena, n);
                    snprintf(j, n, "%s %s", cr->pcrec_raw, raw);
                    cr->pcrec_raw = j;
                } else {
                    cr->pcrec_raw = arena_strdup(&src->arena, raw);
                }
                continue;
            }
            if (parse_setting(&p, cr, line, tok, 0) != 0) goto fail;
            continue;
        }

        /* ---- [DD-13b.W23.3] THE SUB-BLOCK SCOPES ----
         *
         * `provenance`, `variant` and the `freq` data block's bodies are
         * fully described by their rows: a value SHAPE, a cardinality, and
         * the constraints already applied above. There is nothing left for
         * per-kind code to do, which is the schema's whole claim tested on
         * its largest population — three scopes and twenty-one kinds
         * reached by one arm.
         *
         * A PROSE-VALUED attribute still opens its S3 region here, because
         * the region's EXTENT is structural and has to be consumed or its
         * lines reach S1 as orphans. That is the one thing a value shape
         * cannot do by being declared. */
        /* [FINDINGS] B0: the three BUNDLE/DATA lines whose VALUE has a
         * grammar of its own. Everything else in those scopes is fully
         * described by its row and falls to the shared arm below. */
        if (f->scope == RXT_SCOPE_BUNDLE && tok_is(tok, "include")) {
            /* C's SEARCH spelling, `<name>`, and nothing after it yet —
             * the room left for `kinds=` is [FINDINGS-SELINC]'s. A
             * path-quoted value is the head's splice, not a bundle link. */
            const char *v = value_trimmed(&p, tok);
            size_t n = strlen(v);
            if (n < 3 || v[0] != '<' || v[n - 1] != '>') {
                rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                         "a bundle's 'include' names another analysis in "
                         "the search spelling <name> (got '%s')", v);
                goto fail;
            }
            if (analysis_name_check(&p, line, "include", v + 1, n - 2) != 0)
                goto fail;
            if (f->row) f->row->value = v;
            continue;
        }
        if (f->scope == RXT_SCOPE_DATA && tok_is(tok, "serves")) {
            /* the enclosing BUNDLE frame is the one below this block's */
            if (ndepth < 2 || st[ndepth - 2].scope != RXT_SCOPE_BUNDLE) {
                rxt_fail(&p, RXTD_STRUCTURE, line,
                         "internal: a data block outside a bundle");
                goto fail;
            }
            if (serves_check(&p, line, f->open_kind, &st[ndepth - 2],
                             &src->fblocks[f->fbi], last_row_value) != 0)
                goto fail;
            continue;
        }
        if (f->scope == RXT_SCOPE_DATA && tok_is(tok, "row")) {
            if (row_check(&p, line, f, &src->fblocks[f->fbi],
                          last_row_value) != 0) goto fail;
            continue;
        }

        if (f->scope == RXT_SCOPE_PROVENANCE || f->scope == RXT_SCOPE_VARIANT ||
            f->scope == RXT_SCOPE_BUNDLE || f->scope == RXT_SCOPE_DATA) {
            if (pcrec_rxt_schema_prose_region(row)) {
                const char *text = NULL;
                if (prose_value(&p, &L, &i, row, indent, 0, &text) != 0)
                    goto fail;
                f->val[ridx] = text;
            }
            continue;
        }

        /* ---- BLOCK scope ---- */
        if (op) {
            if (!src->first_pattern_line) src->first_pattern_line = line;
            block = row_push(&p, src, RXT_DECL_PATTERN, line);
            f->row = block;
            last_rxtrow = block;
            /* [DD-13b.W23.4] a fresh block starts at the DEFAULT route,
             * exactly as `docs/spec/rxt_format.md`'s own words for
             * `frames-buffer=` say ("also the initial state"). */
            cur_route = "default";
            /* REST-OF-LINE, VERBATIM. `pattern` is the one production
             * whose value keeps every byte to the end of the line — no
             * trimming, no quoting, no escaping. Three corpus blocks carry
             * a literal TAB here and in all three the tab IS the thing
             * under test, which is why the dump escapes this column rather
             * than the parser normalising it.
             *
             * THE SEPARATOR IS A SPACE, NOT "whitespace", and that is
             * agreement with the other parser rather than pedantry:
             * run.sh's arm is `^pattern\ (.*)$` — a LITERAL space — so
             * `pattern<TAB>abc` is a hard error there. */
            const char *after = tok + tlen;
            if (*after != ' ') {
                rxt_fail(&p, RXTD_STRUCTURE, line,
                         "'%.*s' wants a single space before its regex "
                         "(the pattern text is rest-of-line verbatim from "
                         "there, so the separator cannot be part of it)",
                         (int)tlen, tok);
                goto fail;
            }
            if (tok_is(tok, "pattern-esc")) {
                /* [DD-13b.W23.3] THE SECOND BLOCK OPENER. Its value is the
                 * DECODED bytes, by pcrec's one decoder — so a block reads
                 * identically downstream however it was spelled, and
                 * `--list-source` reports the decoded text (re-escaped in
                 * the same vocabulary, a byte-exact round trip by
                 * construction). [DD-13b.W23.4] THE `esc` COLUMN now marks
                 * which spelling was used — non-NULL exactly when this
                 * block opened with `pattern-esc`. */
                block->esc = "1";
                char msg[192];
                const char *dec = NULL;
                if (pcrec_rxt_decode_escaped(value_trimmed(&p, tok),
                                             &src->arena, &dec,
                                             msg, sizeof msg) != 0) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line, "'pattern-esc': %s",
                             msg);
                    goto fail;
                }
                block->value = dec;
            } else {
                block->value = arena_strdup(&src->arena, after + 1);
                /* [INLINE-C] stage 2 the value's column, for `#line`
                 * padding: unknown (0) when the text before it has a TAB. */
                block->col = (size_t)(after + 1 - l) + 1;
                for (const char *q = l; q < after + 1; q++)
                    if (*q == '\t') block->col = 0;
            }
            continue;
        }

        if (!block) {
            /* a block-scope line with no block above it cannot happen:
             * the scope only becomes BLOCK when an opener switched it. */
            rxt_fail(&p, RXTD_VALUE_SHAPE, line, "internal: block-scope line with no block");
            goto fail;
        }
        last_rxtrow = block;

        /* The EXPECTATION kinds are recognised, RECORDED for the dump, and
         * never SCORED. A `.rxt` expectation is the harness's business:
         * this parser reads a file to find its definitions and targets,
         * and a compiler that started scoring `m` lines would be a second
         * harness — recording is `--list-source`'s own job (§2.24), not a
         * step toward scoring. */
        if (tok_is(tok, "perr")) continue;
        /* [VAR] module `vars`' two binding lines. RECOGNISED HERE AND NEVER
         * READ, which is the same verdict this parser's own header gives the
         * expectation kinds and for the identical reason: a variable binding
         * is a TEST fact (what the harness passes the artifact for this
         * block's cases), and a compiler that started recording them would be
         * a second harness. The schema walk above has already checked the
         * value's NON-EMPTINESS only; `var_line_ok` checks the rest — the
         * name is an `ident` and the value a double-quoted string, the
         * grammar `run.sh` and `verify_rxt.py` enforce — so the three legs
         * agree on the line instead of leg A passing what the others
         * refuse. */
        if (tok_is(tok, "var") || tok_is(tok, "var-unset")) {
            if (var_line_ok(&p, line, tok, tok_is(tok, "var")) != 0)
                goto fail;
            continue;
        }
        if (tok_is(tok, "frames-buffer=")) {
            /* [DD-13b.W23.4] POSITIONAL, not block-scoped (rxt_format.md's
             * own words): the route named here governs every CASE row
             * below it until the next such line or the block's end —
             * `cur_route` is reset to "default" at every new block. */
            cur_route = f->val[ridx] ? f->val[ridx] : "default";
            continue;
        }
        if (row->value == RXT_VAL_CASE) {
            RxtCase *c = case_push(&src->arena, src);
            c->line = line;
            c->block_line = block->line;
            c->block_name = block->name;
            c->kind = row->kind;
            c->route = cur_route;
            parse_case_body(tok + tlen, row->kind, c, &src->arena);
            continue;
        }

        /* ---- [DD-13b.W23.3] THE BLOCK-SCOPED W23 LINES ----
         *
         * `provenance`, `variant` and `ext` are SUB-BLOCK OPENERS and need
         * no arm at all beyond their value: the `children` column routes
         * their bodies and the rows above do the rest. `mc` is an
         * expectation kind and was consumed by the `RXT_VAL_CASE` skip.
         * What is left is three one-line value rules. */
        if (tok_is(tok, "tag")) {
            const char *v = value_trimmed(&p, tok);
            if (tag_list_ok(&p, line, v) != 0) goto fail;
            /* [DD-13b.W23.4] ACCUMULATE, comma-joined in source order —
             * `tag`'s own cardinality is REPEAT, so the dump's `tags`
             * column has to serve every line the same way `pcrec_raw`'s
             * space-join already serves several `pcrec` lines. */
            if (block->tags) {
                size_t n = strlen(block->tags) + 1 + strlen(v) + 1;
                char *j = pcrec_arena_alloc(&src->arena, n);
                snprintf(j, n, "%s,%s", block->tags, v);
                block->tags = j;
            } else {
                block->tags = v;
            }
            continue;
        }
        if (tok_is(tok, "oracle")) {
            const char *v = value_trimmed(&p, tok);
            if (oracle_ref_ok(&p, line, v) != 0) goto fail;
            block->oracle = v;
            continue;
        }
        if (tok_is(tok, "under")) {
            /* The SCORING of a second correct answer is the consumer's
             * (§2.17) and the harness's counted-skip is legs B and C's.
             * Leg A's whole interest is the KEY TUPLE, which `unique-by`
             * has already taken above, and the CONVENTION, which `closed`
             * has already checked against a `vocabulary convention` line
             * if the file declared one.
             *
             * [DD-13b.W23.4] AND THE WRAPPED CASE LINE, for the dump: the
             * schema routed us here on the OUTER `under` row alone, so
             * nothing yet has read `<case-line>`'s own kind — `is_case_kind`
             * is the check that stops a malformed tail from being
             * misparsed as some real kind's fields. */
            const char *rest = line_value(tok);
            const char *w = rest;
            while (*w && !isspace((unsigned char)*w)) w++;
            const char *conv = arena_strndup(&src->arena, rest,
                                             (size_t)(w - rest));
            const char *ib = skip_ws(w);
            size_t klen = 0;
            while (ib[klen] && !isspace((unsigned char)ib[klen])) klen++;
            char ikind[8];
            if (klen < sizeof ikind) {
                memcpy(ikind, ib, klen);
                ikind[klen] = 0;
                if (is_case_kind(ikind)) {
                    RxtCase *c = case_push(&src->arena, src);
                    c->line = line;
                    c->block_line = block->line;
                    c->block_name = block->name;
                    c->kind = arena_strdup(&src->arena, ikind);
                    c->under = conv;
                    c->route = cur_route;
                    parse_case_body(skip_ws(ib + klen), c->kind, c, &src->arena);
                }
            }
            continue;
        }
        if (tok_is(tok, "provenance") || tok_is(tok, "variant") ||
            tok_is(tok, "ext")) {
            if (tok_is(tok, "variant")) {
                const char *v = value_trimmed(&p, tok);
                /* §2.23's 3.4 ruling: a testee name is a FREE IDENTIFIER
                 * validated as a name and as UNIQUE within its block (the
                 * `unique-by value` row above) AND AGAINST NOTHING ELSE.
                 * With `config … testee` withdrawn there is no roster in
                 * the format to resolve against, and pcrec does not know
                 * what engines exist — a deliberate non-check, which the
                 * absence of a `closed` clause on the row states where a
                 * reader can fetch it. */
                if (!defname_ok(v)) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'variant' wants a testee name — a letter or "
                             "'_' then letters, digits, '_', '-' or '.' "
                             "(got '%s')", v);
                    goto fail;
                }
            } else if (tok_is(tok, "ext")) {
                const char *v = value_trimmed(&p, tok);
                if (!defname_ok(v)) {
                    rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                             "'ext' wants a consumer name — a letter or '_' "
                             "then letters, digits, '_', '-' or '.' (got "
                             "'%s')", v);
                    goto fail;
                }
                /* [DD-13b.W23.4] THE OPENER ROW, unconditionally — see the
                 * FILE-scope arm's identical comment. */
                RxtAux *ar = aux_push(&src->arena, src);
                ar->line = line;
                ar->block_line = block->line;
                ar->block_name = block->name;
                ar->consumer = v;
                ar->key = "ext";
                ar->value = v;
            }
            continue;
        }

        if (tok_is(tok, "name")) {
            const char *v = value_trimmed(&p, tok);
            /* [DD-13b.W1.3] `defname_ok`, not `ident_ok`: see that
             * function's header for the ruling. **[DD-13b.W23.3, D100] the
             * boundary that header used to draw is REPEALED** — a `-`/`.`
             * definition is callable through its DERIVED identifier
             * (`rxt_compose.c`'s `def_by_name`), so this line no longer
             * decides whether the block can be called, only what it may be
             * called. */
            if (!defname_ok(v)) {
                rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                         "'name' wants a definition name — a letter or '_' "
                         "then letters, digits, '_', '-' or '.' (got '%s')",
                         v);
                goto fail;
            }
            /* A BLOCK'S `name` IS IN THE FILE NAMESPACE (w1_impl DECIDED
             * (7)) — not in the pattern's group namespace — so this
             * collision check is against other blocks and nothing else. */
            const size_t at = (size_t)(block - src->rows);
            const char *nm = arena_strdup(&src->arena, v);
            const size_t k = pcrec_names_add(&src->arena, &src->block_rows,
                                             nm, strlen(nm), at);
            if (k != at) {
                rxt_fail(&p, RXTD_SCHEMA_CONSTRAINT, line,
                         "duplicate block name '%s' (already named on "
                         "line %zu)", v, src->rows[k].line);
                goto fail;
            }
            block->name = nm;
            continue;
        }
        if (tok_is(tok, "export")) {
            /* [DD-13b.W1.3, D89 addendum point 2] THE LIBRARY'S OWN
             * INTERFACE, DECLARED, in the `config-list` shape `with`/`use`/
             * `from` already use. WHAT IS NOT CHECKED HERE: whether the
             * definition declares a group by each name — that is a question
             * about the PATTERN, answered by the composer at bind time. */
            const char *v = value_trimmed(&p, tok);
            if (!config_list_ok(v)) {
                rxt_fail(&p, RXTD_VALUE_SHAPE, line,
                         "'export' wants a comma-separated list of group "
                         "names (got '%s')", v);
                goto fail;
            }
            block->exports = rtrim_ws(&src->arena, v);
            continue;
        }
        if (tok_is(tok, "description")) {
            /* A BLOCK'S `description` TAKES THE FULL PROSE VALUE SINCE
             * W23.1, INCLUDING THE `|` REGION — the widening §1.2.5 rules
             * and SW16 names in the spec. Until the two layers were split,
             * "a pattern block's lines are NOT indented" was a LEXICAL rule
             * that contradicted the prose production; under S1 there is one
             * attachment rule everywhere and a prose region's extent is
             * S3's, so the contradiction dissolves rather than being
             * arbitrated. An EMPTY description is accepted, matching legs B
             * and C. */
            const char *text = NULL;
            if (prose_value(&p, &L, &i, row, indent, 0, &text) != 0)
                goto fail;
            block->description = text;
            continue;
        }
        if (tok_is(tok, "callout")) {
            /* [INLINE-C] 1b `callout N ATTRS`: numbered callout N's
             * attributes (docs/spec/rxt_format.md §1.5¶13a). The SHAPE is
             * checked here by the one shape reader `--callout` also uses
             * (`pcrec_callout_decl_read`: N 0-255, whitespace, a non-empty
             * lower-case comma list), so a line this reader accepts is one
             * the CLI accepts; which attributes exist, and whether N names a
             * site, are the compile's (src/opt/callout.c), which sees the
             * pattern. The echo is escaped: no control byte reaches the
             * terminal. */
            const char *v = value_trimmed(&p, tok);
            PcrecCalloutDecl d;
            if (!pcrec_callout_decl_read(v, ' ', &d)) {
                StrBuf eb = { 0 };
                pcrec_sb_echo(&eb, v);
                rxt_fail(&p, RXTD_VALUE_SHAPE, line, "'callout' wants a "
                         "callout number 0-255 and its attributes, e.g. "
                         "'callout 1 consume,once' (got %s)",
                         pcrec_sb_echoed(&eb));
                pcrec_sb_free(&eb);
                goto fail;
            }
            if (!block->callouts) {
                block->callouts = v;
            } else {
                size_t a = strlen(block->callouts), b = strlen(v);
                char *j = pcrec_arena_alloc(&src->arena, a + 1 + b + 1);
                memcpy(j, block->callouts, a);
                j[a] = '\n';
                memcpy(j + a + 1, v, b + 1);
                block->callouts = j;
            }
            continue;
        }
        if (parse_setting(&p, block, line, tok, 1) != 0) goto fail;
    }

    /* END OF FILE CLOSES EVERY OPEN FRAME (RXT_CLOSE_FRAME's third site).
     * Without this a `provenance` record missing its `source` at the foot
     * of a file is never reported, which is the failure mode a `required`
     * constraint exists to prevent and the one a reader would assume is
     * covered. */
    for (size_t d = ndepth; d > 0; d--)
        RXT_CLOSE_FRAME(&st[d - 1], L.n);
#undef RXT_CLOSE_FRAME
#undef RXT_PUSH_FRAME

    /* the `from` cycle check, once every config is known — a `from` may
     * name a config declared later in the file, so this cannot run inline */
    {
        RxtRow *stack[RXT_FROM_NEST_MAX];
        size_t *clean = pcrec_arena_alloc(&src->arena,
                                          src->nrows * sizeof *clean);
        size_t walks = 0, configs = 0;
        for (size_t i = 0; i < src->nrows; i++)
            if (src->rows[i].kind == RXT_DECL_CONFIG) {
                configs++;
                if (config_walk(&p, src, &src->rows[i], stack, 0, clean,
                                &walks) != 0)
                    goto fail;
            }
        if (configs)
            pcrec_walk_trace("cfgfrom", (int)configs, (long long)walks);
    }

    /* [DD-13b.W1.1 r46sem finding 7] `target … with c1,c2` NAMES A LIST
     * OF CONFIGS THAT MUST EXIST, and docs/spec/rxt_format.md has always
     * said so ("config composition and the with/from cascades are
     * VALIDATED") — only `from`'s cycle walk above actually did it.
     * `parse_target` checks `with_list` for SYNTAX only (`config_list_ok`)
     * and stores it; nothing ever resolved the names against the file's
     * declared configs, so `target t = d with nosuch` parsed clean. Run as
     * a WHOLE-FILE pass, like the `from` cycle check just above, because a
     * `with` may name a config declared LATER in the file. */
    for (size_t i = 0; i < src->nrows; i++) {
        RxtRow *r = &src->rows[i];
        if (r->kind != RXT_DECL_TARGET || !r->with_list) continue;
        const char *s = r->with_list;
        while (*s) {
            s = skip_ws(s);
            const char *start = s;
            while (*s && *s != ',' && !isspace((unsigned char)*s)) s++;
            if (!config_by_name(src, start, (size_t)(s - start))) {
                rxt_fail(&p, RXTD_VALUE_SHAPE, r->line,
                         "'target %s with' names '%.*s', which is not a "
                         "config declared in this file", r->name,
                         (int)(s - start), start);
                goto fail;
            }
            s = skip_ws(s);
            if (*s == ',') s++;
        }
    }

    /* A FILE WITH A HEAD AND NO `pattern` BLOCKS IS LEGAL (the grammar
     * permits it, and a pure library file is exactly that shape). It is
     * not an error here, and `first_pattern_line` stays 0 — which is the
     * value run.sh reads as "no body", distinct from a failed call. */
    return;

fail:
    src->failed = true;
}

/* Frees `src`, first the closure's other files and the fragments it owns
 * (each parsed into its own arena), then its own arena and the container
 * itself. Tolerates NULL. */
void pcrec_rxt_source_free(RxtSource *src)
{
    if (!src) return;
    /* [DD-13b.W1.3] the `lib` closure's other files, freed before this one:
     * they were parsed into their own `RxtSource`s (each with its own arena)
     * by `pcrec_rxt_source_resolve`, and the definition set points INTO
     * their arenas. Both lists are flat (only the root has `kids`, only a
     * set's owner its fragments), so the recursion is one level. */
    for (size_t i = 0; i < src->nkids; i++) pcrec_rxt_source_free(src->kids[i]);
    free(src->kids);
    if (src->frags) {
        for (size_t i = 0; i < src->frags->n; i++)
            pcrec_rxt_source_free(src->frags->v[i]);
        pcrec_arena_free(&src->frags->arena);
        free(src->frags);
    }
    pcrec_arena_free(&src->arena);
    free(src);
}

/* ------------------------------------------- [DD-13b.W1.2] RESOLUTION ----
 *
 * Everything above this line reports the file AS WRITTEN. Everything below
 * answers the three questions `--source` has to answer before it can call
 * `pcrec_compile` even once: which artifacts, from which block, under which
 * settings. `--list-source` never reaches any of it, which is what keeps
 * that dump comparable against run.sh's and verify_rxt.py's own parses —
 * resolution is a third thing only pcrec does, so a resolved dump would
 * compare pcrec's resolver against no counterpart (w1_impl §1.8).
 *
 * NO FILE IS OPENED HERE EXCEPT TO SAY WHETHER IT EXISTS. A `lib` row's
 * path is resolved (does it name a readable file, in the source's own
 * directory or in one of the `--lib-path` entries) because §1.3's refusal
 * table demands a diagnostic naming the path and the list searched. Its
 * CONTENT is never read: pulling definitions out of a library is the
 * composer's, i.e. W1.3's, and [LIB]'s store scan is [LIB]'s.
 */

/* ---- the small list walk both `with` and `from` are spelled in ---- */

typedef struct { const char *s; const char *e; } RxtItem;

/* Yields the next comma-separated item of `*cur`, trimmed, or 0 at the end.
 * `config_list_ok` has already validated the spelling at parse time, so
 * this walk has no grammar of its own to get wrong. */
static int list_next(const char **cur, RxtItem *out)
{
    const char *s = skip_ws(*cur);
    if (!*s) return 0;
    const char *e = s;
    while (*e && *e != ',' && !isspace((unsigned char)*e)) e++;
    out->s = s; out->e = e;
    s = skip_ws(e);
    if (*s == ',') s++;
    *cur = s;
    return e > out->s;
}

/* ---- the settings accumulator ----
 *
 * ONE STRUCT FOR BOTH COMPOSITION LEVELS, which is what stops the two
 * mechanisms §1.5 separates from being written twice. `cfg_merge` is the
 * flat LATER-WINS rule, and it is the only rule `from` and `with` use; the
 * PER-KIND table (features UNION, everything else more-specific-wins) is
 * applied exactly once, at the block, by `resolve_one` below. */
typedef struct {
    const char *flags, *features, *encoding, *engine, *tune;
    int         features_only;
    long        budget_steps, budget_frames;
    const char *pcrec_raw;
    const char *analysis;       /* [FINDINGS] B2: later-wins, one scalar */
    size_t      analysis_line;  /* the config row that supplied it */
    const char *measures;       /* [MEASURE-SET] M0: `analysis`' rule */
    size_t      measures_line;
} RxtSet;

/* Zero-fills `s` and sets budget_steps/budget_frames to -1 (unset) -- RxtSet's
 * own empty value. */
static void set_init(RxtSet *s)
{
    memset(s, 0, sizeof *s);
    s->budget_steps = -1;
    s->budget_frames = -1;
}

/* `a` then `b`, later wins — except `pcrec`, which ACCUMULATES.
 *
 * The exception is not an inconsistency: every other config line is a
 * SETTING and a later one replaces an earlier one, while `pcrec <raw>` is
 * a line kind that may legitimately appear more than once and whose
 * later-wins is the CLI option parser's own, applied to the joined text.
 * Joining is therefore how "later wins" is spelled for that kind, not an
 * escape from it. */
static void cfg_merge(Arena *a, RxtSet *dst, const RxtSet *add)
{
    if (add->flags)     dst->flags = add->flags;
    if (add->features)  dst->features = add->features;
    if (add->encoding)  dst->encoding = add->encoding;
    if (add->engine)    dst->engine = add->engine;
    if (add->tune)      dst->tune = add->tune;
    if (add->analysis) {
        dst->analysis = add->analysis;
        dst->analysis_line = add->analysis_line;
    }
    if (add->measures) {
        dst->measures = add->measures;
        dst->measures_line = add->measures_line;
    }
    if (add->budget_steps  >= 0) dst->budget_steps  = add->budget_steps;
    if (add->budget_frames >= 0) dst->budget_frames = add->budget_frames;
    if (add->pcrec_raw) {
        if (!dst->pcrec_raw) dst->pcrec_raw = add->pcrec_raw;
        else {
            size_t n = strlen(dst->pcrec_raw) + 1 + strlen(add->pcrec_raw) + 1;
            char *j = pcrec_arena_alloc(a, n);
            snprintf(j, n, "%s %s", dst->pcrec_raw, add->pcrec_raw);
            dst->pcrec_raw = j;
        }
    }
}

/* Populates `s` from row `r`'s own config fields
 * (flags/features/encoding/engine/tune/budgets/pcrec_raw), via set_init first. */
static void set_from_row(RxtSet *s, const RxtRow *r)
{
    set_init(s);
    s->flags = r->flags;
    s->features = r->features;
    s->features_only = r->features_only;
    s->encoding = r->encoding;
    s->engine = r->engine;
    s->tune = r->tune;
    s->budget_steps = r->budget_steps;
    s->budget_frames = r->budget_frames;
    s->pcrec_raw = r->pcrec_raw;
    s->analysis = r->analysis;
    s->analysis_line = r->analysis ? r->line : 0;
    s->measures = r->measures;
    s->measures_line = r->measures ? r->line : 0;
}

/* A config MATERIALISES ONCE, and `seen` is what makes that true rather
 * than nearly true (§1.5: "`config c from a, b` materialises ONCE at
 * parse"). Without it a DIAMOND double-counts: `target t with dev,
 * release` where `release from dev` expands `dev` twice, and while every
 * ordinary setting is idempotent under later-wins, `pcrec <raw>`
 * ACCUMULATES — so the joined flag text would carry `dev`'s line twice.
 * That is harmless for every flag pcrec has today (each is last-wins) and
 * would stop being harmless the day one is not, which is the wrong thing
 * to leave resting on the flag set's current shape.
 *
 * `seen` spans ONE target's whole `with` composition, not one `from`
 * chain, because the diamond's two arms come from different list members.
 * ORDER is unaffected: skipping an already-materialised config removes a
 * REPEAT, and a repeat under later-wins contributes only what the first
 * visit already did.
 *
 * The cycle and the every-name-exists checks both ran at parse time
 * (`config_walk`), so this walk needs neither — which is the point of
 * doing them there: the reachability question is asked once, by the pass
 * that can name the cycle's members. `seen` therefore terminates a
 * diamond, never a cycle.
 *
 * The set is a stamp on the config's own row, the number of the walk that
 * last took it: an index per target would hold targets x configs entries in
 * an arena that never frees (r308 F2). */
typedef struct {
    size_t walk;    /* this walk's number, never used before for the source */
    size_t asked;   /* configs asked about, and rows inspected for them */
    size_t probes;  /* (PCREC_WALK_TRACE) */
} RxtSeen;

/* Adds config row `r` to the visited set `s`; returns 1 if newly added, 0 if
 * `r` was already seen -- terminates a DIAMOND's repeat materialisation, never
 * a cycle (config_walk already ruled those out at parse time, above). */
static int seen_add(RxtSeen *s, RxtRow *r)
{
    s->asked++;
    s->probes++;
    if (r->taken == s->walk) return 0;
    r->taken = s->walk;
    return 1;
}

/* The effective RxtSet for config row `r`: materialises each `from` dependency
 * at most once (via `seen`, so a diamond does not double-count an ACCUMULATING
 * field like pcrec_raw), merges them in list order, then merges `r`'s own
 * fields last so its own settings win under later-wins. */
static void cfg_effective(RxtSource *src, RxtRow *r, RxtSeen *seen, RxtSet *out)
{
    set_init(out);
    if (!seen_add(seen, r)) return;   /* already materialised */
    if (r->from_list) {
        const char *cur = r->from_list;
        RxtItem it;
        while (list_next(&cur, &it)) {
            RxtRow *dep = config_by_name(src, it.s, (size_t)(it.e - it.s));
            if (!dep) continue;          /* parse already refused this */
            RxtSet sub;
            cfg_effective(src, dep, seen, &sub);
            cfg_merge(&src->arena, out, &sub);
        }
    }
    RxtSet own;
    set_from_row(&own, r);
    cfg_merge(&src->arena, out, &own);
}

/* ---- `lib` path resolution ---- */

/* True iff `p` names an existing regular file; where that is not known it is
 * `a`'s failure, never "no". */
static bool path_is_file(Arena *a, const RxtAsk *by, const char *p)
{
    const KsThere there = pcrec_ks_is_file(p);
    if (there.is == KS_NOT_KNOWN) rxt_unread(a, by, p, there.why);
    return there.is == KS_THERE;
}

/* `path`'s own directory, arena-owned, "" when it has none. A `lib`
 * reference is relative to THE FILE THAT WROTE IT, not to the process's
 * working directory — a source file that names its library is portable
 * only under that rule, and `--lib-path` is the caller's addition to it
 * rather than its replacement. */
static const char *path_dir(Arena *a, const char *path)
{
    const char *slash = strrchr(path, '/');
    if (!slash) return "";
    return arena_strndup(a, path, (size_t)(slash - path) + 1);  /* keep '/' */
}

/* Joins `dir` and `rest` with a single '/' (added only if `dir` doesn't
 * already end in one). */
static char *join_path(Arena *a, const char *dir, const char *rest)
{
    size_t nd = strlen(dir);
    int need_slash = nd && dir[nd - 1] != '/';
    size_t n = nd + (size_t)need_slash + strlen(rest) + 1;
    char *p = pcrec_arena_alloc(a, n);
    snprintf(p, n, "%s%s%s", dir, need_slash ? "/" : "", rest);
    return p;
}

/* The directory a line of `s` resolves `ref` in: the one `s` is spelled in, so
 * that a file is named as the lines spell it, until that spelling with `ref`
 * would be longer than a message can show; then the same directory's real path.
 * A chain of files that each go through `..` would otherwise add up its
 * spellings until the system's path limit refuses files that are there (K255).
 * The two name one directory, `..` included: the system resolves `..` in the
 * real one. Where the real path cannot be learned the spelling stays. */
static const char *line_dir(Arena *a, RxtSource *s, const char *ref)
{
    const char *own = path_dir(a, s->path);
    if (strlen(own) + strlen(ref) < sizeof ((pcrec_error *)0)->msg) return own;
    if (!s->dir) s->dir = *own ? reach_real(a, own) : own;
    return s->dir;
}

/* The path the `include` value `"path"` of a line of `from` opens: absolute as
 * written, else beside `from`. */
static const char *include_path(Arena *a, RxtSource *from, const char *value)
{
    const char *ref = arena_strndup(a, value + 1, strlen(value) - 2);
    return ref[0] == '/' ? ref : join_path(a, line_dir(a, from, ref), ref);
}

/* Renders the search chain for a diagnostic: the source's own directory
 * first, then every `--lib-path` in order. It is built from the SAME list
 * the search walks, so a message can never name a path the search skipped.
 *
 * THE SOURCE'S OWN DIRECTORY IS NAMED, NOT SPELLED, and that is a size fix
 * rather than a style one. Every diagnostic that carries this chain also
 * carries `rxt_fail`'s `<path>:<line>: ` prefix — so printing the
 * directory's full text here put the SOURCE PATH IN THE MESSAGE TWICE,
 * once as the prefix the reader is already looking at and once inside the
 * chain. On a 256-byte `pcrec_error.msg` that redundancy is what pushed
 * the no-such-definition refusal over the buffer at the very path length
 * its own fixture runs at (263 bytes, MEASURED by the class check one
 * directory over). Saying "the source's own directory" costs 28 bytes
 * whatever the path is, tells the reader the same thing, and reads better.
 * The `--lib-path` entries ARE spelled: those the reader has not been told
 * anywhere else. */
static const char *lib_chain_text(Arena *a, const char *own,
                                  const char *const *dirs, size_t ndirs)
{
    (void)own;
    StrBuf sb = pcrec_sb_scratch(a);
    pcrec_sb_puts(&sb, "the source's own directory");
    for (size_t i = 0; i < ndirs; i++) pcrec_sb_printf(&sb, ", '%s'", dirs[i]);
    if (!ndirs) pcrec_sb_puts(&sb, " (no --lib-path)");
    return sb.p;
}

/* [KNOW-SRC] K1: a `lib "path"` reference's file, by the knowledge module's
 * one stop loop under the `lib` kind's row (src/parse/ks_lib.c): an absolute
 * path as written, else the naming file's own directory (`own`, "" for
 * none) and then each `--lib-path` in order, matched by existence
 * (`entry_match = probe-exists`, F12). The resolved path (arena-owned) or
 * NULL. */
static const char *lib_find(Arena *a, const RxtAsk *by, const char *own,
                            const char *const *dirs, size_t ndirs,
                            const char *ref)
{
    LibCtx ctx = { a, by };
    KsAlloc al = { lib_alloc, &ctx, lib_unread };
    KsErr kerr;
    KsWalk kw = {
        .kind = &pcrec_ks_lib, .dirs = dirs, .ndirs = ndirs, .srcdir = own,
        .alloc = &al, .err = &kerr
    };
    KsHit hit;
    const char *path = pcrec_ks_resolve(&kw, KS_REQ_PATH, ref, 0, &hit) ==
                       KS_RES_FOUND ? hit.path : NULL;
    return path;
}

/* ---- [DD-13b.W1.3] THE `flags` LETTER MAPPING, with ONE home -----------
 *
 * `flags i` means the same thing on a `config` line, on a pattern block and
 * on a DEFINITION, so the letter -> bit mapping is one function and not one
 * loop per caller. It moved here rather than staying in `cli/main.c` because
 * this file is where a definition's letters are read, and a mapping with two
 * homes is the D24 shape one tier down: a letter added to the CLI's loop and
 * not to the composer's would make a library mean one thing when built as a
 * target and another when bound into a caller. */
/* The one letter -> bit mapping for `flags` text (currently just 'i' ->
 * PCREC_CASELESS), shared by a config line, a pattern block and a definition
 * -- see the banner above for why. Writes the bad letter into `*bad` and
 * returns -1 on the first one it doesn't recognise. */
int pcrec_rxt_flags_from_letters(const char *letters, unsigned long long *out,
                                 char *bad)
{
    unsigned long long f = 0;
    if (letters) {
        for (const char *c = letters; *c; c++) {
            if (*c == 'i') f |= (unsigned long long)PCREC_CASELESS;
            else if (*c == 'u') f |= (unsigned long long)PCREC_UCP;   /* [UCP] */
            else { if (bad) *bad = *c; return -1; }
        }
    }
    *out = f;
    return 0;
}

/* ---- [DD-13b.W1.3] THE DEFINITION CLOSURE ------------------------------
 *
 * W1.2 resolved a `lib` reference as far as EXISTENCE and deliberately read
 * nothing: a library's CONTENTS were "the composer's, W1.3". This is that.
 *
 * THE WALK IS A FIXPOINT WITH A VISITED SET KEYED ON THE FILE, NOT ITS
 * SPELLING (`file_key`), and both halves of that matter. Keyed on the file so
 * a diamond — two files each `lib`-ing a third, by whatever path — reads the
 * third once and its definitions are one set of definitions rather than two
 * with colliding names. The one file walked twice is a symlink from another
 * directory: its own `lib` lines resolve beside the link, so they are walked
 * again, from the lines of the first read, and its definitions, the same ones,
 * are not entered again. A visited
 * SET so a cycle terminates, which format_design §2.5 makes legal (a library
 * may reasonably `lib` a file that `lib`s it back, and refusing that would
 * be a rule about file layout rather than about meaning).
 *
 * ORDER IS `lib` DECLARATION ORDER, DEPTH FIRST, WITH THIS FILE'S OWN BLOCKS
 * FIRST. It is a stated order rather than an emergent one because a
 * DUPLICATE NAME refusal names the two files it found, and "which one was
 * found first" must be a property of the source text and not of a traversal
 * anyone could change.
 *
 * A DUPLICATE DEFINITION NAME ACROSS THE CLOSURE IS A REFUSAL. K42 records
 * the residual — colliding names have no external oracle — but that is about
 * names the FORMAT cannot see; this one it can, and refusing it here is what
 * keeps the residual from growing. Within ONE file the parser already
 * refuses it (`duplicate block name`); this is the same rule one scope out,
 * and its diagnostic names both files because the two lines are in different
 * ones.
 */
typedef struct {
    RxtP               *p;        /* diagnostics, re-pathed per file      */
    RxtSource          *root;     /* owns the arena and the kid list      */
    const char *const  *dirs;
    size_t              ndirs;
    const char         *chain;    /* the search, in words, for a refusal  */
    PcrecNames          real_at;  /* a path as spelled -> its real path   */
    PcrecNames          seen_at;  /* `file_key` of each file read         */
    PcrecNames          def_at;   /* definition name -> index in `defs`   */
    PcrecNames          read_at;  /* a file's real path -> its first read */
    RxtDef             *defs;
    size_t              ndefs, defcap;
    RxtReach           *reach;    /* [INLINE-C] stage 3: the `lib` edges  */
    RxtFrags           *frags;    /* the fragment set the next file shares */
} RxtClosure;

/* ---- [INLINE-C] stage 3 THE REACH GRAPH (inline_c.md §5.4, §5.5) -------
 *
 * One edge per `include`/`lib` line read for a build. It is built from
 * what the reader already holds — the fragments the parse kept, the lib
 * files the closure parsed — so every digest is of the bytes the parse that
 * read the file saw (one read). Nodes are REAL paths: the every-chain rule
 * must see one file reached by two spellings as one file. */

/* `path`'s real path, arena-owned; `path` itself when it does not resolve
 * (a node keyed on its spelling still equals itself). It asks for the KEY of a
 * file already read, or for another name of that file's directory (`line_dir`),
 * never whether a file is there, so K234's list is not for it: only want of
 * memory refuses. A relative path below a directory that may
 * not be searched has no real path, and its file reads well. */
static const char *reach_real(Arena *a, const char *path)
{
    void **slot = pcrec_arena_hold(a);
    errno = 0;
    *slot = realpath(path, NULL);
    const KsThere there = pcrec_ks_there(*slot != NULL);
    if (there.why == ENOMEM) rxt_unread(a, NULL, path, there.why);
    return *slot ? *slot : path;
}

/* Appends one edge to `g`, growing it in `a`, and links it behind the other
 * lines of the file that writes it (`from_at`, `next`). */
static void reach_add(Arena *a, RxtReach *g, const RxtReachEdge *e)
{
    if (g->n == g->cap) {
        size_t nc = g->cap ? g->cap * 2 : 8;
        RxtReachEdge *nv = pcrec_arena_alloc(a, nc * sizeof *nv);
        if (g->n) memcpy(nv, g->e, g->n * sizeof *nv);
        g->e = nv;
        g->cap = nc;
    }
    const size_t i = g->n++;
    const size_t first = pcrec_names_add(a, &g->from_at, e->from_real,
                                         strlen(e->from_real), i);
    g->e[i] = *e;
    g->e[i].next = SIZE_MAX;
    if (first != i) g->e[g->e[first].tail].next = i;
    g->e[first].tail = i;
}

/* Adds the `include` edges of `s` and of every fragment under it to `g`,
 * depth first in line order, each file's lines once however many chains reach
 * it. A line that closes a cycle has the digest of the file it names, which
 * the parse read, so its pin is checked like any other. A fragment whose own
 * lines refused is no `file` to take a block from, and is here in every other
 * way: its digest, and the `include` lines before the refusal, which were read.
 * A fragment takes the
 * spelling of the first chain that reaches it here. `s->real` is set by the
 * caller; the walk's stack is `up`/`cur` in the sources. */
static void reach_includes(Arena *a, RxtReach *g, RxtSource *s)
{
    s->walked = g;
    s->up = NULL;
    s->cur = 0;
    while (s) {
        if (s->cur == s->nrows) { s = s->up; continue; }
        const RxtRow *r = &s->rows[s->cur++];
        if (r->kind != RXT_DECL_INCLUDE) continue;
        RxtSource *f = r->file;
        const RxtReachEdge e = { s->path, s->real, r->line, "include", r->pin,
                                 r->value, r->name, *f->sha256 ? f->sha256 : NULL,
                                 f->failed ? NULL : f, SIZE_MAX, SIZE_MAX };
        reach_add(a, g, &e);
        if (f->walked == g) continue;
        f->walked = g;
        f->path = include_path(a, s, r->value);
        f->real = r->name;
        f->up = s;
        f->cur = 0;
        s = f;
    }
}

/* The include half of `src`'s reach graph, from the fragments its parse
 * read; the resolver adds the `lib` half. */
static RxtReach *reach_root(RxtSource *src)
{
    RxtReach *g = pcrec_arena_alloc(&src->arena, sizeof *g);
    src->real = g->root_real = reach_real(&src->arena, src->path);
    reach_includes(&src->arena, g, src);
    return g;
}

const RxtSource *pcrec_rxt_frag_by_real(const RxtReach *g, const char *real)
{
    if (!strcmp(real, g->root_real)) return NULL;
    for (size_t i = 0; i < g->n; i++)
        if (g->e[i].file && !strcmp(g->e[i].to_real, real)) return g->e[i].file;
    return NULL;
}

/* One node of the chain search: its first line and its state's place in the
 * search's `next` (the two readings of a node are two places), and the first
 * unpinned edge on the chain to it (NULL: none). */
typedef struct {
    size_t              state;
    const RxtReachEdge *first;
    size_t              link;   /* the chain to it (`RxtChains`), or SIZE_MAX */
} ReachAt;

/* One line of a chain: its edge, the chain before it and the chain's length. */
typedef struct { const RxtReachEdge *e; size_t up, depth; } ReachLink;

/* Every file's chain, from one search (K223: a listing asked for a chain per
 * site, each a search from the root). `any` is the first chain that reaches a
 * file, `unpinned` the first holding an unpinned line. */
struct RxtChains {
    const RxtReach *g;
    ReachLink      *link;
    size_t          n;
    PcrecNames      any, unpinned;
};

/* The chain search from the root, depth first in edge (declaration) order.
 * `seen[2i + t]` marks edge i taken with (t = 1) or without an unpinned line
 * before or on it, which bounds the walk and its stack at twice the edge count
 * and terminates a cycle. A file's lines are read once per t however many
 * chains reach it (`next`: a line read before is marked, so a later arrival
 * goes on where the last one stopped; K220).
 *
 * It reads the whole graph. With `judged` (in `a`) it records, for every file
 * some chain with an unpinned line reaches, the first such chain's first
 * unpinned edge; with `ch`, each file's chains. Its scratch is a scope's on
 * `a`, and `ch`'s links are the caller's. */
static void reach_search(Arena *a, const RxtReach *g, PcrecNames *judged,
                         struct RxtChains *ch)
{
    Scope sc = pcrec_scope_open(a);
    unsigned char *seen = pcrec_scope_calloc(&sc, 2 * g->n + 1, 1);
    size_t *next = pcrec_scope_malloc(&sc, (2 * g->n + 1) * sizeof *next);
    ReachAt *st = pcrec_scope_malloc(&sc, (2 * g->n + 1) * sizeof *st);
    size_t n = 0;                          /* nodes on the stack */
    long long lines = 0;                   /* lines looked at, for the trace */
    const size_t root = pcrec_names_get(&g->from_at, g->root_real,
                                        strlen(g->root_real), NULL);
    if (root != SIZE_MAX) {
        for (size_t i = 0; i < 2 * g->n; i++) next[i] = i / 2;
        st[n++] = (ReachAt){ 2 * root, NULL, SIZE_MAX };
    }
    while (n) {
        const ReachAt *t = &st[n - 1];
        const size_t i = next[t->state];
        if (i == SIZE_MAX) { n--; continue; }
        const RxtReachEdge *e = &g->e[i];
        next[t->state] = e->next;
        lines++;
        const RxtReachEdge *f = t->first ? t->first : e->pin ? NULL : e;
        unsigned char *mark = &seen[2 * i + (f != NULL)];
        if (*mark) continue;
        *mark = 1;
        const size_t len = strlen(e->to_real);
        size_t link = SIZE_MAX;
        if (ch) {
            link = ch->n++;
            ch->link[link] = (ReachLink){ e, t->link, n };
            pcrec_names_add(a, &ch->any, e->to_real, len, link);
            if (f) pcrec_names_add(a, &ch->unpinned, e->to_real, len, link);
        }
        if (judged && f)
            pcrec_names_add(a, judged, e->to_real, len, (size_t)(f - g->e));
        const size_t to = pcrec_names_get(&g->from_at, e->to_real, len, NULL);
        if (to != SIZE_MAX) st[n++] = (ReachAt){ 2 * to + (f != NULL), f, link };
    }
    pcrec_scope_close(&sc);
    if (g->n) pcrec_walk_trace("reachwalk", (int)g->n, lines);
}

/* The graph is complete: every pinned edge's pin against its digest
 * (case-insensitively; a file whose bytes could not be read has none, and its
 * pin is refused, never passed), then which files an unpinned chain reaches, once for
 * the whole graph (in `a`). 0, or -1 with `err` naming the file, both digests
 * and the line. */
static int reach_verify(Arena *a, RxtReach *g, pcrec_error *err)
{
    for (size_t i = 0; i < g->n; i++) {
        const RxtReachEdge *e = &g->e[i];
        if (!e->pin || (e->digest && !strcasecmp(e->pin, e->digest))) continue;
        /* The location and the file first, the digest it HAS (what the
         * fix needs) next, the advice last: `pcrec_error.msg` is 256
         * bytes, a truncation eats the tail, and the pin is on the named
         * line already. */
        RxtP fp = { .path = e->from, .err = err };
        if (!e->digest)
            return rxt_fail(&fp, RXTD_SCHEMA_CONSTRAINT, e->line,
                            "%s %s: sha256 pin not verified, the file could "
                            "not be read whole", e->kind, e->to);
        return rxt_fail(&fp, RXTD_SCHEMA_CONSTRAINT, e->line,
                        "%s %s: sha256 pin mismatch, the file hashes to %s; "
                        "re-inspect it, then update the pin",
                        e->kind, e->to, e->digest);
    }
    reach_search(a, g, &g->unpinned, NULL);
    g->judged = true;
    return 0;
}

/* `pcrec_rxt_reach_fragments`' work, as a `pcrec_arena_run` body. */
typedef struct {
    RxtSource   *src;
    pcrec_error *err;
    RxtReach    *g;
    int          rc;
} ReachJob;
static void reach_body(void *ud)
{
    ReachJob *j = ud;
    j->g = reach_root(j->src);
    j->rc = reach_verify(&j->src->arena, j->g, j->err);
}

RxtReach *pcrec_rxt_reach_fragments(RxtSource *src, pcrec_error *err)
{
    ReachJob j = { src, err, NULL, 0 };
    if (!pcrec_arena_run(&src->arena, reach_body, &j)) {
        source_lost(&src->arena, src->path, err);
        return NULL;
    }
    return j.rc == 0 ? j.g : NULL;
}

const RxtReachEdge *pcrec_rxt_reach_unpinned(const RxtReach *g,
                                             const char *real)
{
    if (!g || !g->n || !strcmp(real, g->root_real)) return NULL;
    /* A graph nothing verified is no proof of a pin: the unsound answer
     * is "pinned", so the first line stands in for the refusal. */
    if (!g->judged) return &g->e[0];
    const size_t i = pcrec_names_get(&g->unpinned, real, strlen(real), NULL);
    return i == SIZE_MAX ? NULL : &g->e[i];
}

const struct RxtChains *pcrec_rxt_reach_chains(Arena *a, const RxtReach *g)
{
    struct RxtChains *ch = pcrec_arena_alloc(a, sizeof *ch);
    memset(ch, 0, sizeof *ch);
    ch->g = g;
    ch->link = pcrec_arena_alloc(a, (2 * g->n + 1) * sizeof *ch->link);
    reach_search(a, g, NULL, ch);
    return ch;
}

size_t pcrec_rxt_reach_chain(const struct RxtChains *ch, const char *real,
                             const RxtReachEdge **path, size_t max)
{
    if (!strcmp(real, ch->g->root_real)) return 0;
    const size_t len = strlen(real);
    size_t at = pcrec_names_get(&ch->unpinned, real, len, NULL);
    if (at == SIZE_MAX) at = pcrec_names_get(&ch->any, real, len, NULL);
    if (at == SIZE_MAX) return 0;
    const size_t depth = ch->link[at].depth;
    for (size_t i = depth; i; i--, at = ch->link[at].up)
        if (i - 1 < max) path[i - 1] = ch->link[at].e;
    return depth < max ? depth : max;
}

/* The closure's first read of the file `real` (the root's or a library's), or
 * NULL when it has not been read. */
static const RxtSource *closure_first(const RxtClosure *cl, const char *real)
{
    const size_t v = pcrec_names_get(&cl->read_at, real, strlen(real), NULL);
    return v == SIZE_MAX ? NULL : (const RxtSource *)(uintptr_t)v;
}

/* That read's digest, or NULL. */
static const char *closure_digest(const RxtClosure *cl, const char *real)
{
    const RxtSource *s = closure_first(cl, real);
    return s ? s->sha256 : NULL;
}

/* Records that the closure read `s`; the first read of a file wins. True for
 * that one. */
static bool closure_read(RxtClosure *cl, const RxtSource *s)
{
    const size_t v = (size_t)(uintptr_t)s;
    return pcrec_names_add(&cl->root->arena, &cl->read_at, s->real,
                           strlen(s->real), v) == v;
}

/* The `"path"` form's search: the
 * naming file's own directory, then each `--lib-path` in order. Returns the
 * resolved path (arena-owned) or NULL. */
static const char *lib_resolve(RxtClosure *cl, const RxtAsk *by, const char *own,
                               const char *ref)
{
    return lib_find(&cl->root->arena, by, own, cl->dirs, cl->ndirs, ref);
}

/* The real path of the library spelled `path`. It is asked for once a
 * spelling: a second `reach_real` could give the other answer, and the digest
 * a pin is held to would not be found. No test sees the memo go: the two
 * answers differ only when `realpath` fails for one call and not the next. */
static const char *closure_real(RxtClosure *cl, const char *path)
{
    const size_t n = strlen(path);
    size_t v = pcrec_names_get(&cl->real_at, path, n, NULL);
    if (v == SIZE_MAX) {
        v = (size_t)(uintptr_t)reach_real(&cl->root->arena, path);
        pcrec_names_add(&cl->root->arena, &cl->real_at, path, n, v);
    }
    return (const char *)(uintptr_t)v;
}

/* A `lib` row's `"path"` reference, unquoted. */
static const char *lib_ref_text(Arena *a, const char *value)
{
    size_t rl = strlen(value);
    if (rl >= 2 && value[0] == '"' && value[rl - 1] == '"')
        return arena_strndup(a, value + 1, rl - 2);
    return value;
}

/* Adds `s`, read as `respath`, to the visited set, and its named blocks to the
 * definitions unless the same file gave them under another key. -1 with the
 * refusal raised on a name declared twice or a bad flag letter. */
static int closure_enter(RxtClosure *cl, RxtSource *s, const char *respath)
{
    size_t klen;
    const char *key = file_key(&cl->root->arena, NULL, respath, s->real, &klen);
    pcrec_names_add(&cl->root->arena, &cl->seen_at, key, klen, 0);
    if (!closure_read(cl, s)) return 0;

    RxtP fp = *cl->p;
    fp.path = s->path;

    /* [INLINE-C] stage 3 this file's `code-header` lines, which go with any
     * code segment one of its definitions contributes (inline_c.md §3.3). */
    PcrecCodeHeader *hdrs = NULL;
    int nhdr = 0;
    for (size_t i = 0; i < s->nrows; i++)
        if (s->rows[i].kind == RXT_DECL_CODE_HEADER) nhdr++;
    if (nhdr) {
        hdrs = pcrec_arena_alloc(&cl->root->arena, (size_t)nhdr * sizeof *hdrs);
        nhdr = 0;
        for (size_t i = 0; i < s->nrows; i++)
            if (s->rows[i].kind == RXT_DECL_CODE_HEADER)
                hdrs[nhdr++] = (PcrecCodeHeader){ s->rows[i].name,
                                                  s->rows[i].value,
                                                  s->rows[i].line, s->path };
    }

    /* This file's own named blocks, in file order. */
    for (size_t i = 0; i < s->nrows; i++) {
        const RxtRow *r = &s->rows[i];
        if (r->kind != RXT_DECL_PATTERN || !r->name) continue;
        const size_t prior = pcrec_names_add(&cl->root->arena, &cl->def_at, r->name,
                                         strlen(r->name), cl->ndefs);
        if (prior != cl->ndefs)
                /* THE WORST CASE OF THE FOUR: TWO full paths under one
                 * `pcrec_error.msg`, `rxt_fail`'s own `<path>:<line>: `
                 * prefix (this file) plus `cl->defs[k].file:line` (the
                 * OTHER file) in the body — both grow with `TMPDIR`, so
                 * this is the only one of the four paying the TMPDIR tax
                 * TWICE and needs the tightest prose. "'%s' dup: %s:%zu"
                 * is the two locations and nothing else; "is declared
                 * twice in the lib closure" (the original wording) was
                 * measured truncating the SECOND path's own extension on
                 * this box's own TMPDIR, which is what W1.3's
                 * `compose_dup_definition.rxt` needle exists to catch. */
            {
                const char *of = cl->defs[prior].file;
                const PathCut c = path_cut(of, sizeof cl->p->err->msg / 2);
                return rxt_fail(&fp, RXTD_SCHEMA_CONSTRAINT, r->line,
                                "'%s' dup: %.*s%s%s:%zu", r->name, c.head, of,
                                c.dots, c.tail, cl->defs[prior].line);
            }
        unsigned long long f = 0;
        char badc = 0;
        if (pcrec_rxt_flags_from_letters(r->flags, &f, &badc) != 0)
            return rxt_fail(&fp, RXTD_VALUE_SHAPE, r->line,
                            "unknown flag letter '%c' in `flags %s` on "
                            "definition '%s'", badc, r->flags, r->name);
        if (cl->ndefs == cl->defcap) {
            size_t nc = cl->defcap ? cl->defcap * 2 : 8;
            RxtDef *nv = pcrec_arena_alloc(&cl->root->arena, nc * sizeof *nv);
            for (size_t k = 0; k < cl->ndefs; k++) nv[k] = cl->defs[k];
            cl->defs = nv; cl->defcap = nc;
        }
        RxtDef *d = &cl->defs[cl->ndefs++];
        d->name = r->name;
        d->pattern = r->value;
        d->flags = f;
        d->encoding = r->encoding;
        d->features = r->features;
        d->exports = r->exports;
        d->file = s->path;
        d->line = r->line;
        d->col = r->col;
        d->esc = r->esc;
        d->file_real = s->real;
        d->code_headers = hdrs;
        d->ncode_headers = nhdr;
    }

    return 0;
}

/* Reads the LIBRARY CLOSURE of `s`, itself read as `respath`: each file's
 * named blocks, then its `lib` lines in declaration order, depth first — a
 * fixpoint over the
 * `lib`-reaches-`lib` graph, keyed on the file (`file_key`) so a diamond is
 * read once and a cycle terminates. The files read become the
 * root's kids. The stack is `up`/`cur` in the sources, so the length of a
 * chain of files is not a C stack depth ([K218]). Returns nonzero on the
 * first line that names no file this build can read, or a malformed one,
 * whichever file holds the line; `err` names that file and line. */
static int closure_walk(RxtClosure *cl, RxtSource *s, const char *respath)
{
    if (closure_enter(cl, s, respath) != 0) return -1;
    s->up = NULL;
    s->cur = 0;
    while (s) {
        if (s->cur == s->nrows) { s = s->up; continue; }
        const RxtRow *r = &s->rows[s->cur++];
        if (r->kind != RXT_DECL_LIB || !r->value) continue;
        RxtP fp = *cl->p;
        fp.path = s->path;
        const RxtAsk by = { s->path, r->line };
        /* THE TWO SPELLINGS ARE TWO DIFFERENT MECHANISMS, and only one of
         * them is a path. `<store-name>` names a library STORE, whose scan
         * is [LIB]'s row; treating it as a filename would be a silently
         * wrong search that reports "no readable file" for a reference that
         * was never meant to be one. It is refused as REAL AND NOT IN THIS
         * BUILD, the same tier the head grammar gives a wave-2 keyword. The
         * text is short so that it fits `pcrec_error.msg` after a long path. */
        if (r->value[0] == '<')
            return rxt_fail(&fp, RXTD_VALUE_SHAPE, r->line,
                            "'lib %s' is a STORE reference: NOT IN THIS "
                            "BUILD (see [LIB]); use a \"path\" instead", r->value);
        const char *ref = lib_ref_text(&cl->root->arena, r->value);
        const char *rp = lib_resolve(cl, &by, line_dir(&cl->root->arena, s, ref), ref);
        if (!rp)
            return rxt_fail(&fp, RXTD_VALUE_SHAPE, r->line,
                            "'lib %s' names no readable file; searched %s",
                            r->value, cl->chain);
        /* [INLINE-C] stage 3 EVERY `lib` line is an edge, a file already
         * read included: the every-chain rule (T7) is about the lines that
         * reach a file, not the one read of it. */
        const char *rreal = closure_real(cl, rp);
        size_t klen;
        const char *key = file_key(&cl->root->arena, &by, rp, rreal, &klen);
        RxtReachEdge le = { s->path, s->real, r->line, "lib", r->pin, r->value, rreal,
                            closure_digest(cl, rreal), NULL, SIZE_MAX, SIZE_MAX };
        if (pcrec_names_get(&cl->seen_at, key, klen, NULL) != SIZE_MAX) {
            reach_add(&cl->root->arena, cl->reach, &le);
            continue;
        }
        pcrec_error kerr = { 0 };
        int why;
        RxtSource *kid = parse_entry(rp, &by, &kerr, NULL, closure_first(cl, rreal),
                                     cl->frags->entry_cycle ? NULL : cl->frags,
                                     &why);
        if (why)
            pcrec_arena_lose(&cl->root->arena, why,
                             arena_strdup(&cl->root->arena, kerr.msg));
        if (!kid)
            return rxt_fail(&fp, RXTD_VALUE_SHAPE, r->line,
                            "'lib %s' does not parse: %s", r->value, kerr.msg);
        if (cl->root->nkids == cl->root->kidcap) {
            size_t nc = cl->root->kidcap ? cl->root->kidcap * 2 : 4;
            RxtSource **nv = realloc(cl->root->kids, nc * sizeof *nv);
            if (!nv) {
                pcrec_rxt_source_free(kid);
                pcrec_arena_nomem(&cl->root->arena);
            }
            cl->root->kids = nv; cl->root->kidcap = nc;
        }
        cl->root->kids[cl->root->nkids++] = kid;
        if (kid->frags) cl->frags = kid->frags;
        kid->real = rreal;
        le.digest = kid->sha256;
        reach_add(&cl->root->arena, cl->reach, &le);
        reach_includes(&cl->root->arena, cl->reach, kid);
        if (closure_enter(cl, kid, rp) != 0) return -1;
        kid->up = s;
        kid->cur = 0;
        s = kid;
    }
    return 0;
}


/* ---- the entry ---- */

/* Answers the three questions `--source` must answer before it can call
 * `pcrec_compile` even once: WHICH artifacts (every `target` row, or the
 * implicit `target rx` for a file with no head and exactly one unnamed
 * block), FROM WHICH block (a definition name resolved in the FILE
 * namespace, walking the `lib` closure `closure_walk` builds), and UNDER
 * WHICH SETTINGS (`with`/`from`'s flat later-wins merge, applied once per
 * block). Fills `*out`/`*nout` with the resolved `RxtTarget` array, or
 * returns nonzero with `err` naming the first unresolvable reference. */
static int resolve_in(RxtSource *src, const char *const *libdirs, size_t nlib,
                      RxtTarget **out, size_t *nout, pcrec_error *err)
{
    RxtP p = { .path = src->path, .arena = &src->arena, .err = err, .failed = 0 };
    *out = NULL;
    *nout = 0;

    const char *own = path_dir(&src->arena, src->path);
    const char *chain = lib_chain_text(&src->arena, own, libdirs, nlib);

    /* (1) [DD-13b.W1.3] THE DEFINITION CLOSURE. Built ONCE per source and
     * shared by every target, because it is a property of the FILE. Every
     * `lib` line it reaches must name a file that can be read, this file's
     * and a library's alike.
     *
     * NEVER NULL. A file with no named block anywhere in its closure gets an
     * EMPTY set rather than a NULL one, so the composer has one thing to
     * test and every `--source` build takes the same path. */
    RxtDefs *defs = pcrec_arena_alloc(&src->arena, sizeof *defs);
    {
        /* [INLINE-C] stage 3 the reach graph: the entry's own `include`
         * edges, then every `lib` edge (and each lib's includes) the
         * closure reads. Every pin on it is checked HERE, when the files
         * are read for a build, code or no code (inline_c.md §5.5). */
        RxtReach *reach = reach_root(src);
        RxtClosure cl = { .p = &p, .root = src, .dirs = libdirs, .ndirs = nlib,
                          .chain = chain, .reach = reach, .frags = src->frags };
        if (closure_walk(&cl, src, src->path) != 0) return -1;
        if (reach->n)
            pcrec_walk_trace("reach", (int)reach->n, (long long)reach->n);
        if (reach_verify(&src->arena, reach, err) != 0) return -1;
        defs->v = cl.defs;
        defs->n = cl.ndefs;
        defs->file = src;
        defs->reach = reach;
        /* each definition's call identifier, derived once; `last` chains the
         * later definitions of one identifier in closure order */
        defs->next_same = pcrec_arena_alloc(&src->arena,
                                            cl.ndefs * sizeof *defs->next_same);
        size_t *last = pcrec_arena_alloc(&src->arena, cl.ndefs * sizeof *last);
        for (size_t i = 0; i < cl.ndefs; i++) {
            const size_t len = strlen(cl.defs[i].name);
            char *id = pcrec_arena_alloc(&src->arena, len + 1);
            pcrec_rxt_prefix_from_name(cl.defs[i].name, id, len + 1);
            const size_t first = pcrec_names_add(&src->arena, &defs->by_ident,
                                                 id, len, i);
            defs->next_same[i] = SIZE_MAX;
            if (first != i) defs->next_same[last[first]] = i;
            last[first] = i;
        }
    }

    /* (2) WHICH ARTIFACTS. */
    size_t ntarget = 0, npattern = 0;
    const RxtRow *lone = NULL;
    for (size_t i = 0; i < src->nrows; i++) {
        if (src->rows[i].kind == RXT_DECL_TARGET) ntarget++;
        else if (src->rows[i].kind == RXT_DECL_PATTERN) {
            npattern++;
            lone = &src->rows[i];
        }
    }

    if (!ntarget) {
        /* THE COMPATIBILITY DEFAULT (Frank, format_design §6.4): no
         * `target` and exactly ONE UNNAMED block means `target rx`, so a
         * file that is a single pattern with expectations — which is what
         * every one of the corpus's 179 files is — builds the artifact it
         * always did without declaring anything.
         *
         * ANYTHING ELSE WITH NO `target` BUILDS NOTHING, and that is not an
         * error: a library ships nothing by itself (format_design §6.1).
         * Zero targets, exit 0, no diagnostic. Two observables, never
         * confused — a file that CANNOT be built refuses, a file that
         * declares nothing to build is silent. */
        if (npattern == 1 && !lone->name) {
            RxtTarget *t = pcrec_arena_alloc(&src->arena, sizeof *t);
            memset(t, 0, sizeof *t);
            t->prefix = "rx";
            t->name = "rx";
            t->pattern = lone->value;
            t->line = lone->line;
            t->block_line = lone->line;
            t->flags = lone->flags;
            t->features = lone->features;
            t->features_only = lone->features_only;
            t->encoding = lone->encoding;
            t->engine = lone->engine;
            t->tune = lone->tune;
            t->budget_steps = lone->budget_steps;
            t->budget_frames = lone->budget_frames;
            t->callouts = lone->callouts;
            t->pattern_col = lone->col;
            t->pattern_esc = lone->esc;
            t->pcrec_raw = NULL;
            t->defs = defs;
            *out = t;
            *nout = 1;
        }
        return 0;
    }

    RxtTarget *ts = pcrec_arena_alloc(&src->arena, ntarget * sizeof *ts);
    size_t n = 0;

    for (size_t i = 0; i < src->nrows; i++) {
        RxtRow *tr = &src->rows[i];
        if (tr->kind != RXT_DECL_TARGET) continue;

        /* (3) FROM WHICH BLOCK. A definition name is a block's `name`, in
         * the FILE namespace (DECIDED (7)). W1.2 has no composer and reads
         * no `lib` file, so a name this file does not declare is refused
         * naming the name AND the chain that was searched — the caller can
         * then tell "I misspelled it" from "it lives in a library and this
         * build cannot reach into one yet". */
        const size_t bk = pcrec_names_get(&src->block_rows, tr->value,
                                          strlen(tr->value), NULL);
        const RxtRow *blk = bk == SIZE_MAX ? NULL : &src->rows[bk];
        /* CONTRACT FIRST, PROSE LAST, AND THAT ORDER IS THE WHOLE POINT.
         * §1.3's table requires this refusal to name the definition AND the
         * `lib` chain searched, and `pcrec_error.msg` is a FIXED 256 bytes
         * that already holds a path and a line number. The first version of
         * this message spent its budget repeating the name three times and
         * on a sentence about [DD-13b.W1.3], and put the chain LAST — so the
         * chain was cut off at EVERY path length tried, including a 20-byte
         * one. It therefore never met the contract it was written for, on
         * any input, and the truncation hid that rather than announcing it.
         * `rxt_fail`'s documented rule is that truncation keeps the file and
         * line, i.e. it eats the TAIL: so whatever the contract requires
         * must come before whatever merely helps.
         *
         * STILL NOT ENOUGH on a long `TMPDIR` (macOS's per-user default is
         * ~49 bytes, against Linux's flat `/tmp`): the reworded prose above
         * was measured landing this refusal AT the 263-byte class-check
         * limit on this box, still occasionally shedding its own tail. The
         * words this trims (three of them: "names", "no pattern block here
         * has that name", "(a lib's definitions need the composer,
         * W1.3)") are commentary the contract does not require — §1.3 asks
         * for the definition name and the chain searched, not for the
         * shape of "pattern block" or a pointer to this milestone. */
        if (!blk)
            return rxt_fail(&p, RXTD_VALUE_SHAPE, tr->line,
                            "'target %s' -> no definition '%s'; searched %s",
                            tr->name, tr->value, chain);

        /* (4) UNDER WHICH SETTINGS — the two mechanisms, in order. */
        RxtSet s;
        set_init(&s);
        if (tr->with_list) {
            /* ONE `seen` for the whole `with` list — see cfg_effective. */
            RxtSeen seen = { .walk = ++src->cfg_walks };
            const char *cur = tr->with_list;
            RxtItem it;
            while (list_next(&cur, &it)) {
                RxtRow *cr = config_by_name(src, it.s, (size_t)(it.e - it.s));
                if (!cr) continue;       /* parse already refused this */
                RxtSet eff;
                cfg_effective(src, cr, &seen, &eff);
                cfg_merge(&src->arena, &s, &eff);
            }
            pcrec_walk_trace("cfgset", (int)seen.asked, (long long)seen.probes);
        }

        RxtTarget *t = &ts[n++];
        memset(t, 0, sizeof *t);
        t->prefix = tr->name;
        /* Frank's §6.3 rule, and the ONE place it is spelled: the block's
         * `name`, or the prefix when the block is unnamed. A target that
         * reaches here always came from a NAMED block (it named one), so
         * the fallback covers the implicit target above and any future
         * caller; either way `name` is never NULL. */
        t->name = blk->name ? blk->name : tr->name;
        t->pattern = blk->value;
        t->line = tr->line;
        t->block_line = blk->line;
        t->pcrec_raw = s.pcrec_raw;
        t->callouts = blk->callouts;
        t->pattern_col = blk->col;
        t->pattern_esc = blk->esc;
        t->defs = defs;
        t->analysis = s.analysis;
        t->analysis_line = s.analysis_line;
        t->measures = s.measures;
        t->measures_line = s.measures_line;

        /* THE PER-KIND TABLE (§1.5), applied exactly once. */
        t->features_only = blk->features_only;
        if (blk->features_only || !s.features) {
            t->features = blk->features;
        } else if (!blk->features) {
            t->features = s.features;
        } else {
            /* UNION, spelled as the comma-join `--features` already reads.
             * No vocabulary is restated here: a join that is not a legal
             * spec (`none` is a whole-spec word, not a list member; `all`
             * and the frozen set names are both) is refused by
             * `pcrec_enabled_set_spec` in its own words, and the CLI adds
             * the one sentence that names the way forward — `features
             * only` on the block. Duplicating that vocabulary here to
             * pre-empt the message would be a second home for it. */
            size_t sz = strlen(s.features) + 1 + strlen(blk->features) + 1;
            char *j = pcrec_arena_alloc(&src->arena, sz);
            snprintf(j, sz, "%s,%s", s.features, blk->features);
            t->features = j;
        }
        t->flags    = blk->flags    ? blk->flags    : s.flags;
        t->encoding = blk->encoding ? blk->encoding : s.encoding;
        t->engine   = blk->engine   ? blk->engine   : s.engine;
        t->tune     = blk->tune     ? blk->tune     : s.tune;
        t->budget_steps  = blk->budget_steps  >= 0 ? blk->budget_steps
                                                   : s.budget_steps;
        t->budget_frames = blk->budget_frames >= 0 ? blk->budget_frames
                                                   : s.budget_frames;
    }

    *out = ts;
    *nout = n;
    return 0;
}

/* `resolve_in` as a `pcrec_arena_run` body over the source's arena. */
typedef struct {
    RxtSource         *src;
    const char *const *libdirs;
    size_t             nlib;
    RxtTarget        **out;
    size_t            *nout;
    pcrec_error       *err;
    int                rc;
} ResolveJob;
static void resolve_body(void *ud)
{
    ResolveJob *j = ud;
    j->rc = resolve_in(j->src, j->libdirs, j->nlib, j->out, j->nout, j->err);
}

int pcrec_rxt_source_resolve(RxtSource *src,
                             const char *const *libdirs, size_t nlib,
                             RxtTarget **out, size_t *nout,
                             pcrec_error *err)
{
    ResolveJob j = { .src = src, .libdirs = libdirs, .nlib = nlib, .out = out,
                     .nout = nout, .err = err };
    if (pcrec_arena_run(&src->arena, resolve_body, &j)) return j.rc;
    *out = NULL;
    *nout = 0;
    source_lost(&src->arena, src->path, err);
    return -1;
}

/* ------------------------------------------------- `--list-source`'s TSV */

/* THE RXT-ESCAPE, on columns 4, 5 and 15 (w1_impl §1.8, RULED). The
 * vocabulary is the `.rxt` format's OWN subject escape — `\t \n \r \\
 * \xNN` — already specified in docs/spec/rxt_format.md, already
 * implemented by tests/harness/driver.c's decode(), and already what a
 * `.rxt` author knows. No second decoder is invented for the differential
 * to drift across.
 *
 * IT IS BUILT BEFORE THE CHECK THAT WOULD SILENTLY PASS WITHOUT IT
 * (§7.1 item 2): three corpus blocks carry a literal TAB in the pattern
 * text, and in all three the tab is the thing under test. Emitted raw the
 * field splits and every later column shifts on exactly those rows — a
 * three-row-in-3,265 corruption, which is the size of finding a summary
 * swallows.
 *
 * [REVW.1] wave 1: THE ESCAPE ITSELF IS `pcrec_sb_field` (src/core/sb.c) NOW.
 * It moved verbatim, one directory up, so the `.rxt` format's subject
 * vocabulary and `--explain`'s frame-only one share their `\xNN` tail
 * instead of spelling it twice. This file's call sites say `pcrec_sb_field`
 * directly rather than through a forwarder: a one-line forwarder would be
 * a second name for one function, and the reader wants to see WHICH
 * vocabulary a column is escaped in. */

static const char *kind_name(RxtDeclKind k)
{
    switch (k) {
    case RXT_DECL_LIB:         return "lib";
    case RXT_DECL_TARGET:      return "target";
    case RXT_DECL_CONFIG:      return "config";
    case RXT_DECL_DESCRIPTION: return "description";
    case RXT_DECL_PATTERN:     return "pattern";
    case RXT_DECL_INCLUDE:     return "include";
    case RXT_DECL_VOCABULARY:  return "vocabulary";
    case RXT_DECL_ORACLE:      return "oracle";
    case RXT_DECL_TAG:         return "tag";
    case RXT_DECL_USE:         return "use";
    case RXT_DECL_ANALYSIS:    return "analysis";
    case RXT_DECL_CODE_HEADER: return "code-header";
    }
    return "?";
}

/* THE 15 COLUMNS of w1_impl §1.8, in order, append-only under
 * docs/spec/table_contract.md. Kept as a table rather than as fifteen
 * pcrec_sb_puts calls in the header string so the HEADER and the ROW WRITER
 * cannot disagree about how many there are — the contract's HEADER
 * TRUTHFULNESS check compares them, and a check whose two sides come
 * from one list is the only version of it that means anything. */
static const char *const rxt_columns[] = {
    "kind", "line", "name", "value", "pattern", "flags", "features",
    "features_only", "encoding", "engine", "budget_steps", "budget_frames",
    "with", "from", "pcrec",
    /* [DD-13b.W1.3] APPENDED, never inserted — `docs/spec/table_contract.md`
     * and this dump's own rule: a consumer's positional read of columns 1-15
     * must survive. */
    "export",
    /* [DD-13b.W23.4] THREE MORE, same rule: append-only, positions 1-16
     * unchanged (format_design §2.24). */
    "tags", "oracle", "esc",
    /* [OPT-DIAL] APPENDED, same append-only rule: positions 1-19 unchanged,
     * so every positional reader of the earlier columns survives. */
    "tune",
};
#define RXT_NCOLS (sizeof rxt_columns / sizeof *rxt_columns)

/* [DD-13b.W23.4] one `#section` block: the NAME line, the header comment
 * (the same shape `schema_dump.c`'s own two sections use), then rows. The
 * header parameter is the PRE-BUILT `"#col1\tcol2\t...\n"` line so every
 * section writes it identically rather than five variations on one loop. */
static void section_open(StrBuf *sb, const char *name, const char *header)
{
    pcrec_sb_printf(sb, "#section %s\n", name);
    pcrec_sb_puts(sb, header);
}

/* Renders `--list-source`'s TSV: one row per head declaration and per
 * pattern block, in file order, plus the `#section` blocks
 * (`provenance`/`variants`/`cases`/`aux`) `src`'s own row scan already
 * accumulated. AS WRITTEN, never resolved — matches `pcrec_rxt_source_
 * parse`'s own promise so the two cannot silently disagree about what the
 * file says. Returns a malloc'd string the caller frees. The header comment
 * embedded in the output IS the contract (docs/spec/table_contract.md);
 * changing a column here is a `docs/spec/` change in the same commit (D80). */
char *pcrec_rxt_source_tsv(const RxtSource *src)
{
    StrBuf sb = { 0 };

    pcrec_sb_puts(&sb,
        "# pcrec --list-source: the .rxt SOURCE file AS WRITTEN (DD-13b W1).\n"
        "# One row per head declaration and per pattern block, in FILE ORDER.\n"
        "# `kind` is the DECLARATION NAME. There is no head/body column: the\n"
        "# head ends at the first `pattern` row, so a head row is exactly one\n"
        "# preceding it — a property of the ORDER, which is what the parse\n"
        "# differential compares.\n"
        "# AS-WRITTEN, never resolved: `config` composition and the `with`/\n"
        "# `from` cascades are validated but NOT applied here, because a\n"
        "# resolved dump would compare pcrec's resolver against no\n"
        "# counterpart. `--list-source --resolved` is named and unbuilt.\n"
        "# Columns 4 (`value`), 5 (`pattern`) and 15 (`pcrec`) are escaped in\n"
        "# the .rxt format's own subject-escape vocabulary (\\t \\n \\r \\\\ \\xNN):\n"
        "# a `pattern` line is rest-of-line verbatim and may contain a TAB.\n"
        "# Empty field = none.\n"
        "#\n"
        "# [DD-13b.W23.4] Column 5's `pattern` now means TWO things,\n"
        "# disambiguated by column 19 (`esc`): for a `pattern` block it is\n"
        "# the line's bytes verbatim; for `pattern-esc` it is the DECODED\n"
        "# bytes, re-escaped in this same vocabulary. Both deliver the same\n"
        "# bytes; `esc` says which spelling wrote them.\n"
        "#\n"
        "# FOUR `#section` BLOCKS follow the main table, unconditionally\n"
        "# WHEN NON-EMPTY, never interleaved with it: `provenance`,\n"
        "# `variants`, `cases` (one row per `m`/`n`/`ms`/`ns`/`mc`/`gu`/`g`/\n"
        "# `gp` line, `under`-wrapped ones included), `aux` (one row per\n"
        "# LINE of an `ext` tree, the opener included at depth 0 — its\n"
        "# contents are dumped faithfully and interpreted by nothing here,\n"
        "# format_design.md §2.27). No section row's field 1 (always the\n"
        "# integer `line`) can equal a main-table `kind` token.\n");

    pcrec_sb_putc(&sb, '#');
    for (size_t c = 0; c < RXT_NCOLS; c++) {
        if (c) pcrec_sb_putc(&sb, '\t');
        pcrec_sb_puts(&sb, rxt_columns[c]);
    }
    pcrec_sb_putc(&sb, '\n');

    for (size_t i = 0; i < src->nrows; i++) {
        const RxtRow *r = &src->rows[i];
        int is_pat = r->kind == RXT_DECL_PATTERN;
        int is_cfg = r->kind == RXT_DECL_CONFIG;

        pcrec_sb_puts(&sb, kind_name(r->kind));                       /*  1 kind */
        pcrec_sb_printf(&sb, "\t%zu", r->line);                       /*  2 line */
        pcrec_sb_putc(&sb, '\t');
        if (r->name) pcrec_sb_puts(&sb, r->name);                     /*  3 name */
        pcrec_sb_putc(&sb, '\t');
        /* `value` carries the lib's path-ref, the target's definition
         * name, and a description's text — the three kinds whose payload
         * is one scalar. A block's own `description` rides column 4 too,
         * on the block's row, because a second description column would
         * be a second home for one fact. */
        /* [INLINE-C] stage 3 an `include`/`lib` row's value is the line
         * AS WRITTEN, its `sha256` pin included (inline_c.md §5.5: the
         * pin is reported, never verified, here). */
        pcrec_sb_field(&sb, is_pat ? r->description
                                   : r->written ? r->written : r->value); /*  4 value */
        pcrec_sb_putc(&sb, '\t');
        if (is_pat) pcrec_sb_field(&sb, r->value);                 /*  5 pattern */
        pcrec_sb_putc(&sb, '\t');
        if (r->flags) pcrec_sb_puts(&sb, r->flags);                   /*  6 flags */
        pcrec_sb_putc(&sb, '\t');
        if (r->features) pcrec_sb_puts(&sb, r->features);             /*  7 features */
        pcrec_sb_putc(&sb, '\t');
        if (r->features_only) pcrec_sb_putc(&sb, '1');                /*  8 features_only */
        pcrec_sb_putc(&sb, '\t');
        if (r->encoding) pcrec_sb_puts(&sb, r->encoding);             /*  9 encoding */
        pcrec_sb_putc(&sb, '\t');
        if (r->engine) pcrec_sb_puts(&sb, r->engine);                 /* 10 engine */
        pcrec_sb_putc(&sb, '\t');
        if (r->budget_steps >= 0) pcrec_sb_printf(&sb, "%ld", r->budget_steps);
        pcrec_sb_putc(&sb, '\t');                                     /* 11 */
        if (r->budget_frames >= 0) pcrec_sb_printf(&sb, "%ld", r->budget_frames);
        pcrec_sb_putc(&sb, '\t');                                     /* 12 */
        if (r->with_list) pcrec_sb_puts(&sb, r->with_list);           /* 13 with */
        pcrec_sb_putc(&sb, '\t');
        if (r->from_list) pcrec_sb_puts(&sb, r->from_list);           /* 14 from */
        pcrec_sb_putc(&sb, '\t');
        if (is_cfg) pcrec_sb_field(&sb, r->pcrec_raw);             /* 15 pcrec */
        pcrec_sb_putc(&sb, '\t');
        if (r->exports) pcrec_sb_puts(&sb, r->exports);               /* 16 export */
        pcrec_sb_putc(&sb, '\t');
        if (r->tags) pcrec_sb_puts(&sb, r->tags);                     /* 17 tags */
        pcrec_sb_putc(&sb, '\t');
        if (r->oracle) pcrec_sb_puts(&sb, r->oracle);                 /* 18 oracle */
        pcrec_sb_putc(&sb, '\t');
        if (r->esc) pcrec_sb_puts(&sb, r->esc);                       /* 19 esc */
        pcrec_sb_putc(&sb, '\t');
        if (r->tune) pcrec_sb_puts(&sb, r->tune);                     /* 20 tune */
        pcrec_sb_putc(&sb, '\n');
    }

    /* [DD-13b.W23.4] THE FOUR `#section` BLOCKS, unconditionally when
     * non-empty, ALWAYS AFTER the main table and never interleaved with it
     * (format_design §2.24; DECIDED (5), w23_impl §1.5 — R2's "first
     * `pattern` row is the body boundary" invariant depends on it). A file
     * using no W23 production emits NO `#section` line at all, so its
     * stream differs from a pre-W23 one only in the header row's three
     * appended columns. */
    if (src->nprovs) {
        section_open(&sb, "provenance",
            "#line\tblock_line\tblock_name\tsource\turl\tref\tretrieved"
            "\tlicense\tlicense-note\tfidelity\tadaptation\tattribution"
            "\tbytes\tsha256\n");
        for (size_t i = 0; i < src->nprovs; i++) {
            const RxtProv *r = &src->provs[i];
            pcrec_sb_printf(&sb, "%zu\t%zu\t", r->line, r->block_line);
            if (r->block_name) pcrec_sb_puts(&sb, r->block_name);
            pcrec_sb_putc(&sb, '\t');
            if (r->source) pcrec_sb_puts(&sb, r->source);
            pcrec_sb_putc(&sb, '\t');
            if (r->url) pcrec_sb_puts(&sb, r->url);
            pcrec_sb_putc(&sb, '\t');
            if (r->ref) pcrec_sb_puts(&sb, r->ref);
            pcrec_sb_putc(&sb, '\t');
            if (r->retrieved) pcrec_sb_puts(&sb, r->retrieved);
            pcrec_sb_putc(&sb, '\t');
            if (r->license) pcrec_sb_puts(&sb, r->license);
            pcrec_sb_putc(&sb, '\t');
            if (r->license_note) pcrec_sb_field(&sb, r->license_note);
            pcrec_sb_putc(&sb, '\t');
            if (r->fidelity) pcrec_sb_puts(&sb, r->fidelity);
            pcrec_sb_putc(&sb, '\t');
            if (r->adaptation) pcrec_sb_field(&sb, r->adaptation);
            pcrec_sb_putc(&sb, '\t');
            if (r->attribution) pcrec_sb_field(&sb, r->attribution);
            pcrec_sb_putc(&sb, '\t');
            if (r->bytes) pcrec_sb_puts(&sb, r->bytes);
            pcrec_sb_putc(&sb, '\t');
            if (r->sha256) pcrec_sb_puts(&sb, r->sha256);
            pcrec_sb_putc(&sb, '\n');
        }
    }

    if (src->nvariants) {
        section_open(&sb, "variants",
            "#line\tblock_line\tblock_name\ttestee\tkind\ttext\tgroups"
            "\tnote\tunsupported\n");
        for (size_t i = 0; i < src->nvariants; i++) {
            const RxtVariant *r = &src->variants[i];
            pcrec_sb_printf(&sb, "%zu\t%zu\t", r->line, r->block_line);
            if (r->block_name) pcrec_sb_puts(&sb, r->block_name);
            pcrec_sb_putc(&sb, '\t');
            if (r->testee) pcrec_sb_puts(&sb, r->testee);
            pcrec_sb_putc(&sb, '\t');
            if (r->kind) pcrec_sb_puts(&sb, r->kind);
            pcrec_sb_putc(&sb, '\t');
            if (r->text) pcrec_sb_field(&sb, r->text);
            pcrec_sb_putc(&sb, '\t');
            if (r->groups) pcrec_sb_puts(&sb, r->groups);
            pcrec_sb_putc(&sb, '\t');
            if (r->note) pcrec_sb_field(&sb, r->note);
            pcrec_sb_putc(&sb, '\t');
            if (r->unsupported) pcrec_sb_field(&sb, r->unsupported);
            pcrec_sb_putc(&sb, '\n');
        }
    }

    if (src->ncases) {
        section_open(&sb, "cases",
            "#line\tblock_line\tblock_name\tkind\tunder\tstartpos"
            "\tsubject_form\tsubject\tsubject_id\tsha256\tstart\tend"
            "\tcount\tgiveup\tslot\troute\n");
        for (size_t i = 0; i < src->ncases; i++) {
            const RxtCase *r = &src->cases[i];
            pcrec_sb_printf(&sb, "%zu\t%zu\t", r->line, r->block_line);
            if (r->block_name) pcrec_sb_puts(&sb, r->block_name);
            pcrec_sb_putc(&sb, '\t');
            pcrec_sb_puts(&sb, r->kind);
            pcrec_sb_putc(&sb, '\t');
            if (r->under) pcrec_sb_puts(&sb, r->under);
            pcrec_sb_putc(&sb, '\t');
            if (r->startpos) pcrec_sb_puts(&sb, r->startpos);
            pcrec_sb_putc(&sb, '\t');
            if (r->subject_form) pcrec_sb_puts(&sb, r->subject_form);
            pcrec_sb_putc(&sb, '\t');
            if (r->subject) pcrec_sb_field(&sb, r->subject);
            pcrec_sb_putc(&sb, '\t');
            if (r->subject_id) pcrec_sb_puts(&sb, r->subject_id);
            pcrec_sb_putc(&sb, '\t');
            if (r->sha256) pcrec_sb_puts(&sb, r->sha256);
            pcrec_sb_putc(&sb, '\t');
            if (r->start) pcrec_sb_puts(&sb, r->start);
            pcrec_sb_putc(&sb, '\t');
            if (r->end) pcrec_sb_puts(&sb, r->end);
            pcrec_sb_putc(&sb, '\t');
            if (r->count) pcrec_sb_puts(&sb, r->count);
            pcrec_sb_putc(&sb, '\t');
            if (r->giveup) pcrec_sb_puts(&sb, r->giveup);
            pcrec_sb_putc(&sb, '\t');
            if (r->slot) pcrec_sb_puts(&sb, r->slot);
            pcrec_sb_putc(&sb, '\t');
            pcrec_sb_puts(&sb, r->route);
            pcrec_sb_putc(&sb, '\n');
        }
    }

    if (src->nauxes) {
        section_open(&sb, "aux",
            "#line\tblock_line\tblock_name\tconsumer\tdepth\tkey\tvalue"
            "\tparent_line\n");
        for (size_t i = 0; i < src->nauxes; i++) {
            const RxtAux *r = &src->auxes[i];
            pcrec_sb_printf(&sb, "%zu\t", r->line);
            if (r->block_line) pcrec_sb_printf(&sb, "%zu", r->block_line);
            pcrec_sb_putc(&sb, '\t');
            if (r->block_name) pcrec_sb_puts(&sb, r->block_name);
            pcrec_sb_putc(&sb, '\t');
            if (r->consumer) pcrec_sb_puts(&sb, r->consumer);
            pcrec_sb_printf(&sb, "\t%zu\t", r->depth);
            pcrec_sb_puts(&sb, r->key);
            pcrec_sb_putc(&sb, '\t');
            pcrec_sb_field(&sb, r->value);
            pcrec_sb_putc(&sb, '\t');
            if (r->parent_line) pcrec_sb_printf(&sb, "%zu", r->parent_line);
            pcrec_sb_putc(&sb, '\n');
        }
    }

    return pcrec_sb_take(&sb);
}
