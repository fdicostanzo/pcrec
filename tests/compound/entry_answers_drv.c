/* tests/compound/entry_answers_drv.c -- [K184] the find-all answers of an
 * artifact emitted under an entry request (check_entry_answers.py).
 *
 * Two builds, by the request's row in compound_drive.c's `reqs[]`:
 *   keep-next      -DARTIFACT="<file>.c" -DNEXT=<rx_next or rx__next>: the
 *                  iterator is static, so the artifact is INCLUDED here
 *   export-next_n  -DHEADER="<file>.h": the artifact is its own object and
 *                  `rx_next_n` must link
 *
 * argv: the pattern's hex, "byte" or "utf8". Each stdin line is one subject
 * in hex. Prints per subject `OK`, `DIFF<TAB>got<TAB>want` or `SKIP`
 * (libpcre2 refused the subject, or `\K` put a start past its end). The
 * expectation is libpcre2's own global loop (pcre2demo.c's). */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef ARTIFACT
#include ARTIFACT
#else
#include HEADER
#endif

#define MAXM 512
#define BATCH 3
typedef struct { ptrdiff_t v[MAXM][2]; int k, code; } Spans;

static size_t unhex(const char *h, unsigned char *out)
{
    size_t n = 0;
    unsigned v;
    while (sscanf(h, "%2x", &v) == 1) { out[n++] = (unsigned char)v; h += 2; }
    return n;
}

static void add(Spans *o, ptrdiff_t a, ptrdiff_t b)
{
    if (o->k < MAXM) { o->v[o->k][0] = a; o->v[o->k][1] = b; o->k++; }
}

static void drain(rx_iter *it, Spans *o)
{
#ifdef ARTIFACT
    ptrdiff_t c[RX_NCAPS][2];
    while (o->k < MAXM && NEXT(it, c)) add(o, c[0][0], c[0][1]);
#else
    ptrdiff_t c[BATCH * RX_NCAPS][2];
    size_t got;
    do {
        got = rx_next_n(it, c, BATCH);
        for (size_t i = 0; i < got; i++) add(o, c[i * RX_NCAPS][0], c[i * RX_NCAPS][1]);
    } while (got == BATCH && o->k < MAXM);
#endif
    o->code = it->rc < 0 ? it->rc : 0;
}

/* 0, or -1 where libpcre2 has no answer to compare. */
static int oracle(pcre2_code *re, pcre2_match_data *md, int utf,
                  const unsigned char *s, size_t n, Spans *o)
{
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md), at = 0;
    uint32_t opt = 0;
    while (o->k < MAXM) {
        int rc = pcre2_match(re, s, n, at, opt, md, NULL);
        if (rc == PCRE2_ERROR_NOMATCH) {
            if (!opt || at >= n) return 0;
            opt = 0;
            at++;
            while (utf && at < n && (s[at] & 0xC0) == 0x80) at++;
            continue;
        }
        if (rc < 0 || ov[0] > ov[1]) return -1;
        add(o, (ptrdiff_t)ov[0], (ptrdiff_t)ov[1]);
        PCRE2_SIZE start = pcre2_get_startchar(md);
        opt = ov[0] == ov[1] ? PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED : 0;
        at = ov[1];
        if (!opt && at <= start) {
            if (start >= n) return 0;
            at = start + 1;
            while (utf && at < n && (s[at] & 0xC0) == 0x80) at++;
        }
    }
    return 0;
}

static void show(const Spans *o)
{
    for (int i = 0; i < o->k; i++) printf("(%td,%td)", o->v[i][0], o->v[i][1]);
    if (o->code) printf("rc=%d", o->code);
}

int main(int argc, char **argv)
{
    static unsigned char pat[1 << 14], s[1 << 14];
    static char line[1 << 15];
    if (argc != 3) return 2;
    const int utf = !strcmp(argv[2], "utf8");
    size_t pn = unhex(argv[1], pat), off;
    int ec;
    pcre2_code *re = pcre2_compile(pat, pn, utf ? PCRE2_UTF : 0, &ec, &off, NULL);
    if (!re) { fprintf(stderr, "libpcre2 refused the pattern (%d)\n", ec); return 3; }
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);
    if (!md) return 2;
    while (fgets(line, sizeof line, stdin)) {
        size_t n = unhex(line, s);
        Spans got = { .k = 0 }, want = { .k = 0 };
        if (oracle(re, md, utf, s, n, &want)) { puts("SKIP"); continue; }
        rx_iter it = RX_ITER_INIT(s, n);
        drain(&it, &got);
        if (got.k == want.k && !got.code &&
            !memcmp(got.v, want.v, (size_t)got.k * sizeof got.v[0])) { puts("OK"); continue; }
        printf("DIFF\t"); show(&got); putchar('\t'); show(&want); putchar('\n');
    }
    pcre2_match_data_free(md);
    pcre2_code_free(re);
    return 0;
}
