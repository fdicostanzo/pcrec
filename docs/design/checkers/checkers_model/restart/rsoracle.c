/* rsoracle.c -- the libpcre2 side of the restart-theory bounded check (lane rstheory, 2026-12-09).
   Build into your scratch dir, never here:
     gcc -O1 -o $PCREC_TMPDIR/scratch/<lane>/rsoracle rsoracle.c -lpcre2-8
   Usage: rsoracle PATTERN ALPHABET PASTW < subjects   (one subject per line, bytes of ALPHABET)
   Per subject, one line, three TAB-separated fields:
     U: for every search start f = 0..n, the first match from f ("s,e") or "-"      (unanchored, from f)
     A: for every p = 0..n, 1 if a match STARTS at p in the true subject, else 0        (PCRE2_ANCHORED at p)
     C: for every p = 0..n, 1 if the word s[p..n) begins a match in SOME past: a past u over ALPHABET with
        |u| <= PASTW (|u| < PASTW includes the subject start before u), i.e. an anchored match at |u| in
        u.s[p..n) -- the strongest context-free necessary condition a candidate test can be (theory D7). */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static pcre2_code *re; static pcre2_match_data *md;
static int run(const char *s, size_t n, size_t at, uint32_t mo, size_t *st, size_t *en)
{
    int rc = pcre2_match(re, (PCRE2_SPTR)s, n, at, mo, md, NULL);
    if (rc < 0) return 0;
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md); *st = ov[0]; *en = ov[1]; return 1;
}
int main(int argc, char **argv)
{
    int en_; PCRE2_SIZE eo;
    if (argc < 4) { fprintf(stderr, "usage\n"); return 2; }
    const char *alpha = argv[2]; size_t na = strlen(alpha); int pw = atoi(argv[3]);
    re = pcre2_compile((PCRE2_SPTR)argv[1], PCRE2_ZERO_TERMINATED, 0, &en_, &eo, NULL);
    if (!re) { printf("COMPILEERR %d\n", en_); return 1; }
    md = pcre2_match_data_create_from_pattern(re, NULL);
    static char line[4096], buf[8192];
    while (fgets(line, sizeof line, stdin)) {
        size_t n = strlen(line); if (n && line[n - 1] == '\n') line[--n] = 0;
        size_t st, e;
        fputs("U", stdout);
        for (size_t f = 0; f <= n; f++) {
            if (run(line, n, f, 0, &st, &e)) printf(" %zu,%zu", st, e); else fputs(" -", stdout);
        }
        fputs("\tA ", stdout);
        for (size_t p = 0; p <= n; p++) putchar(run(line, n, p, PCRE2_ANCHORED, &st, &e) ? '1' : '0');
        fputs("\tC ", stdout);
        for (size_t p = 0; p <= n; p++) {
            int any = 0;
            /* every past u of length 0..pw over the alphabet */
            for (int L = 0; L <= pw && !any; L++) {
                size_t cnt = 1; for (int k = 0; k < L; k++) cnt *= na;
                for (size_t x = 0; x < cnt && !any; x++) {
                    size_t y = x;
                    for (int k = 0; k < L; k++) { buf[k] = alpha[y % na]; y /= na; }
                    memcpy(buf + L, line + p, n - p);
                    if (run(buf, L + (n - p), L, PCRE2_ANCHORED, &st, &e)) any = 1;
                }
            }
            putchar(any ? '1' : '0');
        }
        putchar('\n');
    }
    return 0;
}
