/* r69build vecans driver (R-8 (b)): RUNS one built artifact (rx.c, prefix rx, included) over a fixed, seeded set
 * of subjects and prints one line per (subject, start): the rc and the match's span. Two builds of one pattern
 * (a vector level, and the scalar oracle at -fno-memfn-simd) must print the same bytes. Subjects: lengths 0 to 96
 * over a byte bank holding every witness's bytes, plus each subject's prefixes (the short-subject edges). */
#include <stdio.h>
#include <string.h>
#include "rx.c"
static unsigned long long st = 0x69b01dull;
static unsigned rnd(void) { st = st * 6364136223846793005ull + 1442695040888963407ull; return (unsigned)(st >> 33); }
int main(void)
{
    static const unsigned char bank[] = "0123456789abcdezQXZAMZ.!? ,\xbe\xc3\xc8\xff\xc7\x80";
    unsigned char s[128];
    ptrdiff_t caps[RX_NCAPS > 0 ? RX_NCAPS : 1][2];
    for (int k = 0; k < 6000; k++) {
        size_t n = rnd() % 97;
        int dense = rnd() % 4;          /* 0: mostly digits, 1: mostly letters, 2-3: the whole bank */
        for (size_t i = 0; i < n; i++) {
            unsigned r = rnd();
            s[i] = dense == 0 && r % 5 ? (unsigned char)('0' + r % 10)
                 : dense == 1 && r % 5 ? (unsigned char)((r >> 3) % 2 ? 'a' + r % 26 : 'A' + r % 26)
                 : bank[r % (sizeof bank - 1)];
        }
        for (size_t m = (k % 50 == 0 ? 0 : n); m <= n; m++) {
            size_t from[3] = { 0, m ? rnd() % (m + 1) : 0, m };
            for (int f = 0; f < 3; f++) {
                memset(caps, 0, sizeof caps);
                int rc = rx_search(s, m, from[f], caps);
                printf("%d %zu %zu %d %td %td\n", k, m, from[f], rc, rc == 1 ? caps[0][0] : -1, rc == 1 ? caps[0][1] : -1);
            }
        }
    }
    return 0;
}
