/* tests/captures/moving_guard.c -- [ENG-TDFA] step T2: what an artifact with moving groups answers at EVERY start, those inside a
 * UTF-8 character too, which fixed_drv.c leaves out because libpcre2 has no answer there (review r418 F5). Built like it with
 * -DART="\"file.c\"". Each argument is one subject in hex; one line a start: the start, then the answer of rx_search, the same
 * with no array, rx_match, rx_match_caps. moving_check.py says what they have to be. */
#include ART
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int hex(int c) { return c <= '9' ? c - '0' : c - 'a' + 10; }

int main(int argc, char **argv)
{
    for (int a = 1; a < argc; a++) {
        const size_t n = strlen(argv[a]) / 2;
        unsigned char *s = malloc(n ? n : 1);
        if (!s) abort();
        for (size_t i = 0; i < n; i++) s[i] = (unsigned char)(hex(argv[a][2 * i]) * 16 + hex(argv[a][2 * i + 1]));
        for (size_t p = 0; p <= n; p++) {
            ptrdiff_t c[RX_NCAPS][2];
            const rx_ctx ctx = { .subject = s, .len = n, .pos = p };
            const int with = rx_search(s, n, p, c), without = rx_search(s, n, p, NULL);
            printf("%zu %d %d %td %td\n", p, with, without, rx_match(&ctx), rx_match_caps(&ctx, c));
        }
        puts("end");
        free(s);
    }
    return 0;
}
