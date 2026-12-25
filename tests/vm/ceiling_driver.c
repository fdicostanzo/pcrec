/* tests/vm/ceiling_driver.c -- holds each artifact of one batch to its stamped
 * subject ceiling (docs/spec/match_api.md §6, field 11). ceiling_check.py
 * writes `units.h` beside the artifacts: one CEIL_UNIT(prefix, pattern, flags,
 * alphabet, own text or "") line each.
 *
 * For every subject length up to the stamp and every text of the family below,
 * `<p>_search` and `<p>_match_caps` must not give up for want of capacity, nor,
 * on every text without a replaced tail, `<p>_match` and both calls from
 * position 1, nor, on the random texts, `<p>_next` to the end. An answer of
 * `<p>_search` is compared with libpcre2's, span and groups, where it has one
 * (CEIL_PCRE2). Past the stamp the first length that
 * gives up is looked for, to say how loose the stamp is.
 *
 * A stamp of 0 says that NO length gives up: every length up to PAST is run,
 * then every ninth up to FREE_MOST.
 *
 * Usage: driver PAST [WORD] -- PAST lengths past the stamp are tried, on words of
 * up to WORD letters (4).
 * One line a unit: "U <unit> <stamp> <first give-up length or -1> <texts run>
 * <answers compared>"; a broken promise: "BAD <unit> <length> <text>"; an
 * answer that differs: "DIFF <unit> <text>". */
#ifdef CEIL_PCRE2
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#endif
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CEIL_UNIT(p, pat, len, flags, alpha, own)
#include "units.h"
#undef CEIL_UNIT

#define CEIL_CASELESS 1
#define CEIL_UTF 2
#define TWO '\351'     /* the letter that is written as two bytes, C3 A9 */
#define MAXCAPS 64
#define FREE_MOST 200
typedef struct {
    const char *name, *pat;
    size_t plen;
    unsigned flags;                 /* CEIL_CASELESS, CEIL_UTF */
    const char *alpha;
    const char *own;                /* a text of its own, cut to each length */
    const struct rx_info *info;
    int (*search)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
    ptrdiff_t (*match_caps)(const rx_ctx *, ptrdiff_t (*)[2]);
    ptrdiff_t (*match)(const rx_ctx *);
    int (*next)(rx_iter *, ptrdiff_t (*)[2]);
    int ncaps;
} Unit;

static const Unit units[] = {
#define CEIL_UNIT(p, pat, len, flags, alpha, own) \
    { #p, pat, len, flags, alpha, own, &p##_info, p##_search, p##_match_caps, p##_match, p##_next, CEIL_NCAPS_##p },
#include "units.h"
#undef CEIL_UNIT
};

static unsigned char *text;

/* One text from `start`, through `<p>_match` too with `all`: 1 when an entry
 * gave up on capacity. */
static int gives_up(const Unit *u, size_t n, size_t start, int all, int *rc,
                    ptrdiff_t caps[][2])
{
    ptrdiff_t c[MAXCAPS][2];
    rx_ctx x;
    memset(&x, 0, sizeof x);
    x.subject = text;
    x.len = n;
    x.pos = start;
    if (u->match_caps(&x, c) == PCREC_ERR_FRAMES) return 1;
    if (all && u->match(&x) == PCREC_ERR_FRAMES) return 1;
    *rc = u->search(text, n, start, caps);
    return *rc == PCREC_ERR_FRAMES;
}

/* Every match of one text, from its start: 1 when `<p>_next` gave up. */
static int next_gives_up(const Unit *u, size_t n)
{
    ptrdiff_t c[MAXCAPS][2];
    rx_iter it = RX_ITER_INIT(text, n);
    while (u->next(&it, c)) { }
    return it.rc == PCREC_ERR_FRAMES;
}

#ifdef CEIL_PCRE2
/* 1 same, 0 different, -1 libpcre2 has no answer. */
static int same(const pcre2_code *re, pcre2_match_data *md, const Unit *u,
                size_t n, size_t start, int rc, ptrdiff_t caps[][2])
{
    int o = pcre2_match(re, text, n, start, 0, md, NULL);
    if (o < 0 && o != PCRE2_ERROR_NOMATCH) return -1;
    if (rc < 0) return -1;
    if ((o > 0) != (rc > 0)) return 0;
    if (rc <= 0) return 1;
    const PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
    for (int g = 0; g < u->ncaps; g++) {
        ptrdiff_t s = g < o && ov[2 * g] != PCRE2_UNSET ? (ptrdiff_t)ov[2 * g] : -1;
        ptrdiff_t e = g < o && ov[2 * g] != PCRE2_UNSET ? (ptrdiff_t)ov[2 * g + 1] : -1;
        if (caps[g][0] != s || caps[g][1] != e) return 0;
    }
    return 1;
}
#endif

int main(int argc, char **argv)
{
    const long past = argc > 1 ? atol(argv[1]) : 0;
    const int longest = argc > 2 ? atoi(argv[2]) : 4;
    for (size_t i = 0; i < sizeof units / sizeof *units; i++) {
        const Unit *u = &units[i];
        const long stamp = (long)u->info->subject_ceiling;
        const size_t na = strlen(u->alpha), nown = strlen(u->own);
        const long most = stamp ? stamp + past : FREE_MOST;
        const long held = stamp ? stamp : most;    /* no give-up up to here */
        long first = -1, ran = 0, compared = 0, bad = 0, diff = 0;
        unsigned seed = 12345u + (unsigned)i;
#ifdef CEIL_PCRE2
        int en;
        PCRE2_SIZE eo;
        pcre2_code *re = pcre2_compile((PCRE2_SPTR)u->pat, u->plen, (u->flags & CEIL_CASELESS ? PCRE2_CASELESS : 0)
                                       | (u->flags & CEIL_UTF ? PCRE2_UTF : 0), &en, &eo, NULL);
        pcre2_match_data *md = re ? pcre2_match_data_create_from_pattern(re, NULL) : NULL;
#endif
        text = malloc((size_t)most + 1);
        for (long n = 0; n <= most && (n <= held || first < 0); n += stamp || n < past ? 1 : 9) {
            /* every word of up to `longest` letters repeated, then with its last byte
             * replaced by each letter, then a few random texts, then the unit's own */
            for (int w = 1, words = (int)na; w <= longest; w++, words *= (int)na) {
                for (int k = 0; k < words + (w == longest ? 12 + (nown > 0) : 0); k++) {
                    for (int tail = -1; tail < (int)na; tail++) {
                        if (n == 0 && (w > 1 || k || tail >= 0)) continue;
                        for (long j = 0; j < n; j++) {
                            int d = k;
                            if (k == words + 12) {
                                text[j] = (unsigned char)u->own[(size_t)j % nown];
                                continue;
                            }
                            if (k >= words) {
                                seed = seed * 1103515245u + 12345u;
                                d = (int)(seed >> 16);
                            } else
                                for (long q = j % w; q > 0; q--) d /= (int)na;
                            char ch = u->alpha[d % (int)na];
                            if (ch == TWO && j + 1 < n) text[j++] = 0xC3, ch = (char)0xA9;
                            text[j] = (unsigned char)(ch == TWO ? 'a' : ch);
                        }
                        if (tail >= 0 && u->alpha[tail] != TWO && text[n - 1] < 0x80)
                            text[n - 1] = (unsigned char)u->alpha[tail];
                        const int all = tail < 0;
                        for (size_t start = 0; start <= (size_t)(all && n > 0); start++) {
                            ptrdiff_t caps[MAXCAPS][2];
                            int rc = 0;
                            const int up = gives_up(u, (size_t)n, start, all, &rc, caps)
                                || (all && !start && k >= words && next_gives_up(u, (size_t)n));
                            ran++;
                            if (up && first < 0) first = n;
                            if (up && n <= held && stamp != 1 && !bad++)
                                printf("BAD %s %ld from %d: %.*s\n", u->name, n, (int)start, (int)n, (char *)text);
#ifdef CEIL_PCRE2
                            if (!up && re && n <= held) {
                                const int s = same(re, md, u, (size_t)n, start, rc, caps);
                                compared += s >= 0;
                                if (s == 0 && !diff++)
                                    printf("DIFF %s from %d: %.*s\n", u->name, (int)start, (int)n, (char *)text);
                            }
#endif
                        }
                    }
                }
            }
        }
        printf("U %s %ld %ld %ld %ld\n", u->name, stamp, first, ran, compared);
        fflush(stdout);
        free(text);
#ifdef CEIL_PCRE2
        pcre2_match_data_free(md);
        pcre2_code_free(re);
#endif
    }
    return 0;
}
