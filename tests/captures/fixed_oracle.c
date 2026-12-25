/* tests/captures/fixed_oracle.c -- [ENG-TDFA] U4c: libpcre2's answers in fixed_drv.c's five columns.
 *
 * argv[1] the options (`u` UTF, `i` caseless, `p` UCP, in any order, or `-`), argv[2] the pattern in hex. Each stdin
 * line is one subject in hex. Find-all is pcre2demo.c's loop: after an empty match, a non-empty one at the same
 * place, else one character on. The whole-text column is the pattern itself, anchored at both ends. Exit 3: libpcre2
 * refuses the pattern (its message on stderr); exit 4: a match ended in an error. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static pcre2_code *re;
static pcre2_match_data *md;
static uint32_t ngroups;
static int failed;

static int hex(int c) { return c <= '9' ? c - '0' : c - 'a' + 10; }
static unsigned char *unhex(const char *h, size_t *n)
{
    *n = strspn(h, "0123456789abcdef") / 2;
    unsigned char *s = malloc(*n ? *n : 1);
    if (!s) abort();
    for (size_t i = 0; i < *n; i++) s[i] = (unsigned char)(hex(h[2 * i]) * 16 + hex(h[2 * i + 1]));
    return s;
}
/* One match, printed; 0 for none. */
static int ask(const unsigned char *s, size_t n, size_t at, uint32_t opts)
{
    const int rc = pcre2_match(re, s, n, at, opts, md, NULL);
    if (rc < 0) {
        if (rc != PCRE2_ERROR_NOMATCH) failed = rc;
        return 0;
    }
    const PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
    putchar(' ');
    for (uint32_t g = 0; g <= ngroups; g++) {
        if (g) putchar(';');
        if ((int)g >= rc || ov[2 * g] == PCRE2_UNSET) putchar('~');
        else printf("%zu,%zu", ov[2 * g], ov[2 * g + 1]);
    }
    return 1;
}

int main(int argc, char **argv)
{
    static char line[1 << 14];
    if (argc < 3) return 2;
    const int utf = strchr(argv[1], 'u') != NULL;
    size_t pn, eo;
    int en;
    unsigned char *p = unhex(argv[2], &pn);
    re = pcre2_compile(p, pn, (utf ? PCRE2_UTF : 0) | (strchr(argv[1], 'i') ? PCRE2_CASELESS : 0) |
                       (strchr(argv[1], 'p') ? PCRE2_UCP : 0), &en, &eo, NULL);
    free(p);
    if (!re) {
        PCRE2_UCHAR msg[256];
        pcre2_get_error_message(en, msg, sizeof msg);
        fprintf(stderr, "%s at %zu\n", (const char *)msg, eo);
        return 3;
    }
    pcre2_pattern_info(re, PCRE2_INFO_CAPTURECOUNT, &ngroups);
    md = pcre2_match_data_create_from_pattern(re, NULL);
    if (!md) abort();
    while (fgets(line, sizeof line, stdin)) {
        size_t n;
        unsigned char *s = unhex(line, &n);
        for (int here = 0; here < 2; here++) {
            for (size_t at = 0; at <= n; at++) {
                if (utf && at < n && (s[at] & 0xC0) == 0x80) continue;
                if (!ask(s, n, at, here ? PCRE2_ANCHORED : 0)) fputs(" -", stdout);
            }
            putchar('|');
        }
        for (int col = 0; col < 2; col++) {
            size_t at = 0;
            uint32_t opts = 0;
            for (;;) {
                if (ask(s, n, at, opts)) {
                    const PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
                    at = ov[1];
                    opts = ov[0] == ov[1] ? PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED : 0;
                } else {
                    if (!opts || at >= n) break;
                    opts = 0;
                    at++;
                    while (utf && at < n && (s[at] & 0xC0) == 0x80) at++;
                }
            }
            fputs(" -|", stdout);
        }
        if (!ask(s, n, 0, PCRE2_ANCHORED | PCRE2_ENDANCHORED)) fputs(" -", stdout);
        putchar('\n');
        free(s);
    }
    pcre2_match_data_free(md);
    pcre2_code_free(re);
    if (failed) fprintf(stderr, "pcre2_match: error %d\n", failed);
    return failed ? 4 : 0;
}
