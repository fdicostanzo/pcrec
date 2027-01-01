/* r69build vecans driver (R-8 (b)), remade by lane r448fix (review r448 EMIT-1): RUNS one built artifact (rx.c,
 * prefix rx, included) over a fixed, seeded set of subjects and prints one line per (subject, start): the rc and the
 * match's span; two builds of one pattern (a vector level, and the scalar builds at -fno-memfn-simd) must print the
 * same bytes. EACH SUBJECT IS AN EXACT-SIZE HEAP COPY (malloc(m), no slack): under -fsanitize=address a read at
 * S[m] or past it is a heap-buffer-overflow, the class the mend is about (walk_bound.md §2.2). EVERY START 0..m is
 * searched, and each answer is compared with libpcre2 (the pattern read from PATFILE, compiled with no options):
 * the last line is `p2: cases C differ D` (exit 1 iff D > 0). Subjects: lengths 0 to 96 over a byte bank holding
 * every witness's bytes, and every prefix of one subject in 25 (the short-subject edges).
 * Build (run.sh does): CC -O1 -g -fsanitize=address -fno-omit-frame-pointer -w -I DIR -DPATFILE='"f"' drv.c -lpcre2-8 */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rx.c"
static unsigned long long st = 0x69b01dull;
static unsigned rnd(void) { st = st * 6364136223846793005ull + 1442695040888963407ull; return (unsigned)(st >> 33); }
int main(void)
{
    static const unsigned char bank[] = "0123456789abcdezQXZAMZ.!? ,\xbe\xc3\xc8\xff\xc7\x80";
    unsigned char s[97], pat[4096];
    ptrdiff_t caps[RX_NCAPS > 0 ? RX_NCAPS : 1][2];
    FILE *pf = fopen(PATFILE, "rb");
    if (!pf) { perror(PATFILE); return 2; }
    size_t pl = fread(pat, 1, sizeof pat, pf);
    fclose(pf);
    while (pl && pat[pl - 1] == '\n') pl--;
    int en; PCRE2_SIZE eo;
    pcre2_code *re = pcre2_compile(pat, pl, 0, &en, &eo, NULL);
    if (!re) { printf("p2: compile error %d\n", en); return 2; }
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);
    long cases = 0, differ = 0;
    for (int k = 0; k < 3000; k++) {
        size_t n = rnd() % 97;
        int dense = rnd() % 4;          /* 0: mostly digits, 1: mostly letters, 2-3: the whole bank */
        for (size_t i = 0; i < n; i++) {
            unsigned r = rnd();
            s[i] = dense == 0 && r % 5 ? (unsigned char)('0' + r % 10)
                 : dense == 1 && r % 5 ? (unsigned char)((r >> 3) % 2 ? 'a' + r % 26 : 'A' + r % 26)
                 : bank[r % (sizeof bank - 1)];
        }
        for (size_t m = (k % 25 == 0 ? 0 : n); m <= n; m++) {
            unsigned char *b = malloc(m ? m : 1);      /* exact size: ASan sees a read past m */
            if (!b) return 2;
            memcpy(b, s, m);
            for (size_t from = 0; from <= m; from++) {
                memset(caps, 0, sizeof caps);
                int rc = rx_search(b, m, from, caps);
                long a0 = rc == 1 ? (long)caps[0][0] : -1, a1 = rc == 1 ? (long)caps[0][1] : -1;
                int prc = pcre2_match(re, b, m, from, 0, md, NULL);
                PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
                long b0 = prc >= 0 ? (long)ov[0] : -1, b1 = prc >= 0 ? (long)ov[1] : -1;
                cases++;
                if ((rc == 1) != (prc >= 0) || a0 != b0 || a1 != b1) {
                    if (differ++ < 10)
                        fprintf(stderr, "p2 DIFF k=%d m=%zu from=%zu pcrec %d [%ld,%ld) pcre2 %d [%ld,%ld)\n",
                                k, m, from, rc, a0, a1, prc, b0, b1);
                }
                printf("%d %zu %zu %d %ld %ld\n", k, m, from, rc, a0, a1);
            }
            free(b);
        }
    }
    printf("p2: cases %ld differ %ld\n", cases, differ);
    return differ ? 1 : 0;
}
