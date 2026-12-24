/* tests/anchored/match_here_drv.c -- the match-here entries at EVERY position
 * against libpcre2 anchored there (K243; run_match_here.sh is the runner).
 *
 * match_here.py writes one BATCH translation unit: it includes every
 * artifact's .c, then a table `mh_rows[]` of the entries, and includes this
 * file last. stdin: `P<TAB>row` starts a row's subjects, one hex line each.
 *
 * Per position (every character start, and n + 1):
 *   - `_match` == `_match_caps` == `_match_in` (one answer, three spellings);
 *   - against the artifact's own `_search` from there: match-here says yes
 *     exactly when the search's match begins there, with the same end. Not
 *     asked of a pattern holding `\K` (it moves the reported start);
 *   - against `pcre2_match(PCRE2_ANCHORED)` there: the length is the end less
 *     the position (match_api.md 3.1¶19), and every group's span is equal.
 *     (compiled without auto-possessification, an optimization that loses
 *     matches in 10.46: upstream_issues.md U9, U18, U30).
 * One line per row: `R row cells matches elsewhere asked skipped gaveup bad`,
 * where `elsewhere` counts the positions with no match here and one further on
 * (what K243 answered wrong) and `asked` the cells libpcre2 answered; then
 * the row's first bad cell on an `F` line. */
#define PCRE2_CODE_UNIT_WIDTH 8
#ifdef MH_PCRE2
#include <pcre2.h>
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MH_MAXCAPS 256

static int mh_hex(const char *h, unsigned char *out)
{
    int n = 0;
    unsigned v;
    while (sscanf(h, "%2x", &v) == 1) { out[n++] = (unsigned char)v; h += 2; }
    return n;
}

int main(void)
{
    static char line[1 << 14];
    static unsigned char s[1 << 13];
    static ptrdiff_t cc[MH_MAXCAPS][2], sc[MH_MAXCAPS][2];
    int more = fgets(line, sizeof line, stdin) != NULL;
    while (more && line[0] == 'P') {
        const int id = atoi(line + 2);
        const MhRow *r = &mh_rows[id];
        long cells = 0, matches = 0, elsewhere = 0, asked = 0, skipped = 0, gaveup = 0, bad = 0;
        char first[400] = "";
        if (r->ncaps > MH_MAXCAPS) return 3;
#ifdef MH_PCRE2
        static unsigned char pat[1 << 16];
        int ec;
        PCRE2_SIZE eo;
        pcre2_code *re = pcre2_compile(pat, (PCRE2_SIZE)mh_hex(r->pat, pat),
                                       PCRE2_NO_AUTO_POSSESS | (r->utf ? PCRE2_UTF : 0), &ec, &eo, NULL);
        pcre2_match_data *md = re ? pcre2_match_data_create_from_pattern(re, NULL) : NULL;
#endif
        while ((more = fgets(line, sizeof line, stdin) != NULL) && line[0] != 'P') {
            const size_t n = (size_t)mh_hex(line, s);
            line[strcspn(line, "\n")] = 0;
            for (size_t p = 0; p <= n + 1; p++) {
                if (r->utf && p < n && (s[p] & 0xC0) == 0x80) continue;
                const rx_ctx c = { .subject = s, .len = n, .pos = p };
                const ptrdiff_t m = r->match(&c), mc = r->caps(&c, cc), mi = r->in(&c);
                const int f = r->search(s, n, p, sc);
                const char *why = NULL;
                cells++;
                if (m < -1 || f < 0) { gaveup++; continue; }
                matches += m >= 0;
                elsewhere += m == -1 && f == 1;
                if (mc != m || mi != m) why = "the three match-here entries differ";
                else if (!r->kreset && (m >= 0) != (f == 1 && sc[0][0] == (ptrdiff_t)p))
                    why = "match-here against the search's start";
                else if (!r->kreset && m >= 0 && sc[0][1] != (ptrdiff_t)p + m)
                    why = "match-here against the search's end";
                long want = -9;
#ifdef MH_PCRE2
                if (re && p <= n) {
                    const int rc = pcre2_match(re, s, n, p, PCRE2_ANCHORED, md, NULL);
                    if (rc < 0 && rc != PCRE2_ERROR_NOMATCH) skipped++;
                    else {
                        const PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
                        asked++;
                        want = rc < 0 ? -1 : (long)ov[1] - (long)p;
                        if (want != (long)m) why = "against libpcre2";
                        for (int g = 1; !why && m >= 0 && g < r->ncaps; g++) {
                            const int set = g < rc && ov[2 * g] != PCRE2_UNSET;
                            if (cc[g][0] != (set ? (ptrdiff_t)ov[2 * g] : PCREC_UNSET) ||
                                cc[g][1] != (set ? (ptrdiff_t)ov[2 * g + 1] : PCREC_UNSET))
                                why = "a group's span, against libpcre2";
                        }
                    }
                }
#endif
                if (why && !bad++)
                    snprintf(first, sizeof first, "%s: subject %.200s pos %zu: match %td caps %td in %td; "
                             "search %d (%td,%td); libpcre2 %ld",
                             why, line, p, m, mc, mi, f, sc[0][0], sc[0][1], want);
            }
        }
        printf("R %d %ld %ld %ld %ld %ld %ld %ld\n", id, cells, matches, elsewhere, asked, skipped, gaveup, bad);
        if (bad) printf("F %d %s\n", id, first);
#ifdef MH_PCRE2
        pcre2_match_data_free(md);
        pcre2_code_free(re);
#endif
    }
    return 0;
}
