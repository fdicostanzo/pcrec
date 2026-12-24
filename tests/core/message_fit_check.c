/* tests/core/message_fit_check.c -- a message that is too long loses the middle
 * of what it quotes, never the sentence (shared/message_fit.h, review r345 F2).
 *
 * 1. Hand-written results, one per rule of the header.
 * 2. A sweep over the lengths of the quoted texts, in two alphabets (one byte
 *    and two bytes a character). Its oracle is `snprintf` into an oversized
 *    buffer for a message that fits, and for one that does not the rules read
 *    off the result: shorter than the buffer, whole characters, the sentence's
 *    own words all there in order, the digest whole. Each side of "fits" is
 *    counted, and an empty one fails. */
#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#include "../shared/message_fit.h"

static int fails = 0;
static void say(int good, const char *what)
{
    printf("%s: %s\n", good ? "PASS" : "FAIL", what);
    fails += !good;
}

/* `want` is the message in a buffer of 40 bytes. */
static void row(const char *what, const char *want, const char *fmt, ...)
    __attribute__((format(printf, 3, 4)));
static void row(const char *what, const char *want, const char *fmt, ...)
{
    char out[41];
    va_list ap;
    memset(out, '#', sizeof out);
    va_start(ap, fmt);
    pcrec_message_vfit(out, 40, fmt, ap);
    va_end(ap);
    const int good = !strcmp(out, want) && out[40] == '#';
    say(good, what);
    if (!good) printf("  got  '%.40s'\n  want '%s'\n", out, want);
}

#define AZ "abcdefghijklmnopqrstuvwxyz"
#define E5 "\u00e9\u00e9\u00e9\u00e9\u00e9"

static void rows(void)
{
    const char *volatile none = NULL;
    row("a message that fits is printf's", "a.c:12: 'x' -3 7f 4294967296 50% q",
        "%s:%zu: '%s' %d %02x %llu 50%% %c", "a.c", (size_t)12, "x", -3, 0x7fu, 4294967296ULL, 'q');
    row("39 bytes fit", AZ ": no such fil", "%s: no such fil", AZ);
    row("a long path loses its middle", "abcdefg...lmnopqrstuvwxyz: no such file", "%s: no such file", AZ);
    row("no character is cut", "\u00e9\u00e9\u00e9...\u00e9\u00e9" E5 ": no such file", "%s: no such file",
        E5 E5 "\u00e9\u00e9\u00e9");
    row("two long texts are cut to one length, a short one is whole", "abcd...qrstuvwxyz ab abcd...qrstuvwxyz",
        "%s %s %s", AZ, "ab", AZ);
    row("a slice is cut like a string", "abcdefg...pqrstuvwxyzabcd: no such file", "%.*s: no such file", 30, AZ AZ);
    row("advice that fits stays", "it is bad; mend it", "it is bad" PCREC_MESSAGE_ADVICE "; mend it");
    row("advice goes before any text is cut", AZ " is bad", "%s is bad" PCREC_MESSAGE_ADVICE "; mend it", AZ);
    row("a written precision is what a text keeps", "abcde...qrstuvwxyz abcde...opqrstuvwxyz", "%s %.20s", AZ, AZ);
    row("a quoted message that fits is whole", "f.rxt:1: l.rxt:22: bad", "%s:1: " PCREC_MESSAGE_SAID "%s", "f.rxt", "l.rxt:22: bad");
    row("a quoted message loses its long words' middles", "abcd...rstuvwxyz: abcd...stuvwxyz: gone", "%s: " PCREC_MESSAGE_SAID "%s", AZ, AZ ": gone");
    row("a sentence too long for the buffer loses its end", "a sentence of more than the forty bytes",
        "a sentence of more than the forty bytes there are");
    row("an argument keeps 16 bytes, and then the end goes", "abcd...rstuvwxyz abcd...rstuvwxyz abcd.", "%s %s %s", AZ, AZ, AZ);
    row("a text that is not there", "x (null) y", "x %s y", none);
    row("... and no character is cut there", "a " E5 E5 E5 "\u00e9\u00e9\u00e9", "a " E5 E5 E5 E5);
}

/* What 40 bytes cannot show: a quoted message of 14 words longer than an
 * argument's least keeps its last word: 13 pieces of text and 14 words are not too many parts. */
static void many(void)
{
    static const char w[] = "aaaaaaaaaaaaaaaaaaaa";
    char said[400], out[256];
    size_t at = 0;
    for (int i = 0; i < 14; i++) at += (size_t)sprintf(said + at, "%s ", w);
    sprintf(said + at, "END");
    pcrec_message_fit(out, sizeof out, PCREC_MESSAGE_SAID "%s", said);
    say(strlen(out) == 14 * 18 + 3 && !strcmp(out + 14 * 18, "END"),
        "a quoted message of 14 long words keeps its last word");
}

/* `n` characters of `unit` bytes each, no two neighbours alike. */
static const char *text(char *buf, size_t n, int unit)
{
    char *p = buf;
    for (size_t i = 0; i < n; i++) {
        if (unit == 2) *p++ = (char)0xC3;
        *p++ = (char)(unit == 2 ? 0xA0 + i % 26 : 'a' + i % 26);
    }
    *p = 0;
    return buf;
}

static int whole_utf8(const char *s)
{
    for (; *s; s++) {
        if ((unsigned char)*s == 0xC3) { if (((unsigned char)*++s & 0xC0) != 0x80) return 0; }
        else if ((unsigned char)*s >= 0x80) return 0;
    }
    return 1;
}

static void sweep(void)
{
    static const char digest[] = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
    static char a[1024], b[1024], full[4096];
    long fit = 0, cut = 0, wrong = 0;
    for (int unit = 1; unit <= 2; unit++)
        for (size_t na = 0; na <= 300; na += 3)
            for (size_t nb = 0; nb <= 300; nb += 7) {
                char out[256];
                text(a, na, unit);
                text(b, nb, unit);
                pcrec_message_fit(out, sizeof out, "[tag] %s:%zu: LIB %s: PIN MISMATCH %.64s"
                                  PCREC_MESSAGE_ADVICE "; ADVICE", a, na, b, digest);
                const int n = snprintf(full, sizeof full, "[tag] %s:%zu: LIB %s: PIN MISMATCH %s; ADVICE",
                                       a, na, b, digest);
                if (n < (int)sizeof out) { fit++; wrong += strcmp(out, full) != 0; continue; }
                cut++;
                const char *p = strstr(out, ": LIB ");
                p = p ? strstr(p, ": PIN MISMATCH ") : NULL;
                wrong += !p || strcmp(p + strlen(": PIN MISMATCH "), digest) || strlen(out) > 255 || !whole_utf8(out);
            }
    printf("INFO: %ld messages that fit, %ld that do not\n", fit, cut);
    say(fit > 100 && cut > 1000 && !wrong, "the sweep: whole when it fits, else the sentence and the digest whole");
}

int main(void)
{
    rows();
    many();
    sweep();
    return fails != 0;
}
