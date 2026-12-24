/* message.h -- text that may hold somebody else's bytes, on its way to a
 * terminal.
 *
 * A message quotes what it refuses: a path, a line of a library, a value of a
 * bundle. A control byte among them is an instruction to the terminal (a
 * carriage return and an escape sequence overwrite the location the message
 * began with), so each is written as an escape, a code header's echo's
 * spellings (`\r`, `\n`, `\t`, `\x1b`). Printable ASCII, a backslash included,
 * and well-formed UTF-8 are written as they are. Two binaries compile this
 * separately (shared/CLAUDE.md); a leaf.
 */
#ifndef PCREC_SHARED_MESSAGE_H
#define PCREC_SHARED_MESSAGE_H

#include <stdarg.h>
#include <stdio.h>

/* Writes `s` to `out`, escaped as above: every byte below 0x20, 0x7f, every
 * byte that is not part of well-formed UTF-8, and the control characters
 * U+0080 to U+009F. */
void pcrec_message_text(FILE *out, const char *s);

/* Writes `who` as it is, then the formatted message escaped (a line break in
 * the format is escaped too: a message is one line), then a line break. A
 * message over 8191 bytes is cut there and ends in " ...". Allocates nothing. */
void pcrec_message_line(FILE *out, const char *who, const char *fmt, va_list ap)
    __attribute__((format(printf, 3, 0)));

#endif
