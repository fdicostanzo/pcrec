/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/kit_kb.c — THE TEXT BUFFER (kb over the caller's mf_arena), a sink over it (kb_sink), and the sink writers (kit_fail, kit_flush, kit_sink_ok, kit_out, kit_compiler_block): the kit's leaf (ARV-7, B-s3; moved from compose.c).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"

/* ---- kb ------------------------------------------------------------------ */

void kb_init(kb *b, mf_arena *a)
{
    memset(b, 0, sizeof *b);
    b->a = a;
}

/* Grows to hold `need` more bytes plus a terminator, by doubling; the old
 * block stays in the arena (the arena owns it). */
static int kb_reserve(kb *b, size_t need)
{
    if (b->oom) return 0;
    if (b->len + need + 1 <= b->cap) return 1;
    size_t cap = b->cap ? b->cap : 256;
    while (cap < b->len + need + 1) cap *= 2;
    char *p = b->a->alloc(b->a->u, cap);
    if (!p) { b->oom = 1; return 0; }
    if (b->len) memcpy(p, b->p, b->len);
    p[b->len] = '\0';
    b->p = p;
    b->cap = cap;
    return 1;
}

void kb_putn(kb *b, const char *s, size_t n)
{
    if (!kb_reserve(b, n)) return;
    memcpy(b->p + b->len, s, n);
    b->len += n;
    b->p[b->len] = '\0';
}

void kb_puts(kb *b, const char *s)
{
    kb_putn(b, s, strlen(s));
}

/* Appends `fmt` over `ap` (the caller's list, left unread: it is copied). */
static void kb_vput(kb *b, const char *fmt, va_list ap)
{
    va_list cp;
    va_copy(cp, ap);
    int need = vsnprintf(NULL, 0, fmt, cp);
    va_end(cp);
    if (need < 0 || !kb_reserve(b, (size_t)need)) return;
    va_copy(cp, ap);
    vsnprintf(b->p + b->len, (size_t)need + 1, fmt, cp);
    va_end(cp);
    b->len += (size_t)need;
}

void kb_printf(kb *b, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    kb_vput(b, fmt, ap);
    va_end(ap);
}

static void kb_sink_puts(void *u, const char *s) { kb_puts(u, s); }
static void kb_sink_vprintf(void *u, const char *fmt, va_list ap) { kb_vput(u, fmt, ap); }

mf_sink kb_sink(kb *b)
{
    mf_sink s = { .u = b, .puts = kb_sink_puts, .vprintf = kb_sink_vprintf };
    return s;
}

int kit_fail(mf_art *art, const char *fmt, ...)
{
    if (art && !art->err[0]) {
        va_list ap;
        va_start(ap, fmt);
        vsnprintf(art->err, sizeof art->err, fmt, ap);
        va_end(ap);
    }
    return -1;
}

int kit_nomem(mf_art *art, const char *who)
{
    kit_fail(art, "%s: out of memory", who);
    return MF_NOMEM;
}

/* Writes a finished buffer to the sink; fails loudly on a dropped write. */
int kit_flush(mf_art *art, kb *b, mf_sink *out, const char *who)
{
    if (b->oom) return kit_fail(art, "%s: out of memory", who);
    if (b->len) {
        if (!out || !out->puts)
            return kit_fail(art, "%s: no sink to write to", who);
        out->puts(out->u, b->p);
    }
    return 0;
}

int kit_sink_ok(mf_art *art, const mf_sink *o, const char *who)
{
    if (!o || !o->puts || !o->vprintf)
        return kit_fail(art, "%s: the sink offers no puts/vprintf", who);
    return 0;
}

void kit_out(mf_sink *o, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    o->vprintf(o->u, fmt, ap);
    va_end(ap);
}

/* Writes a macro defined per compiler: under gcc (a GNU C compiler that is
 * not clang) NAME(PARAMS) is gnu_arm, under every other compiler else_arm;
 * with gnu_arm NULL, the one line `#define NAME(PARAMS) <else_arm>`. THE ONE
 * WRITER OF A COMPILER BLOCK'S `#define` LINES (D252 ruling 1, D155 add. 1,
 * r454 F1; walk_bound.md §4.1): `cond` is the only compiler test in kit
 * text but targets.c's MF_NEEDS. gnu_arm and else_arm are FINISHED TEXT,
 * each everything after `#define NAME(PARAMS) `, its newline included,
 * built by the caller before this call (decision before print). The whole
 * block is ONE kit_out, so it cannot stop halfway (r447 FI-11). -1 where
 * the sink offers no vprintf (no byte written), else 0. */
int kit_compiler_block(mf_sink *o, const char *name, const char *params, const char *gnu_arm,
                       const char *else_arm)
{
    static const char cond[] = "#if defined(__GNUC__) && !defined(__clang__)\n";
    if (!o || !o->vprintf) return -1;
    if (gnu_arm)
        kit_out(o, "%s#define %s(%s) %s#else\n#define %s(%s) %s#endif\n", cond, name, params, gnu_arm,
                name, params, else_arm);
    else
        kit_out(o, "#define %s(%s) %s", name, params, else_arm);
    return 0;
}
