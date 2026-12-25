/* strstr_work.c — how much text one compile hands to strstr (K158).
 *
 * usage: strstr_work vm|auto PATTERN_FILE
 *
 * It counts the text given to strlen too: a loop that looks for the end of the
 * text again at each hit is the same defect without a strstr.
 *
 * Defines its own strstr, which the library's objects bind to, and charges
 * each call the whole length of its haystack: what a checking C library reads
 * on every call (AddressSanitizer's strstr takes the haystack's length
 * first), however near the match is. A loop that asks again from the last hit
 * over a growing text is therefore quadratic here, while it is linear on a
 * plain libc and no clock shows it. Prints `STRSTR rc=R calls=C bytes=B
 * len=L out=O`, L the bytes strlen walked, O the length of the C text produced. The size limits are raised:
 * the shapes that grow a text far are past the shipped ones. */
#include <pcrec.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned long long calls, bytes, lens;

static size_t len_of(const char *s)
{
    const char *p = s;
    while (*p) p++;
    return (size_t)(p - s);
}

#undef strlen
size_t strlen(const char *s)
{
    const size_t n = len_of(s);
    lens += n;
    return n;
}

#undef strstr   /* a macro in a C23 <string.h> */
char *strstr(const char *h, const char *needle)
{
    const size_t n = len_of(needle);
    calls++;
    bytes += len_of(h);
    for (; (h = strchr(h, needle[0])) != NULL && *h; h++)
        if (strncmp(h, needle, n) == 0) return (char *)h;
    return NULL;
}

int main(int argc, char **argv)
{
    if (argc != 3) return 2;
    static char pat[1 << 22];
    FILE *f = fopen(argv[2], "rb");
    if (!f) return 2;
    pat[fread(pat, 1, sizeof pat - 1, f)] = '\0';
    fclose(f);
    pcrec_options o;
    pcrec_output out;
    pcrec_error err;
    pcrec_default_options(&o);
    o.features = "all";
    o.engine = strcmp(argv[1], "vm") == 0 ? PCREC_ENGINE_VM : PCREC_ENGINE_AUTO;
    o.max_emit_code_bytes = o.max_emit_bytes = UINT64_MAX / 2;
    memset(&out, 0, sizeof out);
    const int rc = pcrec_compile(pat, &o, &out, &err);
    printf("STRSTR rc=%d calls=%llu bytes=%llu len=%llu out=%zu\n", rc, calls, bytes, lens,
           rc == 0 && out.c_src ? len_of(out.c_src) : (size_t)0);
    if (rc == 0) pcrec_output_free(&out);
    return 0;
}
