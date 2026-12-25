/* message_fit.c -- see message_fit.h. */
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "message_fit.h"

/* What an argument keeps when nothing says otherwise: enough of a path's end
 * to know the file by. */
enum { LEAST = 16 };

/* Is `c` a byte inside a UTF-8 character, not its first? */
static bool inside(char c)
{
    return ((unsigned char)c & 0xC0) == 0x80;
}

/* The next part of `m`, or NULL when it holds all it can. */
static PcrecMessagePart *part_new(PcrecMessage *m, bool advice)
{
    if (m->nparts == sizeof m->part / sizeof *m->part) return NULL;
    PcrecMessagePart *p = &m->part[m->nparts++];
    memset(p, 0, sizeof *p);
    p->advice = advice;
    return p;
}

/* Appends `text[0..n)`, which keeps `least` bytes when it must give way. */
static void text_add(PcrecMessage *m, bool advice, const char *text, size_t n, size_t least)
{
    PcrecMessagePart *p = n ? part_new(m, advice) : NULL;
    if (!p) return;
    p->text = text;
    p->n = n;
    p->least = least < n ? least : n;
}

/* Appends the message `s[0..n)`: a word longer than an argument's least can
 * give way, the text between two such words cannot. */
static void said_add(PcrecMessage *m, bool advice, const char *s, size_t n)
{
    size_t done = 0;                    /* `s[0..done)` is in `m` */
    for (size_t at = 0; at < n;) {
        size_t end = at;
        while (end < n && s[end] != ' ') end++;
        if (end - at > LEAST) {
            text_add(m, advice, s + done, at - done, SIZE_MAX);
            text_add(m, advice, s + at, end - at, LEAST);
            done = end;
        }
        at = end + 1;
    }
    text_add(m, advice, s + done, n - done, SIZE_MAX);
}

/* Appends a format's own text, which never gives way, and turns `*advice` on
 * at the mark. */
static void own_text(PcrecMessage *m, bool *advice, const char *s, size_t n)
{
    const char *mark = *advice ? NULL : memchr(s, *PCREC_MESSAGE_ADVICE, n);
    if (mark) {
        text_add(m, false, s, (size_t)(mark - s), SIZE_MAX);
        *advice = true;
        n -= (size_t)(mark + 1 - s);
        s = mark + 1;
    }
    text_add(m, *advice, s, n, SIZE_MAX);
}

void pcrec_message_vadd(PcrecMessage *m, const char *fmt, va_list ap)
{
    bool advice = false;
    const char *f = fmt;
    while (*f) {
        const size_t run = strcspn(f, "%");
        const bool said = run && f[run] && f[run - 1] == *PCREC_MESSAGE_SAID;
        own_text(m, &advice, f, run - said);
        f += run;
        if (!*f) break;
        if (f[1] == '%') { own_text(m, &advice, f, 1); f += 2; continue; }

        /* one conversion: `spec` is its text with each `*` filled in */
        char spec[48];
        size_t k = 0;
        int star = -1;              /* the precision, when it is an argument */
        long prec = -1;             /* ... when the format writes it */
        const char *q = f;
        spec[k++] = *q++;
        for (; *q && strchr("-+ #0123456789.*hljztL", *q) && k < sizeof spec - 14; q++) {
            if (*q == '*') {
                const int v = va_arg(ap, int);
                if (q[-1] == '.') star = v;
                k += (size_t)snprintf(spec + k, sizeof spec - k, "%d", v);
                continue;
            }
            if (*q == '.' && q[1] != '*') prec = 0;
            else if (prec >= 0 && *q >= '0' && *q <= '9') prec = 10 * prec + (*q - '0');
            spec[k++] = *q;
        }
        const char conv = *q;
        const char len = q[-1], len2 = k > 1 ? spec[k - 2] : 0;
        spec[k] = conv;
        spec[k + (conv != 0)] = 0;

        if (conv == 's') {
            const char *s = va_arg(ap, const char *);
            if (!s) s = "(null)";
            const size_t n = star >= 0 ? strnlen(s, (size_t)star) : strlen(s);
            if (said) said_add(m, advice, s, n);
            else text_add(m, advice, s, n, prec >= 0 ? (size_t)prec : LEAST);
            f = q + 1;
            continue;
        }
        PcrecMessagePart *p = conv ? part_new(m, advice) : NULL;
        if (!p) return;
        char *b = p->num;
        const size_t bn = sizeof p->num;
        int w;
        if (conv == 'p')                           w = snprintf(b, bn, spec, va_arg(ap, void *));
        else if (strchr("eEfFgGaA", conv))         w = len == 'L' ? snprintf(b, bn, spec, va_arg(ap, long double))
                                                                  : snprintf(b, bn, spec, va_arg(ap, double));
        else if (len == 'l' && len2 == 'l')        w = snprintf(b, bn, spec, va_arg(ap, long long));
        else if (len == 'l')                       w = snprintf(b, bn, spec, va_arg(ap, long));
        else if (len == 'j')                       w = snprintf(b, bn, spec, va_arg(ap, intmax_t));
        else if (len == 'z')                       w = snprintf(b, bn, spec, va_arg(ap, size_t));
        else if (len == 't')                       w = snprintf(b, bn, spec, va_arg(ap, ptrdiff_t));
        else                                       w = snprintf(b, bn, spec, va_arg(ap, int));
        p->n = w < 0 ? 0 : (size_t)w < bn ? (size_t)w : bn - 1;
        p->least = p->n;
        f = q + 1;
    }
}

/* The bytes `p` takes when each argument may have `level` of them. */
static size_t part_size(const PcrecMessagePart *p, size_t level)
{
    const size_t most = level > p->least ? level : p->least;
    return p->n < most ? p->n : most;
}

/* The bytes of `m` at `level`, its advice with it or not. */
static size_t total(const PcrecMessage *m, size_t level, bool advice)
{
    size_t n = 0;
    for (size_t i = 0; i < m->nparts; i++)
        if (advice || !m->part[i].advice) n += part_size(&m->part[i], level);
    return n;
}

/* The text being written: `at` of `cap` bytes, `full` once something did not
 * fit, after which nothing more is taken. */
typedef struct { char *out; size_t at, cap; bool full; } Out;
static void out_put(Out *o, const char *s, size_t n)
{
    if (o->full) return;
    const size_t room = o->cap - 1 - o->at;
    if (n > room) {
        o->full = true;
        n = room;
        for (int i = 0; i < 3 && n && inside(s[n]); i++) n--;
    }
    memcpy(o->out + o->at, s, n);
    o->at += n;
}

/* Writes `s[0..n)` in at most `max` bytes: whole, or its head and its end
 * around `...`. The end is the larger part: a path ends in the file's own
 * name, and a message in what is wrong. */
static void out_cut(Out *o, const char *s, size_t n, size_t max)
{
    if (n <= max) { out_put(o, s, n); return; }
    const size_t keep = max > 3 ? max - 3 : 0;
    size_t head = keep / 3, tail = n - (keep - head);
    for (int i = 0; i < 3 && head && inside(s[head]); i++) head--;
    for (int i = 0; i < 3 && tail < n && inside(s[tail]); i++) tail++;
    out_put(o, s, head);
    out_put(o, "...", 3);
    out_put(o, s + tail, n - tail);
}

void pcrec_message_put(const PcrecMessage *m, char *out, size_t cap)
{
    const bool advice = total(m, SIZE_MAX, true) < cap;
    size_t level = SIZE_MAX;
    if (total(m, level, advice) >= cap)
        for (level = cap; level && total(m, level, advice) >= cap;) level--;
    Out o = { out, 0, cap, false };
    for (size_t i = 0; i < m->nparts; i++) {
        const PcrecMessagePart *p = &m->part[i];
        if (advice || !p->advice)
            out_cut(&o, p->text ? p->text : p->num, p->n, part_size(p, level));
    }
    o.out[o.at] = 0;
}

void pcrec_message_add(PcrecMessage *m, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    pcrec_message_vadd(m, fmt, ap);
    va_end(ap);
}

void pcrec_message_vfit(char *out, size_t cap, const char *fmt, va_list ap)
{
    PcrecMessage m = { 0 };
    pcrec_message_vadd(&m, fmt, ap);
    pcrec_message_put(&m, out, cap);
}

void pcrec_message_fit(char *out, size_t cap, const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    pcrec_message_vfit(out, cap, fmt, ap);
    va_end(ap);
}
