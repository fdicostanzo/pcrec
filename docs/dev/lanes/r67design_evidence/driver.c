/* r67 prototype (THROWAWAY): find-all over a subjects file (u32 length + bytes, repeated); prints matches and an FNV hash. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stddef.h>
#include "a.h"
int main(int argc, char **argv)
{
    if (argc < 2) return 2;
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    static ptrdiff_t caps[RX_NCAPS][2];
    uint64_t h = 1469598103934665603ull, nm = 0;
    unsigned char *b = 0;
    uint32_t len;
    while (fread(&len, 4, 1, f) == 1) {
        b = realloc(b, len ? len : 1);
        if (len && fread(b, 1, len, f) != len) return 2;
        size_t pos = 0;
        for (;;) {
            int rc = rx_search(b, len, pos, caps);
            h = (h ^ (uint64_t)(rc + 7)) * 1099511628211ull;
            if (rc != 1) break;
            nm++;
            h = (h ^ (uint64_t)caps[0][0]) * 1099511628211ull;
            h = (h ^ (uint64_t)caps[0][1]) * 1099511628211ull;
            size_t e = (size_t)caps[0][1];
            pos = e > pos ? e : pos + 1;
            if (pos > len) break;
        }
        h = (h ^ 0xffu) * 1099511628211ull;
    }
    printf("%llu %016llx\n", (unsigned long long)nm, (unsigned long long)h);
    return 0;
}
