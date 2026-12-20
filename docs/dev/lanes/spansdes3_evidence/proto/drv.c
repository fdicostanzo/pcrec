/* spansdes3 answer driver: every subject over ALPHA up to MAXLEN, every start;
   prints an FNV hash of (rc, span) per call and the call count. */
#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include TFILE
static const unsigned char ALPHA[] = { 'a', 'x', '\n', 'y', 0x80 };
#define NA (sizeof ALPHA)
int main(void)
{
    unsigned long long h = 1469598103934665603ULL, calls = 0, matches = 0;
    unsigned char s[16];
    for (int len = 0; len <= MAXLEN; len++) {
        unsigned long long tot = 1;
        for (int i = 0; i < len; i++) tot *= NA;
        for (unsigned long long k = 0; k < tot; k++) {
            unsigned long long v = k;
            for (int i = 0; i < len; i++) { s[i] = ALPHA[v % NA]; v /= NA; }
            for (int st = 0; st <= len; st++) {
                ptrdiff_t cs[RX_NCAPS][2] = {{0}};
                int rc = rx_search(s, (size_t)len, (size_t)st, cs);
                long long a = rc == 1 ? cs[0][0] : -1, b = rc == 1 ? cs[0][1] : -1;
                matches += rc == 1;
                unsigned long long x[3] = { (unsigned long long)rc, (unsigned long long)a, (unsigned long long)b };
                for (int j = 0; j < 3; j++) { h ^= x[j]; h *= 1099511628211ULL; }
                calls++;
            }
        }
    }
    printf("calls=%llu matches=%llu hash=%016llx\n", calls, matches, h);
    return 0;
}
