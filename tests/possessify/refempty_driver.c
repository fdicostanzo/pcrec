/* tests/possessify/refempty_driver.c -- refempty_diff.py's C half (K265).
 *
 * Built once per batch of patterns. `arts.inc` (written by the script) holds
 * the batch's artifacts, each under its own prefix, and the table ROWS. Every
 * text over a row's alphabet up to its length, at every start, is asked of the
 * artifact and of libpcre2 with NO_AUTO_POSSESS and NO_START_OPTIMIZE (each of
 * the two loses matches in this area, docs/dev/upstream_issues.md U18, U30,
 * U31 and U32), and
 * every group's span is compared.
 *
 * Output, one line per row, TAB-separated:
 *     row INDEX cells matched wrong [text start pcrec-spans pcre2-spans]
 * the bracketed part for the row's first wrong cell. libpcre2's answers also go
 * to the file argv[1], for the script to hold against Python's `re`: per cell
 * one byte per span end, 0xff for unset, all 0xff for no match. A pattern
 * libpcre2 refuses, or gives up on, is reported as `bad INDEX why`, never
 * skipped quietly. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef int SearchFn(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
typedef struct {
    int index;
    SearchFn *search;
    int ncaps;
    const char *pat;
    int utf;
    const char *alpha;      /* the alphabet, one character after another */
    int maxlen;             /* in characters */
} Row;

#include "arts.inc"

enum { MAXCAPS = 16, MAXTEXT = 64 };

static void show(const char *what, int found, ptrdiff_t c[][2], int n)
{
    printf("\t%s=", what);
    if (found < 0) { printf("giveup%d", found); return; }
    if (!found) { printf("none"); return; }
    for (int g = 0; g < n; g++)
        printf("%s%td..%td", g ? "," : "", c[g][0], c[g][1]);
}

static int one_row(const Row *r, FILE *out)
{
    int en;
    PCRE2_SIZE eo;
    uint32_t o = PCRE2_NO_AUTO_POSSESS | PCRE2_NO_START_OPTIMIZE |
                 PCRE2_DUPNAMES | (r->utf ? PCRE2_UTF : 0);
    pcre2_code *re = pcre2_compile((PCRE2_SPTR)r->pat, PCRE2_ZERO_TERMINATED, o,
                                   &en, &eo, NULL);
    if (!re) { printf("bad\t%d\tpcre2 refuses it, error %d\n", r->index, en); return 1; }
    uint32_t cc;
    pcre2_pattern_info(re, PCRE2_INFO_CAPTURECOUNT, &cc);
    if ((int)cc + 1 != r->ncaps || r->ncaps > MAXCAPS) {
        printf("bad\t%d\t%u groups, the artifact has %d\n", r->index, cc, r->ncaps - 1);
        return 1;
    }
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);

    const char *chr[8];
    int clen[8], na = 0;
    for (const char *p = r->alpha; *p; na++) {
        chr[na] = p++;
        while (((unsigned char)*p & 0xC0) == 0x80) p++;
        clen[na] = (int)(p - chr[na]);
    }
    long cells = 0, matched = 0, wrong = 0;
    char first[4 * MAXTEXT] = "";
    ptrdiff_t wa[MAXCAPS][2], wb[MAXCAPS][2];
    int wfa = 0, wfb = 0;
    for (int len = 0; len <= r->maxlen; len++) {
        int d[MAXTEXT] = { 0 };
        for (;;) {
            unsigned char s[MAXTEXT];
            size_t at[MAXTEXT], n = 0;
            for (int i = 0; i < len; i++) {
                at[i] = n;
                memcpy(s + n, chr[d[i]], (size_t)clen[d[i]]);
                n += (size_t)clen[d[i]];
            }
            at[len] = n;
            for (int i = 0; i <= len; i++) {
                ptrdiff_t a[MAXCAPS][2], b[MAXCAPS][2];
                memset(a, 0xff, sizeof a);
                memset(b, 0xff, sizeof b);
                int fa = r->search(s, n, at[i], a);
                int rc = pcre2_match(re, s, n, at[i], 0, md, NULL);
                if (rc < 0 && rc != PCRE2_ERROR_NOMATCH) {
                    printf("bad\t%d\tpcre2 gives up, error %d\n", r->index, rc);
                    return 1;
                }
                int fb = rc > 0;
                PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
                for (int g = 0; fb && g < rc; g++) {
                    b[g][0] = ov[2 * g] == PCRE2_UNSET ? -1 : (ptrdiff_t)ov[2 * g];
                    b[g][1] = ov[2 * g] == PCRE2_UNSET ? -1 : (ptrdiff_t)ov[2 * g + 1];
                }
                if (fa <= 0) memset(a, 0xff, sizeof a);
                cells++;
                matched += fb;
                for (int g = 0; g < r->ncaps; g++) {
                    putc((int)(b[g][0] & 0xff), out);
                    putc((int)(b[g][1] & 0xff), out);
                }
                if (fa == fb && memcmp(a, b, sizeof a) == 0) continue;
                if (wrong++) continue;
                snprintf(first, sizeof first, "%.*s\t%zu", (int)n, (const char *)s, at[i]);
                memcpy(wa, a, sizeof a);
                memcpy(wb, b, sizeof b);
                wfa = fa;
                wfb = fb;
            }
            int i = len - 1;
            while (i >= 0 && ++d[i] == na) d[i--] = 0;
            if (i < 0) break;
        }
    }
    printf("row\t%d\t%ld\t%ld\t%ld", r->index, cells, matched, wrong);
    if (wrong) {
        printf("\t%s", first);
        show("pcrec", wfa, wa, r->ncaps);
        show("pcre2", wfb, wb, r->ncaps);
    }
    printf("\n");
    pcre2_match_data_free(md);
    pcre2_code_free(re);
    return 0;
}

int main(int argc, char **argv)
{
    FILE *out = argc == 2 ? fopen(argv[1], "wb") : NULL;
    if (!out) { fprintf(stderr, "refempty_driver: wants one writable file\n"); return 2; }
    for (size_t i = 0; i < sizeof ROWS / sizeof *ROWS; i++) one_row(&ROWS[i], out);
    if (fclose(out)) { fprintf(stderr, "refempty_driver: short write\n"); return 2; }
    return 0;
}
