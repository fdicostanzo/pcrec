#define PCRE2_CODE_UNIT_WIDTH 8
#include <stdlib.h>
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
/* sweep8 PATTERN ALPHABET MAXLEN: every subject over ALPHABET of length 0..MAXLEN, pcre2_match from 0 (unanchored); prints subjects tried and matches */
int main(int argc, char **argv) {
    int err; PCRE2_SIZE eo;
    pcre2_code *re = pcre2_compile((PCRE2_SPTR)argv[1], PCRE2_ZERO_TERMINATED, 0, &err, &eo, NULL);
    if (!re) { fprintf(stderr, "compile error %d at %zu\n", err, (size_t)eo); return 2; }
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);
    const char *al = argv[2]; int n = strlen(al), max = atoi(argv[3]);
    long tried = 0, hits = 0; char s[64]; int idx[64];
    for (int L = 0; L <= max; L++) {
        memset(idx, 0, sizeof idx);
        for (;;) {
            for (int i = 0; i < L; i++) s[i] = al[idx[i]];
            tried++;
            if (pcre2_match(re, (PCRE2_SPTR)s, L, 0, 0, md, NULL) >= 0) { if (hits < 3) printf("MATCH %.*s\n", L, s); hits++; }
            int i = 0; while (i < L && ++idx[i] == n) idx[i++] = 0;
            if (i == L) break;
        }
    }
    printf("tried=%ld matches=%ld\n", tried, hits);
    return hits != 0;
}
