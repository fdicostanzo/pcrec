/* message_fit.h -- a message composed into a buffer of a fixed size.
 *
 * `pcrec_error.msg` holds 256 bytes, and a message quotes text of any length:
 * a path, a line's value, another message. Every message that quotes such text
 * is composed here, so that the quoted text gives way and never the sentence.
 *
 * A message that fits is what `snprintf` writes. One that does not fit gives up,
 * in this order:
 *   1. its ADVICE: the rest of a format after PCREC_MESSAGE_ADVICE;
 *   2. the middle of its longest `%s` and `%.*s` arguments, each cut to one
 *      common length, `...` in place of what is gone. A precision written in
 *      the format is the length that argument keeps: `%.64s` is a digest,
 *      whole or not there. An argument after PCREC_MESSAGE_SAID is itself a
 *      message: its long words are what is cut, one by one, not its middle;
 *   3. its end, once every argument is at its least.
 * No UTF-8 character is cut in two.
 *
 * The formats are `printf`'s, with these limits: no field width on `%s`; a
 * written precision on `%s` is what the text KEEPS when the message is cut, not
 * a limit on one that fits, so the text must end in a NUL; a number of at most
 * 39 bytes; no negative precision as an argument; at most 48 parts (a format's
 * runs of text and its arguments, a quoted message two for each long word), the
 * rest is lost. One ADVICE mark at most; a SAID mark stands right before its
 * `%s`. Nothing here allocates. A leaf (shared/CLAUDE.md). */
#ifndef PCREC_SHARED_MESSAGE_FIT_H
#define PCREC_SHARED_MESSAGE_FIT_H

#include <stdarg.h>
#include <stdbool.h>
#include <stddef.h>

#define PCREC_MESSAGE_ADVICE "\f"
#define PCREC_MESSAGE_SAID   "\v"

/* One piece of a message: a run of a format's own text, or one argument. */
typedef struct {
    const char *text;       /* NULL: `num` holds it */
    size_t      n, least;   /* its bytes, and those it keeps (`n`: all) */
    bool        advice;
    char        num[40];    /* a number, rendered */
} PcrecMessagePart;

/* A message in parts, zeroed before the first `add`. The formats and the
 * arguments must live until `put`. */
typedef struct {
    PcrecMessagePart part[48];
    size_t           nparts;
} PcrecMessage;

/* Appends what `fmt` says to `m`. */
void pcrec_message_add(PcrecMessage *m, const char *fmt, ...)
    __attribute__((format(printf, 2, 3)));
void pcrec_message_vadd(PcrecMessage *m, const char *fmt, va_list ap)
    __attribute__((format(printf, 2, 0)));

/* Writes `m` into `out`, `cap` bytes with the NUL (at least 1), cut as above. */
void pcrec_message_put(const PcrecMessage *m, char *out, size_t cap);

/* The two in one, for a message of one format. */
void pcrec_message_fit(char *out, size_t cap, const char *fmt, ...)
    __attribute__((format(printf, 3, 4)));
void pcrec_message_vfit(char *out, size_t cap, const char *fmt, va_list ap)
    __attribute__((format(printf, 3, 0)));

#endif
