/* tests/captures/fixed_drv.c -- [ENG-TDFA] U4c: prints what ONE artifact answers, for fixed_check.py to compare
 * with an answer from outside pcrec. Built with -DART="\"file.c\"" (prefix rx) and, for the whole-text column,
 * -DWHOLE="\"file.c\"" (prefix wh, the artifact of `(?:P)\z`).
 *
 * argv[1] holds a `u`: a start inside a UTF-8 character is not asked. Each stdin line is one subject in hex. One line per
 * subject, five columns split by `|`, each a list of matches or `-`:
 *   S  <p>_search from every start          M  <p>_match_caps at every start (<p>_match must return its length)
 *   F  find-all by <p>_next                 N  the same by <p>_next_n, 3 at a time into fresh slots
 *   W  <w>_match_caps at 0
 * A match is `start,end` for every pair, group 0 first, `~` for an unset one. EVERY pair of the array is poisoned
 * before each call, so a pair the artifact does not write prints as itself (`-7,-7`), and a call that finds nothing
 * and still writes prints `!`. The arrays are heap blocks of the exact size: a write past them is an ASan error.
 * Every call that may take a NULL array (match_api.md 3.1, 3.8, 3.8.1) is made again with NULL beside it, through
 * the `_in` entry too, and must answer the same: a column gets `N` where one does not. */
#include ART
#ifdef WHOLE
#include WHOLE
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { POISON = -7, BATCH = 3 };
typedef ptrdiff_t Pair[2];

static Pair *slots(size_t n)
{
    Pair *c = malloc(n * sizeof *c);
    if (!c) abort();
    return c;
}
static void poison(Pair *c, size_t n)
{
    for (size_t i = 0; i < n; i++) c[i][0] = c[i][1] = POISON;
}
static void show(const Pair *c, size_t n)
{
    putchar(' ');
    for (size_t i = 0; i < n; i++) {
        if (i) putchar(';');
        if (c[i][0] == PCREC_UNSET && c[i][1] == PCREC_UNSET) putchar('~');
        else printf("%td,%td", c[i][0], c[i][1]);
    }
}
/* A call that answered no: the array must be as it was left. */
static void none(const Pair *c, size_t n, long rc, long no)
{
    fputs(" -", stdout);
    if (rc != no) printf("rc%ld", rc);
    for (size_t i = 0; i < n; i++)
        if (c[i][0] != POISON || c[i][1] != POISON) { putchar('!'); return; }
}
static void same(long with, long without)
{
    if (with != without) printf("N%ld", without);
}
static int hex(int c) { return c <= '9' ? c - '0' : c - 'a' + 10; }

int main(int argc, char **argv)
{
    static char line[1 << 14];
    const int utf = argc > 1 && strchr(argv[1], 'u') != NULL;
    Pair *c = slots(RX_NCAPS), *b = slots(RX_NCAPS * BATCH);
#ifdef WHOLE
    Pair *w = slots(WH_NCAPS);
#endif
    while (fgets(line, sizeof line, stdin)) {
        size_t n = strspn(line, "0123456789abcdef") / 2;
        unsigned char *s = malloc(n ? n : 1);
        if (!s) abort();
        for (size_t i = 0; i < n; i++) s[i] = (unsigned char)(hex(line[2 * i]) * 16 + hex(line[2 * i + 1]));
        for (int here = 0; here < 2; here++) {
            for (size_t p = 0; p <= n; p++) {
                if (utf && p < n && (s[p] & 0xC0) == 0x80) continue;
                poison(c, RX_NCAPS);
                if (!here) {
                    const int rc = rx_search(s, n, p, c);
                    if (rc == 1) show((const Pair *)c, RX_NCAPS);
                    else none((const Pair *)c, RX_NCAPS, rc, 0);
                    same(rc, rx_search(s, n, p, NULL));
                    same(rc, rx_search_in(s, n, p, NULL, NULL));
                    continue;
                }
                const rx_ctx ctx = { .subject = s, .len = n, .pos = p };
                const ptrdiff_t len = rx_match_caps(&ctx, c);
                if (len >= 0) show((const Pair *)c, RX_NCAPS);
                else none((const Pair *)c, RX_NCAPS, (long)len, -1);
                if (rx_match(&ctx) != len || (len >= 0 && c[0][1] - c[0][0] != len)) putchar('?');
                same(len, rx_match_caps(&ctx, NULL));
                same(len, rx_match_caps_in(&ctx, NULL, NULL));
            }
            putchar('|');
        }
        rx_iter it = rx_iter_init(s, n), bare = rx_iter_init(s, n);
        for (;;) {
            poison(c, RX_NCAPS);
            const int rc = rx_next(&it, c);
            same(rc, rx_next(&bare, NULL));
            if (!rc) { none((const Pair *)c, RX_NCAPS, it.rc, 0); break; }
            show((const Pair *)c, RX_NCAPS);
        }
        putchar('|');
        it = rx_iter_init(s, n);
        bare = rx_iter_init(s, n);
        for (size_t got = BATCH; got == BATCH;) {
            poison(b, RX_NCAPS * BATCH);
            got = rx_next_n(&it, b, BATCH);
            same((long)got, (long)rx_next_n(&bare, NULL, BATCH));
            for (size_t i = 0; i < got; i++) show((const Pair *)b + i * RX_NCAPS, RX_NCAPS);
            if (got < BATCH) none((const Pair *)b + got * RX_NCAPS, (BATCH - got) * RX_NCAPS, it.rc, 0);
        }
        putchar('|');
#ifdef WHOLE
        {
            const rx_ctx ctx = { .subject = s, .len = n, .pos = 0 };
            poison(w, WH_NCAPS);
            const ptrdiff_t len = wh_match_caps(&ctx, w);
            if (len >= 0) show((const Pair *)w, WH_NCAPS);
            else none((const Pair *)w, WH_NCAPS, (long)len, -1);
        }
#endif
        putchar('\n');
        free(s);
    }
#ifdef WHOLE
    free(w);
#endif
    free(b);
    free(c);
    return 0;
}
