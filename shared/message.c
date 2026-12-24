/* message.c -- see message.h. */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "message.h"

/* The length of the well-formed UTF-8 character `s` starts with, or 0: for a
 * byte that starts none, and for the controls U+0080 to U+009F. `s` ends in a
 * NUL, which continues no character, so nothing past it is read. */
static size_t text_len(const unsigned char *s)
{
    static const struct { unsigned char lo, hi, len, min2, max2; } lead[] = {
        { 0xC2, 0xC2, 2, 0xA0, 0xBF }, { 0xC3, 0xDF, 2, 0x80, 0xBF },
        { 0xE0, 0xE0, 3, 0xA0, 0xBF }, { 0xE1, 0xEC, 3, 0x80, 0xBF },
        { 0xED, 0xED, 3, 0x80, 0x9F }, { 0xEE, 0xEF, 3, 0x80, 0xBF },
        { 0xF0, 0xF0, 4, 0x90, 0xBF }, { 0xF1, 0xF3, 4, 0x80, 0xBF },
        { 0xF4, 0xF4, 4, 0x80, 0x8F },
    };
    if (s[0] < 0x80) return s[0] >= 0x20 && s[0] != 0x7F;
    for (size_t i = 0; i < sizeof lead / sizeof lead[0]; i++) {
        if (s[0] < lead[i].lo || s[0] > lead[i].hi) continue;
        if (s[1] < lead[i].min2 || s[1] > lead[i].max2) return 0;
        for (size_t k = 2; k < lead[i].len; k++)
            if ((s[k] & 0xC0) != 0x80) return 0;
        return lead[i].len;
    }
    return 0;
}

void pcrec_message_text(FILE *out, const char *s)
{
    const unsigned char *p = (const unsigned char *)s;
    while (*p) {
        const size_t n = text_len(p);
        if (n) fwrite(p, 1, n, out);
        else if (*p == '\n') fputs("\\n", out);
        else if (*p == '\r') fputs("\\r", out);
        else if (*p == '\t') fputs("\\t", out);
        else fprintf(out, "\\x%02x", *p);
        p += n ? n : 1;
    }
}

void pcrec_message_line(FILE *out, const char *who, const char *fmt, va_list ap)
{
    char text[8192];   /* no allocation: the message may be that memory ran out */
    const int n = vsnprintf(text, sizeof text, fmt, ap);
    fputs(who, out);
    pcrec_message_text(out, text);
    fputs(n >= (int)sizeof text ? " ...\n" : "\n", out);
}
