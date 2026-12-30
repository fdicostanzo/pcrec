/* tests/memfn/timing/r67_gdriver.c -- R-67's TWO-SIDED GUARD-PAGE find-all driver (walk_loop.md rev 2 §6, r425
   LOOP-1/LOOP-8; written by the r425 critic, shipped by lane r67u1 as the census's answer leg, r67_census.py).
   It includes the artifact's header as "a.h" (the census writes it beside the driver). argv: subj.bin MODE [byte]
   subj.bin: subjects, each a little-endian uint32 length then its bytes. Prints `MATCHES HASH` over every subject's
   find-all (each rx_search result and match span hashed).
   MODE end   : subject's last byte abuts a PROT_NONE page (a read at N faults)
   MODE start : subject's first byte follows a PROT_NONE page (a read below S faults)
   MODE poison: subject followed by bytes all equal to argv[3] (decimal), no guard (an answer that moves
                with the byte past N is a read past N that reached an answer) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include "a.h"
int main(int argc, char **argv)
{
    if (argc < 3) return 2;
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    int mode = !strcmp(argv[2], "end") ? 0 : !strcmp(argv[2], "start") ? 1 : 2;
    int pb = argc > 3 ? atoi(argv[3]) : 0;
    size_t pg = (size_t)getpagesize();
    static ptrdiff_t caps[RX_NCAPS][2];
    uint64_t h = 1469598103934665603ull, nm = 0;
    unsigned char *tmp = malloc(1 << 20);
    uint32_t len;
    while (fread(&len, 4, 1, f) == 1) {
        if (len && fread(tmp, 1, len, f) != len) return 2;
        size_t dp = (len + pg - 1) / pg + 1;
        unsigned char *m = mmap(0, (dp + 2) * pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
        if (m == MAP_FAILED) return 3;
        mprotect(m, pg, PROT_NONE);
        mprotect(m + (dp + 1) * pg, pg, PROT_NONE);
        unsigned char *b;
        if (mode == 0) b = m + (dp + 1) * pg - len;
        else if (mode == 1) b = m + pg;
        else { b = m + pg; memset(b, pb, dp * pg); }
        memcpy(b, tmp, len);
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
        munmap(m, (dp + 2) * pg);
    }
    printf("%llu %016llx\n", (unsigned long long)nm, (unsigned long long)h);
    return 0;
}
