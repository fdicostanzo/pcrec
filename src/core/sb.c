#include <ctype.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "core/internal.h"

/* [K155] `n` bytes of storage for `sb`'s text, from where its bytes live
 * (StrBuf.ar): a scratch builder's arena, which diagnoses its own failure,
 * or the heap. NULL only on a heap failure, which the caller diagnoses. */
static char *sb_store(StrBuf *sb, size_t n)
{
    return sb->ar ? pcrec_arena_alloc(sb->ar, n) : malloc(n);
}

/* [K155] Gives back storage sb_store made: the heap's to free, a scratch
 * builder's to the arena it came from (freed wholesale at the compile's
 * end, never here: docs/dev/guide/coding.md 1.6). */
static void sb_unstore(const StrBuf *sb, char *p)
{
    if (!sb->ar) free(p);
}

/* An allocation failure of `sb`: diagnosed, not returned from, when `sb`
 * belongs to a compile. A DETACHED buffer has nowhere to report it, so it
 * goes into the sticky failed state (`StrBuf.oom`, K99), which its owner reads
 * at the end: `cap` 0 sends every later append to `sb_grow`, which refuses it.
 * The text already held stays, and stays `sb`'s to free. */
__attribute__((cold, noinline)) void pcrec_sb_nomem(StrBuf *sb)
{
    if (sb->cx) pcrec_ctx_nomem(pcrec_err_chan(sb->cx));
    sb->oom = true;
    sb->cap = 0;
}

#ifdef PCREC_ARENA_POISON
enum { SB_POISON_EXACT = 16 * 1024 };   /* sb_grow: shorter text moves on every append */
#endif

/* Ensures `sb` has room for `need` more bytes plus the NUL, doubling from 256
 * and reallocating into a temporary so a failed realloc leaves the old buffer
 * intact for pcrec_sb_free. A
 * scratch builder (StrBuf.ar) grows by a fresh arena block and a copy, the
 * old block left to the arena. False: `sb` is detached and failed (now or
 * earlier), and the caller writes nothing. */
static bool sb_grow(StrBuf *sb, size_t need)
{
    if (sb->len + need + 1 <= sb->cap) return true;
    if (sb->oom) return false;
    (void)pcrec_err_chan(sb->cx);   /* D-7: a growth is a use, counted while lent */
    size_t cap = sb->cap ? sb->cap : 256;
    while (cap < sb->len + need + 1) cap *= 2;
#ifdef PCREC_ARENA_POISON
    /* K221: a sanitizer build moves heap text on EVERY append while it is short, then
     * each time it has grown by 1/128, so a pointer into a builder's text held across
     * appends is a report on an ordinary pattern, not only where a doubling falls. Not
     * every append at every size: ASan keeps the freed copies (its quarantine), and at
     * 64 KB that was 592 MB for one e-mail grammar, over pcrec_run's 512 MB guard. */
    if (!sb->ar) {
        const size_t len = sb->len + need;
        cap = len + 1 + (len < SB_POISON_EXACT ? 0 : len / 128);
    }
#endif
    /* [M4.7b/K7] realloc into a TEMPORARY: on failure the old buffer is still
     * live and still owned by `sb`, so the error path's pcrec_sb_free reclaims it.
     * Assigning the NULL straight into sb->p would leak it and lose the only
     * pointer to it. */
    char *np;
    if (sb->ar) {
        np = pcrec_arena_alloc(sb->ar, cap);
        if (sb->len) memcpy(np, sb->p, sb->len + 1);
    } else {
        np = realloc(sb->p, cap);
        if (!np) { pcrec_sb_nomem(sb); return false; }
    }
    sb->p = np;
    sb->cap = cap;
    return true;
}

/* [ART-SIZE] THE TWO EMITTED-SIZE QUANTITIES, measured on the finished
 * buffer (docs/design/artifact_size_term.md §4).
 *
 * WHY A POST-EMISSION SCAN AND NOT AN ACCUMULATOR THREADED THROUGH THE
 * EMITTER. Three reasons, in order of how much they matter:
 *
 * 1. It is the SAME DEFINITION the project already ships. tests/lib/
 *    size_count.sh computes "total bytes minus comment bytes" with a flat
 *    three-state tracker, and docs/dev/artifact_size_log.tsv logs it for
 *    every corpus pattern. An accumulator would be a SECOND implementation
 *    of a definition that already has one, and the two would drift — the
 *    exact failure r40's F1 found when this row's own measuring instrument
 *    disagreed with the artifact it was measuring.
 * 2. The cap is a post-emission check by ruling (D84 addendum): the artifact
 *    exists, the number is a fact about it, and the refusal happens before
 *    the file is written. There is nothing to gain from knowing earlier.
 * 3. An accumulator needs the emitter to mark every comment and every table
 *    boundary — dozens of sites, each of which is a place a future emitter
 *    change silently stops counting. This function reads the bytes that were
 *    actually written, so a new table form or a new comment style cannot
 *    escape it by forgetting to call something.
 *
 * The comment rule is size_count.sh's verbatim: a line whose first
 * non-blank opens a block comment or a line comment is prose IN FULL, and a
 * block opener that does not close on its own line runs to the line that
 * closes it. The table rule is the note's §4.2: a line declaring
 * `static const ... <name>[N]... = {` opens an initializer that runs to
 * brace balance, and every byte of it — including a table of label
 * addresses' — is TABLE, not code.
 *
 * `--emit-main`'s appended `main()` is NOT excluded here, and does not need
 * to be: this runs on the emitter's own buffer, and cli/main.c appends
 * `main()` to its OUTPUT after pcrec_compile has returned. A diagnostic flag
 * therefore cannot move a refusal (the note's §4.2 requirement) by
 * construction rather than by a rule someone has to remember. */

/* Recognises the emitter's own table-open line (`static const ... [N]... = {`,
 * anchored on the `static const ` prefix and a `[...]= {` shape rather than a
 * type spelling) so pcrec_emit_size_measure can tell a jump/DFA table line from
 * ordinary emitted code. */
static bool emit_size_table_open(const char *ln, size_t n)
{
    /* `static const <type...> <rx_name>[<digits>]... = {` — anchored on the
     * right-hand `= {` and on the emitter's own `rx_` prefix rather than on a
     * type spelling, because a type pattern is what F1's first instrument
     * could not cross (`static const void *const`). */
    static const char kw[] = "static const ";
    const char *p = ln, *end = ln + n;
    while (p < end && (*p == ' ' || *p == '\t')) p++;
    if ((size_t)(end - p) < sizeof kw - 1) return false;
    if (memcmp(p, kw, sizeof kw - 1) != 0) return false;
    /* A dimension, then `= {` SOMEWHERE ON THE LINE — not necessarily at its
     * end. The first cut of this required the line to END with `{`, which is
     * true of the DFA's multi-line transition tables and FALSE of a table
     * written on ONE line, as the jump tables of the `^` walker were until
     * abi 122 (`static const void *const rx_targets_7[11] = { &&rx_s1, ... };`).
     * That cut counted 548,024 bytes of jump table as CODE on K41's second
     * witness — 1,218,674 instead of 670,650 — which is the same class of
     * defect as r40's F1 (an instrument that cannot see one emitted form) and
     * was caught the same way: by diffing this function against
     * tests/lib/size_count.sh and the design note's own measurements before
     * trusting it. */
    const char *lb = NULL;
    for (const char *q = p; q < end; q++) if (*q == '[') { lb = q; break; }
    if (!lb) return false;
    for (const char *q = lb; q + 1 < end; q++) {
        if (*q != '=') continue;
        const char *r = q + 1;
        while (r < end && (*r == ' ' || *r == '\t')) r++;
        if (r < end && *r == '{') return true;
    }
    return false;
}

/* Walks the emitted C source computing the PcrecEmitSize breakdown -- TOTAL bytes
 * including newlines, PROSE bytes for both comment styles, and TABLE bytes
 * bounded by an open table's own brace count -- that compile.c's
 * emit_size_total/emit_size_code price a compile against the size caps.
 * `*open_out` (optional) reports a text that ENDS inside a comment or a table,
 * which the SIMD bracket refuses (a bracket must measure the same standalone
 * as in place). */
PcrecEmitSize pcrec_emit_size_measure(const char *src, size_t len, bool *open_out)
{
    PcrecEmitSize z = { 0, 0, 0 };
    bool in_comment = false;
    int  in_table = 0;
    size_t i = 0;
    while (i < len) {
        size_t j = i;
        while (j < len && src[j] != '\n') j++;
        size_t lb = (j < len) ? (j - i + 1) : (j - i);  /* include the newline */
        const char *ln = src + i;
        size_t n = j - i;
        z.total += lb;

        const char *t = ln; size_t tn = n;
        while (tn && (*t == ' ' || *t == '\t')) { t++; tn--; }

        if (in_comment) {
            z.prose += lb;
            for (size_t k = 0; k + 1 < n; k++)
                if (ln[k] == '*' && ln[k + 1] == '/') { in_comment = false; break; }
        } else if (tn >= 2 && t[0] == '/' && t[1] == '*') {
            z.prose += lb;
            bool closed = false;
            for (size_t k = (size_t)(t - ln) + 2; k + 1 < n; k++)
                if (ln[k] == '*' && ln[k + 1] == '/') { closed = true; break; }
            if (!closed) in_comment = true;
        } else if (tn >= 2 && t[0] == '/' && t[1] == '/') {
            z.prose += lb;
        } else if (in_table) {
            z.tables += lb;
            for (size_t k = 0; k < n; k++) {
                if (ln[k] == '{') in_table++;
                else if (ln[k] == '}') in_table--;
            }
            if (in_table < 0) in_table = 0;
        } else if (emit_size_table_open(ln, n)) {
            z.tables += lb;
            int d = 0;
            for (size_t k = 0; k < n; k++) {
                if (ln[k] == '{') d++;
                else if (ln[k] == '}') d--;
            }
            in_table = d > 0 ? d : 0;
        }
        i = (j < len) ? j + 1 : j;
    }
    if (open_out) *open_out = in_comment || in_table;
    return z;
}

/* [EMIT-VERB] (D112) THE COMMENT GATE, at the three primitives every other
 * append in this file is built on (`pcrec_sb_text`, `pcrec_sb_field`, `pcrec_sb_row`,
 * `pcrec_sb_join`, the three `sb_stamp*`) — so a helper added later inherits the
 * gate instead of having to remember it. Inside a muted region an append is
 * a no-op: `len` does not advance, so the
 * caps see exactly the bytes the artifact will carry.
 *
 * NOT A FILTER OVER FINISHED TEXT. The class is decided at the emission site
 * and the text is never written, so nothing downstream has to recognise a
 * comment or repair a line — the failure mode a post-hoc strip would have. */
static inline bool sb_muted(const StrBuf *sb) { return sb->cmt_mute_depth != 0; }

/* Turns the comment gate on/off for `sb`; `on=false` starts dropping
 * NONESSENTIAL comment bytes at their emission site. */
void pcrec_sb_comments(StrBuf *sb, bool on) { sb->cmt_drop = !on; }

/* `sb`'s length as if no comment had ever been muted -- the size term's own
 * byte count, per StrBuf's own comment in internal.h. */
size_t pcrec_sb_len_uncut(const StrBuf *sb) { return sb->len + sb->cmt_dropped; }

/* An internal-error refusal from the SIMD bracket: through the buffer's
 * compile when it has one, an abort on a detached buffer (a broken invariant
 * of pcrec's own, not an allocation failure). A buffer that ran out of memory
 * inside a bracket is not one: its text is already refused (`StrBuf.oom`). */
static void sb_simd_fail(StrBuf *sb, const char *why)
{
    if (sb->oom) return;
    if (sb->cx) pcrec_ctx_fail(pcrec_err_chan(sb->cx), 0, "internal error: SIMD bracket: %s", why);
    abort();
}

/* Opens a CPU-guarded region ([MEMFN] RQ-3; StrBuf.simd_guarded): records
 * where it starts. It must start a line, so the region measures the same on
 * its own as in place, and brackets never nest. */
void pcrec_sb_simd_open(StrBuf *sb)
{
    if (sb->simd_open) sb_simd_fail(sb, "a bracket opened inside another");
    if (sb->len && sb->p[sb->len - 1] != '\n')
        sb_simd_fail(sb, "a bracket opened mid-line");
    sb->simd_open = true;
    sb->simd_at = sb->len;
    sb->simd_at_uncut = pcrec_sb_len_uncut(sb);
}

/* Closes the open region, which stands for no SIMD-off text. */
void pcrec_sb_simd_close(StrBuf *sb) { pcrec_sb_simd_close_as(sb, 0); }

/* Closes the open region: adds its uncut bytes to `simd_guarded` and its
 * written text's breakdown to `simd_size`, and counts the `off` SIMD-off code
 * bytes it stands for (StrBuf.simd_instead). The region must end a line and
 * must not end inside a comment or a table, or its standalone measure
 * would not be its contribution to the whole text's. */
void pcrec_sb_simd_close_as(StrBuf *sb, size_t off)
{
    if (!sb->simd_open) sb_simd_fail(sb, "a close with no open bracket");
    if (sb->len > sb->simd_at && sb->p[sb->len - 1] != '\n')
        sb_simd_fail(sb, "a bracket closed mid-line");
    bool open_at_end = false;
    PcrecEmitSize z = pcrec_emit_size_measure(sb->p ? sb->p + sb->simd_at : "",
                                              sb->len - sb->simd_at, &open_at_end);
    if (open_at_end) sb_simd_fail(sb, "a bracket closed inside a comment or a table");
    sb->simd_open = false;
    sb->simd_guarded += pcrec_sb_len_uncut(sb) - sb->simd_at_uncut;
    sb->simd_size.total  += z.total;
    sb->simd_size.prose  += z.prose;
    sb->simd_size.tables += z.tables;
    sb->simd_instead += (ptrdiff_t)off;
}

/* Counts the code bytes written since uncut length `at` as `off` bytes, the
 * SIMD-off text they stand for (StrBuf.simd_instead). Outside every bracket,
 * whose bytes no decision reads. */
void pcrec_sb_count_as(StrBuf *sb, size_t at, size_t off)
{
    if (sb->simd_open || sb->scaf_open)
        sb_simd_fail(sb, "a replaced piece counted inside a bracket");
    sb->simd_instead += (ptrdiff_t)off - (ptrdiff_t)(pcrec_sb_len_uncut(sb) - at);
}

/* Counts `off` SIMD-off code bytes that moved into a bracket, whose own count
 * took them out (StrBuf.simd_instead). */
void pcrec_sb_count_moved(StrBuf *sb, size_t off)
{
    sb->simd_instead += (ptrdiff_t)off;
}

/* [FINDALL-NEXT] Opens a SCAFFOLD region (StrBuf.scaf_guarded): the SIMD
 * bracket's rules, and never inside one. */
void pcrec_sb_scaffold_open(StrBuf *sb)
{
    if (sb->scaf_open || sb->simd_open)
        sb_simd_fail(sb, "a scaffold bracket opened inside a bracket");
    if (sb->len && sb->p[sb->len - 1] != '\n')
        sb_simd_fail(sb, "a scaffold bracket opened mid-line");
    sb->scaf_open = true;
    sb->scaf_at = sb->len;
    sb->scaf_at_uncut = pcrec_sb_len_uncut(sb);
}

/* Closes the open scaffold region: its uncut bytes into `scaf_guarded`, its
 * written text's breakdown into `scaf_size`. */
void pcrec_sb_scaffold_close(StrBuf *sb)
{
    if (!sb->scaf_open) sb_simd_fail(sb, "a scaffold close with no open bracket");
    if (sb->len > sb->scaf_at && sb->p[sb->len - 1] != '\n')
        sb_simd_fail(sb, "a scaffold bracket closed mid-line");
    bool open_at_end = false;
    PcrecEmitSize z = pcrec_emit_size_measure(sb->p ? sb->p + sb->scaf_at : "",
                                              sb->len - sb->scaf_at, &open_at_end);
    if (open_at_end) sb_simd_fail(sb, "a scaffold bracket closed inside a comment or a table");
    sb->scaf_open = false;
    sb->scaf_guarded += pcrec_sb_len_uncut(sb) - sb->scaf_at_uncut;
    sb->scaf_size.total  += z.total;
    sb->scaf_size.prose  += z.prose;
    sb->scaf_size.tables += z.tables;
}

/* [FINDALL-NEXT] Appends ONE CODE BYTE of scaffold mid-line (the second `_`
 * of a residual twin's name, pcrec_enc_twin_mark): a byte of a code line,
 * never a newline and never inside a bracket, counted as scaffold code. */
void pcrec_sb_scaffold_putc(StrBuf *sb, char ch)
{
    if (sb->scaf_open || sb->simd_open || ch == '\n')
        sb_simd_fail(sb, "a scaffold byte inside a bracket or as a newline");
    size_t at = pcrec_sb_len_uncut(sb);
    pcrec_sb_putc(sb, ch);
    size_t n = pcrec_sb_len_uncut(sb) - at;
    sb->scaf_guarded    += n;
    sb->scaf_size.total += n;
}

/* Fails `dst` as an allocation of its own would where `src` ran out of
 * memory, so a text built from parts never ships with one missing. */
void pcrec_sb_carry_oom(StrBuf *dst, const StrBuf *src)
{
    if (src->oom) pcrec_sb_nomem(dst);
}

/* Appends `src`'s text to `dst` and carries its guarded record, and its
 * failure (`pcrec_sb_carry_oom`), with it.
 * `cmt_dropped` is deliberately NOT carried: no reader of the destination's
 * uncut length existed for a spliced scratch buffer's dropped comments
 * before RQ-3, and none does now. */
void pcrec_sb_splice(StrBuf *dst, const StrBuf *src)
{
    if (dst->simd_open || src->simd_open || dst->scaf_open || src->scaf_open)
        sb_simd_fail(dst, "a splice with a bracket open");
    pcrec_sb_carry_oom(dst, src);
    pcrec_sb_puts(dst, src->p ? src->p : "");
    dst->layout_bytes     += src->layout_bytes;
    dst->scaf_guarded     += src->scaf_guarded;
    dst->scaf_size.total  += src->scaf_size.total;
    dst->scaf_size.prose  += src->scaf_size.prose;
    dst->scaf_size.tables += src->scaf_size.tables;
    dst->simd_guarded     += src->simd_guarded;
    dst->simd_instead     += src->simd_instead;
    dst->simd_size.total  += src->simd_size.total;
    dst->simd_size.prose  += src->simd_size.prose;
    dst->simd_size.tables += src->simd_size.tables;
}

/* `sb`'s length for a DECISION: uncut, minus every guarded byte, an open
 * bracket's included, each replaced piece counted as the SIMD-off text it
 * stands for (see StrBuf.simd_guarded, .simd_instead). No caller reaches the
 * `simd_instead` term today: the one caller outside this file measures the VM
 * body, which holds no replaced piece; the term keeps the one rule. */
size_t pcrec_sb_len_decide(const StrBuf *sb)
{
    size_t n = pcrec_sb_len_uncut(sb) - sb->simd_guarded - sb->layout_bytes
             - sb->scaf_guarded + (size_t)sb->simd_instead;
    if (sb->simd_open) n -= pcrec_sb_len_uncut(sb) - sb->simd_at_uncut;
    if (sb->scaf_open) n -= pcrec_sb_len_uncut(sb) - sb->scaf_at_uncut;
    return n;
}

/* `sb`'s caps breakdown for a DECISION: the written text's measure minus the
 * guarded text's. Exact because a closed bracket is whole lines that close
 * their own comments and tables (pcrec_sb_simd_close). */
PcrecEmitSize pcrec_sb_size_decide(const StrBuf *sb)
{
    PcrecEmitSize z = pcrec_emit_size_measure(sb->p ? sb->p : "", sb->len, NULL);
    z.total  -= sb->simd_size.total;
    z.total  += (size_t)sb->simd_instead;   /* K264 the replaced pieces' code bytes */
    z.total  -= sb->layout_bytes;    /* [ENTRY-TABLE] E1: the marks' code bytes */
    z.prose  -= sb->simd_size.prose;
    z.tables -= sb->simd_size.tables;
    z.total  -= sb->scaf_size.total;   /* [FINDALL-NEXT] the iterator's scaffold */
    z.prose  -= sb->scaf_size.prose;
    z.tables -= sb->scaf_size.tables;
    return z;
}

/* [ENTRY-TABLE] E1 a part-layout mark: the lead byte, `L`, `id` in two hex
 * digits, and with `line` a newline (a mark on a line of its own). Its bytes
 * are code bytes on a code line (a definition head, or its own line), so `pcrec_sb_size_decide`'s subtraction from `total`
 * alone is exact; inside a SIMD bracket it would be subtracted twice. */
void pcrec_sb_layout_mark(StrBuf *sb, unsigned id, bool line)
{
    static const char hex[] = "0123456789abcdef";
    if (sb->simd_open) sb_simd_fail(sb, "a part-layout mark inside a bracket");
    size_t before = sb->len;
    pcrec_sb_putc(sb, PCREC_PREFIX_LEAD);
    pcrec_sb_putc(sb, 'L');
    pcrec_sb_putc(sb, hex[(id >> 4) & 15u]);
    pcrec_sb_putc(sb, hex[id & 15u]);
    if (line) pcrec_sb_putc(sb, '\n');
    sb->layout_bytes += sb->len - before;
}

/* Enters one nested comment region, latching cmt_mute_depth the first time a
 * NONESSENTIAL comment opens while the gate is off, so nested comments mute
 * and later unmute as one span. */
void pcrec_sb_cmt_open(StrBuf *sb, PcrecCmtClass klass)
{
    sb->cmt_depth++;
    if (klass == PCREC_CMT_NONESSENTIAL && sb->cmt_drop && !sb->cmt_mute_depth)
        sb->cmt_mute_depth = sb->cmt_depth;
}

/* Leaves the innermost comment region, clearing the mute latch exactly when it
 * closes the span that set it; refuses to underflow on an unbalanced close
 * rather than leaving the buffer muted for the rest of the compile. */
void pcrec_sb_cmt_close(StrBuf *sb)
{
    /* An unbalanced close would leave the buffer muted for the rest of the
     * compile — silent, total, and exactly the shape that is hard to
     * attribute. It cannot happen from this tree's call sites (every open has
     * its close in the same function), so the guard is a floor, not a
     * mechanism: refuse to underflow. */
    if (sb->cmt_depth == 0) return;
    if (sb->cmt_mute_depth == sb->cmt_depth) sb->cmt_mute_depth = 0;
    sb->cmt_depth--;
}

/* Appends one byte, or -- muted -- counts it as dropped without writing it. */
void pcrec_sb_putc(StrBuf *sb, char c)
{
    if (sb_muted(sb)) { sb->cmt_dropped += 1; return; }
    if (!sb_grow(sb, 1)) return;
    sb->p[sb->len++] = c;
    sb->p[sb->len] = 0;
}

/* Appends a NUL-terminated string, or -- muted -- counts its length as dropped
 * without writing it. */
void pcrec_sb_puts(StrBuf *sb, const char *s)
{
    if (sb_muted(sb)) { sb->cmt_dropped += strlen(s); return; }
    size_t n = strlen(s);
    if (!sb_grow(sb, n)) return;
    memcpy(sb->p + sb->len, s, n);
    sb->len += n;
    sb->p[sb->len] = 0;
}

/* pcrec_sb_printf's body: measures the formatted length with one `vsnprintf`,
 * grows once, formats with a second -- or, muted, measures only and adds the
 * count to `cmt_dropped` so the size term still sees the true byte cost of a
 * dropped comment. Reached through a `va_list` so an ADAPTER that already
 * holds one can append formatted text (`pcrec_sb_fragfv`'s own reason, one
 * destination over); its one outside caller is the memfn kit's sink
 * (src/gen/memfn_sites.c), whose `vprintf` op is exactly that adapter. The
 * two `vsnprintf` calls read the SAME arguments through their own `va_copy`,
 * because a `va_list` is consumed by the traversal that measures it. */
void pcrec_sb_vprintf(StrBuf *sb, const char *fmt, va_list ap)
{
    if (sb_muted(sb)) {
        /* MEASURED, not skipped: the discarded byte count is what keeps the
         * two length-based decisions off this axis (see StrBuf.cmt_dropped).
         * One `vsnprintf` into nothing, on a path that then writes nothing. */
        va_list apm;
        va_copy(apm, ap);
        int nm = vsnprintf(NULL, 0, fmt, apm);
        va_end(apm);
        if (nm > 0) sb->cmt_dropped += (size_t)nm;
        return;
    }
    va_list ap2;
    va_copy(ap2, ap);
    int n = vsnprintf(NULL, 0, fmt, ap2);
    va_end(ap2);
    if (n < 0) abort();
    if (!sb_grow(sb, (size_t)n)) return;
    va_list ap3;
    va_copy(ap3, ap);
    vsnprintf(sb->p + sb->len, (size_t)n + 1, fmt, ap3);
    va_end(ap3);
    sb->len += (size_t)n;
}

/* Varargs wrapper over pcrec_sb_vprintf -- the buffer's one formatted-append
 * entry point. */
void pcrec_sb_printf(StrBuf *sb, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    pcrec_sb_vprintf(sb, fmt, ap);
    va_end(ap);
}

/* Hands the caller the buffer's string (allocating an empty one if nothing was
 * ever appended) and detaches it from `sb`, which is left empty and growable
 * again. Always a HEAP string the caller frees: a scratch builder's text is
 * the arena's, so it is copied out (a scratch text that only has to outlive
 * its function needs no take: `p` already does). NULL where a detached `sb`
 * ran out of memory, here or in any append before (K99); its storage is
 * freed. */
char *pcrec_sb_take(StrBuf *sb)
{
    (void)pcrec_err_chan(sb->cx);   /* D-7: a use, counted while lent */
    char *p = sb->oom ? NULL
            : sb->p && !sb->ar ? sb->p : strdup(sb->p ? sb->p : "");
    if (!p) {
        if (!sb->oom) pcrec_sb_nomem(sb);
        pcrec_sb_free(sb);
        return NULL;
    }
    sb->p = NULL;
    sb->len = sb->cap = 0;
    return p;
}

/* `pcrec_sb_take` for a listing with a `pcrec_error`: a NULL return has `err`
 * filled. */
char *pcrec_sb_take_err(StrBuf *sb, pcrec_error *err)
{
    char *p = pcrec_sb_take(sb);
    if (!p && err)
        *err = (pcrec_error){ .msg = PCREC_LISTING_NOMEM,
                              .input = PCREC_ERR_INPUT_PATTERN };
    return p;
}

/* Frees `sb`'s backing storage and resets it to the empty state (a scratch
 * builder's storage is the arena's: only the pointer is dropped). */
void pcrec_sb_free(StrBuf *sb)
{
    sb_unstore(sb, sb->p);
    sb->p = NULL;
    sb->len = sb->cap = 0;
    sb->oom = false;
}

/* Moves heap text storage from `src` into `dst` (see internal.h): the one
 * guard refuses arena storage on either side before anything moves, so a
 * refusal leaves both buffers as they were for the error path. */
void pcrec_sb_adopt(StrBuf *dst, StrBuf *src)
{
    if (dst->ar || src->ar) {
        Ctx *cx = dst->cx ? dst->cx : src->cx;
        if (cx) pcrec_ctx_fail(pcrec_err_chan(cx), 0, "internal error: pcrec_sb_adopt: arena storage");
        abort();
    }
    free(dst->p);
    dst->p = src->p;
    dst->len = src->len;
    dst->cap = src->cap;
    src->p = NULL;
    src->len = src->cap = 0;
    dst->oom = false;
    pcrec_sb_carry_oom(dst, src);
    src->oom = false;
}

/* ---- THE TEXT LAYER ([REVW.1] wave 1) -----------------------------------
 *
 * The contract, the two vocabularies and why they must not be swapped are
 * stated once, at the declarations in core/internal.h. What follows is the
 * implementation and nothing else.
 *
 * D108: DATA IN, TEXT OUT. Nothing below reads a `Ctx`, a walk or a machine,
 * so the future IR-consuming back-end calls the same functions unchanged. */

/* The tail both vocabularies share, and the reason this file has them at all:
 * before wave 1 it was written twice (syntax_dump.c's `put_text` and
 * rxt_source.c's `put_escaped`), with only one of the two dumps calling its
 * own copy. A byte no line-oriented frame can carry goes out by NUMBER;
 * printable bytes and UTF-8 continuation bytes are themselves, because the
 * escape protects the FRAMING and never transcodes the content. */
static void sb_frame_byte(StrBuf *sb, unsigned char c)
{
    if (c < 0x20 || c == 0x7f) pcrec_sb_printf(sb, "\\x%02x", c);
    else                       pcrec_sb_putc(sb, (char)c);
}

/* Appends `n` bytes of `s` through the frame-byte escape (sb_frame_byte,
 * above) -- the TEXT vocabulary's entry point for a length-carrying source. */
void pcrec_sb_textn(StrBuf *sb, const char *s, size_t n)
{
    if (!s) return;
    for (size_t i = 0; i < n; i++) sb_frame_byte(sb, (unsigned char)s[i]);
}

/* pcrec_sb_textn over a NUL-terminated string. */
void pcrec_sb_text(StrBuf *sb, const char *s)
{
    if (!s) return;
    pcrec_sb_textn(sb, s, strlen(s));
}

/* Appends `s` under the FIELD vocabulary: backslash, tab, newline and
 * carriage-return get their own two-character escapes and every other byte
 * goes through sb_frame_byte -- the escape a TSV producer uses for a value
 * that must never itself carry a field or line separator. */
void pcrec_sb_field(StrBuf *sb, const char *s)
{
    if (!s) return;
    for (const unsigned char *q = (const unsigned char *)s; *q; q++) {
        switch (*q) {
        case '\\': pcrec_sb_puts(sb, "\\\\"); break;
        case '\t': pcrec_sb_puts(sb, "\\t");  break;
        case '\n': pcrec_sb_puts(sb, "\\n");  break;
        case '\r': pcrec_sb_puts(sb, "\\r");  break;
        default:
            sb_frame_byte(sb, *q);
            break;
        }
    }
}

/* The declared per-frame table behind pcrec_sb_ctext (contract and the
 * reasoning for each row: the declaration in core/internal.h). Rows are read
 * FIRST-MATCH: `ctxs` is the set of frames a row applies to, `prev` the
 * previous SOURCE byte it requires (-1: any), `byte` the byte it rewrites.
 * Anything no row names, and that is not printable ASCII, takes `ctext_num`'s
 * frame spelling. */
#define CTX_BIT(c) (1u << (c))
#define CTX_CMT (CTX_BIT(PCREC_CTEXT_COMMENT) | CTX_BIT(PCREC_CTEXT_COMMENT_QUOTED))
#define CTX_ALL (CTX_CMT | CTX_BIT(PCREC_CTEXT_STRING))
static const struct {
    unsigned ctxs;
    int prev;
    unsigned char byte;
    const char *text;
} ctext_rows[] = {
    /* the two comment hazard pairs, judged against the byte just consumed */
    { CTX_CMT,                              '*', '/',  "\\x2f" },
    { CTX_CMT,                              '/', '*',  "\\x2a" },
    { CTX_BIT(PCREC_CTEXT_COMMENT_QUOTED),  -1,  '"',  "\\x22" },
    { CTX_BIT(PCREC_CTEXT_COMMENT_QUOTED),  -1,  '\\', "\\x5c" },
    { CTX_BIT(PCREC_CTEXT_STRING),          -1,  '"',  "\\\"" },
    { CTX_BIT(PCREC_CTEXT_STRING),          -1,  '\\', "\\\\" },
    { CTX_BIT(PCREC_CTEXT_STRING),          -1,  '?',  "\\?"  },
    { CTX_ALL,                              -1,  '\n', "\\n"  },
    { CTX_ALL,                              -1,  '\t', "\\t"  },
    { CTX_ALL,                              -1,  '\r', "\\r"  },
};
/* The numeric spelling per frame, indexed by PcrecCtext. */
static const char *const ctext_num[] = {
    [PCREC_CTEXT_COMMENT]        = "\\x%02x",
    [PCREC_CTEXT_COMMENT_QUOTED] = "\\x%02x",
    [PCREC_CTEXT_STRING]         = "\\%03o",
};

void pcrec_sb_ctext(StrBuf *sb, const unsigned char *s, size_t n, PcrecCtext ctx)
{
    if (!s) return;
    int prev = -1;
    for (size_t i = 0; i < n; i++) {
        unsigned char c = s[i];
        const char *text = NULL;
        for (size_t r = 0; r < sizeof ctext_rows / sizeof ctext_rows[0]; r++) {
            if ((ctext_rows[r].ctxs & CTX_BIT(ctx)) && ctext_rows[r].byte == c &&
                (ctext_rows[r].prev < 0 || ctext_rows[r].prev == prev)) {
                text = ctext_rows[r].text;
                break;
            }
        }
        if (text)                    pcrec_sb_puts(sb, text);
        else if (c >= 32 && c < 127) pcrec_sb_putc(sb, (char)c);
        else                         pcrec_sb_printf(sb, ctext_num[ctx], (unsigned)c);
        prev = c;
    }
}

void pcrec_sb_echo(StrBuf *sb, const char *v)
{
    pcrec_sb_putc(sb, '\'');
    pcrec_sb_ctext(sb, (const unsigned char *)v, strlen(v), PCREC_CTEXT_COMMENT);
    pcrec_sb_putc(sb, '\'');
}

const char *pcrec_sb_echoed(const StrBuf *sb)
{
    return sb->oom ? "a value not shown: out of memory" : sb->p;
}

/* Appends `names[0..n)` separated by `sep`, skipping a NULL entry -- the
 * unbounded join; a fixed-capacity destination uses its own bounded join
 * instead (see the declaration's own comment). */
void pcrec_sb_join(StrBuf *sb, const char *sep, const char *const *names, size_t n)
{
    for (size_t i = 0; i < n; i++) {
        if (i) pcrec_sb_puts(sb, sep);
        if (names[i]) pcrec_sb_puts(sb, names[i]);
    }
}

/* Appends `cells[0..ncell)` as one TAB-separated TSV row (through
 * pcrec_sb_text, so a cell's own tabs/newlines are escaped), terminated by a
 * newline. */
void pcrec_sb_row(StrBuf *sb, const char *const *cells, size_t ncell)
{
    for (size_t i = 0; i < ncell; i++) {
        if (i) pcrec_sb_putc(sb, '\t');
        pcrec_sb_text(sb, cells[i]);
    }
    pcrec_sb_putc(sb, '\n');
}

/* ---- THE FRAGMENT ([REVW.2] wave 2 stage 3) -----------------------------
 *
 * The contract is stated once, at the declaration in core/internal.h. This is
 * `pcrec_sb_printf`'s body with the destination changed: measure, allocate exactly,
 * format. The two `vsnprintf` calls read the SAME argument list through a
 * `va_copy`, because a `va_list` is consumed by the first traversal.
 *
 * `n + 1` is the allocation, not `n`: `vsnprintf` writes its NUL within the
 * size it is given, so a buffer of exactly `n` would hold `n - 1` bytes of
 * text and truncate — which is precisely the failure this primitive exists to
 * make impossible, and the one an off-by-one here would reintroduce silently.
 *
 * `n < 0` aborts, matching `pcrec_sb_printf`: a negative `vsnprintf` return is an
 * encoding error in a format string this tree wrote itself, not a condition a
 * pattern can provoke, so there is no diagnosis to route. */
/* pcrec_sb_fragfv's va_list body: measures the formatted length with one
 * `vsnprintf`, arena-allocates exactly n+1 bytes, formats with a second -- see
 * the banner above for why n+1 and why a negative length aborts. */
const char *pcrec_sb_fragfv(Arena *a, const char *fmt, va_list ap)
{
    va_list ap2;
    va_copy(ap2, ap);
    int n = vsnprintf(NULL, 0, fmt, ap2);
    va_end(ap2);
    if (n < 0) abort();
    char *out = pcrec_arena_alloc(a, (size_t)n + 1);
    va_list ap3;
    va_copy(ap3, ap);
    vsnprintf(out, (size_t)n + 1, fmt, ap3);
    va_end(ap3);
    return out;
}

/* Varargs wrapper over pcrec_sb_fragfv. */
const char *pcrec_sb_fragf(Arena *a, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    const char *out = pcrec_sb_fragfv(a, fmt, ap);
    va_end(ap);
    return out;
}

/* ---- THE STAMP ([REVW.2] wave 2, EP2 step 10 / lens 1 X8) ---------------
 *
 * The contract is stated once, at the declarations in core/internal.h. This
 * is the one implementation the three entry points share.
 *
 * `%-*s` AT WIDTH 0 IS THE UNPADDED CASE: a printf field width of zero states
 * no minimum, so `pcrec_sb_stampf` is `pcrec_sb_stampwf` with the padding asked for and
 * not supplied, rather than a second spelling of the line. The separator
 * space is emitted HERE and not inside the width, which is what makes a
 * padded name and an over-long one produce the same one-space minimum the
 * hand-written formats produced. */
static void sb_stampv(StrBuf *c, const char *upper, const char *name,
                      int namew, const char *off, const char *valfmt, va_list ap)
      __attribute__((format(printf, 6, 0)));

/* Writes a stamp line up to its value; returns where the value begins. */
size_t pcrec_sb_stamp_open(StrBuf *c, const char *upper, const char *name, int namew)
{
    pcrec_sb_printf(c, "#define %s_%-*s ", upper, namew, name);
    return c->len;
}

/* Ends a stamp line whose value was written from `at` on, and records the
 * stamp in its compile's Job: the value is the text just written, so the
 * record and the line cannot differ. */
void pcrec_sb_stamp_close(StrBuf *c, const char *upper, const char *name, size_t at)
{
    if (c->cx && c->cx->job && c->p && c->len >= at)
        pcrec_dec_note(c->cx, pcrec_sb_fragf(&c->cx->arena, "%s_%s", upper, name),
                       pcrec_sb_fragf(&c->cx->arena, "%.*s", (int)(c->len - at), c->p + at));
    pcrec_sb_putc(c, '\n');
}

/* ---- THE DECISION RECORD (register row 7a) ------------------------------
 *
 * The contract is at the declarations in core/internal.h. A list with a
 * cursor: a row goes in after the cursor, which moves onto it. The cursor
 * sits at the list's end except between `pcrec_dec_at_mark` and
 * `pcrec_dec_at_end`, when a finishing pass writes the stamps a mark in the
 * text stands for; a mark is a row with no name. */

/* Puts one row in at the cursor. */
static PcrecDecision *dec_insert(Ctx *cx, const char *stamp, const char *value)
{
    Job *job = cx->job;
    PcrecDecision *n = pcrec_arena_alloc(&cx->arena, sizeof *n);
    PcrecDecision **link = job->dec_at ? &job->dec_at->next : &job->decs;
    n->stamp = stamp;
    n->value = value;
    n->next = *link;
    *link = n;
    job->dec_at = n;
    return n;
}

void pcrec_dec_note(Ctx *cx, const char *stamp, const char *value)
{
    (void)dec_insert(cx, stamp, value);
}

bool pcrec_dec_is_str(Ctx *cx, const char *name, const char *str)
{
    const char *const stamp = pcrec_sb_fragf(&cx->arena, "%s_%s",
                                             pcrec_sb_upper(&cx->arena, cx->opt->prefix), name);
    const char *const value = pcrec_sb_fragf(&cx->arena, "\"%s\"", str);
    for (const PcrecDecision *d = cx->job->decs; d; d = d->next)
        if (d->stamp && !strcmp(d->stamp, stamp)) return !strcmp(d->value, value);
    return false;
}

void pcrec_dec_mark(Ctx *cx, PcrecDecMark m)
{
    cx->job->dec_mark[m] = dec_insert(cx, NULL, NULL);
}

void pcrec_dec_at_mark(Ctx *cx, PcrecDecMark m)
{
    if (!cx->job->dec_mark[m])
        pcrec_ctx_fail(pcrec_err_chan(cx), 0, "internal error: stamps rendered over a "
                       "mark the decision record does not hold");
    cx->job->dec_at = cx->job->dec_mark[m];
}

void pcrec_dec_at_end(Ctx *cx)
{
    PcrecDecision *d = cx->job->dec_at;
    while (d && d->next) d = d->next;
    cx->job->dec_at = d;
}

/* sb_stampv's body: one `#define NAME_key<pad> ` prefix (the separator space
 * written outside the width, so a padded and an over-long name both get
 * exactly one), the value formatted by `valfmt`, then a newline -- the STAMP
 * layer's one implementation, per the banner above. `off`, when not NULL, is
 * the value a SIMD-off compile writes here (its quotes included), which every
 * length decision counts in place of the one written (pcrec_sb_count_as). */
static void sb_stampv(StrBuf *c, const char *upper, const char *name,
                      int namew, const char *off, const char *valfmt, va_list ap)
{
    const size_t at = pcrec_sb_stamp_open(c, upper, name, namew);
    const size_t at_uncut = pcrec_sb_len_uncut(c);
    if (c->cx && c->cx->stamp_filter) {
        /* [COMPOUND] the compile's stamp filter (`Ctx.stamp_filter`) sees
         * the formatted value and answers the one to write; the line's shape
         * is this function's either way. */
        StrBuf v = pcrec_sb_scratch(&c->cx->arena);
        pcrec_sb_vprintf(&v, valfmt, ap);
        const char *nv = c->cx->stamp_filter(c->cx, name, v.p ? v.p : "");
        pcrec_sb_puts(c, nv ? nv : v.p ? v.p : "");
        pcrec_sb_free(&v);
    } else {
        pcrec_sb_vprintf(c, valfmt, ap);
    }
    if (off) pcrec_sb_count_as(c, at_uncut, strlen(off));
    pcrec_sb_stamp_close(c, upper, name, at);
}

/* Unpadded stamp: sb_stampv with namew=0, the banner's "%-*s at width 0" rule. */
void pcrec_sb_stampf(StrBuf *c, const char *upper, const char *name,
               const char *valfmt, ...)
{
    va_list ap;
    va_start(ap, valfmt);
    sb_stampv(c, upper, name, 0, NULL, valfmt, ap);
    va_end(ap);
}

/* Padded stamp: sb_stampv with a caller-given name width. */
void pcrec_sb_stampwf(StrBuf *c, const char *upper, const char *name, int namew,
                const char *valfmt, ...)
{
    va_list ap;
    va_start(ap, valfmt);
    sb_stampv(c, upper, name, namew, NULL, valfmt, ap);
    va_end(ap);
}

/* String-valued stamp: quotes `value` and delegates to pcrec_sb_stampf. */
void pcrec_sb_stamp_str(StrBuf *c, const char *upper, const char *name,
                  const char *value)
{
    pcrec_sb_stampf(c, upper, name, "\"%s\"", value);
}

/* sb_stampv with a SIMD-off value: one format, for the variadic list. */
static void sb_stamp_off(StrBuf *c, const char *upper, const char *name,
                         const char *off, const char *valfmt, ...)
      __attribute__((format(printf, 5, 6)));
static void sb_stamp_off(StrBuf *c, const char *upper, const char *name,
                         const char *off, const char *valfmt, ...)
{
    va_list ap;
    va_start(ap, valfmt);
    sb_stampv(c, upper, name, 0, off, valfmt, ap);
    va_end(ap);
}

/* K264 the string-valued stamp whose value names the CPU target or what it
 * admitted: the line carries `value` and every length decision counts it as
 * the SIMD-off compile's value `off` (StrBuf.simd_instead). */
void pcrec_sb_stamp_str_simd(StrBuf *c, const char *upper, const char *name,
                             const char *value, const char *off)
{
    sb_stamp_off(c, upper, name, pcrec_sb_fragf(&c->cx->arena, "\"%s\"", off),
                 "\"%s\"", value);
}

/* ---- THE UPPERCASED NAME ([REVW.2] wave 2; lens 10 item 2; D108) --------
 *
 * The contract is stated once, at the declaration in core/internal.h.
 *
 * `toupper` AND NOT AN ASCII TABLE, deliberately: this is `prefix_upper`'s
 * own body moved, byte for byte, and swapping in a locale-independent
 * uppercase would be a behaviour change smuggled inside a refactor. If this
 * tree ever wants ASCII-only folding here, that is its own change with its
 * own byte-identity argument. */
/* Arena-allocates an uppercased copy of `s` via `toupper` (locale-dependent,
 * deliberately -- see the banner above), the one shared body behind every
 * emitted upper-cased prefix. */
const char *pcrec_sb_upper(Arena *a, const char *s)
{
    size_t n = strlen(s);
    char *out = pcrec_arena_alloc(a, n + 1);
    for (size_t i = 0; i < n; i++)
        out[i] = (char)toupper((unsigned char)s[i]);
    out[n] = 0;
    return out;
}

/* Contract at the declaration. */
const char *pcrec_text_find(const char *p, const char *end, const char *needle,
                            size_t n)
{
    while ((size_t)(end - p) >= n &&
           (p = memchr(p, needle[0], (size_t)(end - p) - n + 1)) != NULL) {
        if (!memcmp(p, needle, n)) return p;
        p++;
    }
    return NULL;
}

/* ---- [K79] THE PREFIX RENDER (contract at the declaration) --------------- */

/* The caller's text `s` byte for byte, in a buffer still to be rendered: its
 * lead bytes are written so that the render gives them back. */
void pcrec_sb_verbatim(StrBuf *sb, const char *s)
{
    for (; *s; s++) {
        pcrec_sb_putc(sb, *s);
        if (*s == PCREC_PREFIX_LEAD) pcrec_sb_putc(sb, PCREC_PREFIX_LITERAL);
    }
}

/* Writes the rendering of `src[0..n)` into `dst` (at most `cap` bytes, no
 * NUL) and returns the FULL rendered length; `dst` NULL measures only. Sets
 * `*stray` when a lead byte is not followed by `q`/`Q` or by the byte that
 * makes it the caller's own (`pcrec_sb_verbatim`), copying that byte
 * through, so both callers share one scan and each picks its own policy. */
static size_t render_prefix(char *dst, size_t cap, const char *src, size_t n,
                            const char *prefix, bool *stray)
{
    size_t lp = strlen(prefix), o = 0;
    for (size_t i = 0; i < n; i++) {
        char ch = src[i];
        bool lo = false, up = false;
        if (ch == PCREC_PREFIX_LEAD && i + 1 < n) {
            lo = src[i + 1] == 'q';
            up = src[i + 1] == 'Q';
        }
        if (!lo && !up) {
            if (ch == PCREC_PREFIX_LEAD) {
                if (i + 1 < n && src[i + 1] == PCREC_PREFIX_LITERAL) i++;
                else *stray = true;
            }
            if (dst && o < cap) dst[o] = ch;
            o++;
            continue;
        }
        for (size_t k = 0; k < lp; k++, o++)
            if (dst && o < cap)
                dst[o] = up ? (char)toupper((unsigned char)prefix[k]) : prefix[k];
        i++;
    }
    return o;
}

/* Rewrites `sb`'s placeholders into a fresh exact-size buffer and swaps it
 * in; the old storage is freed only once the new one exists, so an
 * allocation failure leaves `sb` whole for the error path's pcrec_sb_free. */
bool pcrec_sb_render_prefix(StrBuf *sb, const char *prefix)
{
    (void)pcrec_err_chan(sb->cx);   /* D-7: a use, counted while lent */
    bool stray = false;
    if (!sb->p) return true;
    size_t n = render_prefix(NULL, 0, sb->p, sb->len, prefix, &stray);
    if (stray) return false;
    char *np = sb_store(sb, n + 1);
    if (!np) { pcrec_sb_nomem(sb); return true; }
    render_prefix(np, n, sb->p, sb->len, prefix, &stray);
    np[n] = 0;
    sb_unstore(sb, sb->p);
    sb->p = np;
    sb->len = n;
    sb->cap = n + 1;
    return true;
}

/* Renders `msg` in place through a stack copy, truncating to `cap` - 1. */
void pcrec_render_prefix_msg(char *msg, size_t cap, const char *prefix)
{
    bool stray = false;
    if (!cap || !strchr(msg, PCREC_PREFIX_LEAD)) return;
    char tmp[sizeof ((pcrec_error *)0)->msg];   /* the one caller's buffer */
    size_t n = strlen(msg);
    if (n >= sizeof tmp) n = sizeof tmp - 1;
    memcpy(tmp, msg, n);
    size_t o = render_prefix(msg, cap - 1, tmp, n, prefix, &stray);
    msg[o < cap - 1 ? o : cap - 1] = 0;
}
