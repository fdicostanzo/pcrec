/* tests/compound/cut_parts.c -- [K263] one emitted artifact (rx.c, prefix
 * `rx`, included) against libpcre2-8: every subject (stdin, one hex line
 * each) from every start that is a character start, the verdict and every
 * group the artifact reports. argv[1] is the pattern in hex. Prints
 * `cells=N matches=N diff=N[ FIRST: ...]`; exit 0, or 2 where libpcre2
 * refuses the pattern. Built with -DUTF=0|1 by check_cut_parts.py. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.c"

static size_t unhex(const char *h, unsigned char *out)
{
    size_t n = strlen(h) / 2;
    for (size_t i = 0; i < n; i++) {
        unsigned v;
        sscanf(h + 2 * i, "%2x", &v);
        out[i] = (unsigned char)v;
    }
    return n;
}

int main(int argc, char **argv)
{
    static unsigned char pat[4096], s[4096];
    static char line[8192];
    if (argc < 2) return 2;
    size_t plen = unhex(argv[1], pat);
    int ec;
    PCRE2_SIZE eo;
    pcre2_code *re = pcre2_compile(pat, plen, UTF ? PCRE2_UTF : 0, &ec, &eo, NULL);
    if (!re) return 2;
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);
    unsigned long cells = 0, matches = 0, diff = 0;
    char first[400] = "";
    while (fgets(line, sizeof line, stdin)) {
        line[strcspn(line, "\r\n")] = 0;
        size_t n = unhex(line, s);
        for (size_t sp = 0; sp <= n; sp++) {
            if (UTF && sp < n && (s[sp] & 0xc0) == 0x80) continue;
            ptrdiff_t c[RX_NCAPS][2];
            memset(c, 0x5a, sizeof c);
            int r = rx_search(s, n, sp, c);
            int rc = pcre2_match(re, s, n, sp, 0, md, NULL);
            PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
            int ok = (r == 1 && rc > 0) || (r == 0 && rc == PCRE2_ERROR_NOMATCH);
            for (int g = 0; ok && r == 1 && g < RX_NCAPS; g++) {
                const int set = g < rc && ov[2 * g] != PCRE2_UNSET;
                ok = c[g][0] == (set ? (ptrdiff_t)ov[2 * g] : -1) &&
                     c[g][1] == (set ? (ptrdiff_t)ov[2 * g + 1] : -1);
            }
            cells++;
            matches += r == 1;
            if (!ok && !diff++)
                snprintf(first, sizeof first, " FIRST: subj=%.200s sp=%zu pcrec=%d(%td,%td) pcre2=%d",
                         line, sp, r, c[0][0], c[0][1], rc);
        }
    }
    printf("cells=%lu matches=%lu diff=%lu%s\n", cells, matches, diff, first);
    return 0;
}
