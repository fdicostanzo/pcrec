/* tests/memfn/timing/r68a_gdriver.c -- R-68 unit (a)'s guard-page find-all driver (lane r68b; the answer leg of
   r68a_corpus.py, written for this lane, no other lane's file). It includes the artifact's header as "a.h", which
   the leg copies beside it. argv: SUBJ MODE [BYTE]. SUBJ holds subjects, each a little-endian uint32 length then
   its bytes. For each subject it runs find-all (rx_search from 0, the next search at the match's end, or one byte
   on after an empty match) and folds every return code and match span into one FNV-1a hash. It prints
   `MATCHES HASH`, the total match count and the hash.
   MODE end    : the subject's last byte is the last byte before a PROT_NONE page (a read at N faults)
   MODE start  : the subject's first byte is the first byte after a PROT_NONE page (a read below S faults)
   MODE poison : no guard; the bytes after the subject all equal BYTE (decimal), so an answer that changes with
                 BYTE is a read past N that reached an answer */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include "a.h"

static uint64_t fold(uint64_t h, uint64_t v) { return (h ^ v) * 1099511628211ull; }

int main(int argc, char **argv)
{
    if (argc < 3) return 2;
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    int mode = !strcmp(argv[2], "end") ? 0 : !strcmp(argv[2], "start") ? 1 : !strcmp(argv[2], "poison") ? 2 : -1;
    if (mode < 0) return 2;
    int fill = argc > 3 ? atoi(argv[3]) : 0;
    size_t pg = (size_t)sysconf(_SC_PAGESIZE);
    static ptrdiff_t caps[RX_NCAPS][2];
    uint64_t h = 1469598103934665603ull, nm = 0;
    uint32_t len;
    unsigned char *in = malloc(1u << 20);
    if (!in) return 3;
    while (fread(&len, 4, 1, f) == 1) {
        if (len > (1u << 20) || (len && fread(in, 1, len, f) != len)) return 2;
        size_t data = (len + pg - 1) / pg + 1;                  /* pages between the two guards */
        unsigned char *m = mmap(NULL, (data + 2) * pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
        if (m == MAP_FAILED) return 3;
        if (mprotect(m, pg, PROT_NONE) || mprotect(m + (data + 1) * pg, pg, PROT_NONE)) return 3;
        unsigned char *b = mode == 0 ? m + (data + 1) * pg - len : m + pg;
        if (mode == 2) memset(b, fill, data * pg);
        if (len) memcpy(b, in, len);
        size_t pos = 0;
        for (;;) {
            int rc = rx_search(b, len, pos, caps);
            h = fold(h, (uint64_t)(rc + 7));
            if (rc != 1) break;
            nm++;
            h = fold(fold(h, (uint64_t)caps[0][0]), (uint64_t)caps[0][1]);
            size_t e = (size_t)caps[0][1];
            pos = e > pos ? e : pos + 1;
            if (pos > len) break;
        }
        h = fold(h, 0xffu);
        munmap(m, (data + 2) * pg);
    }
    printf("%llu %016llx\n", (unsigned long long)nm, (unsigned long long)h);
    return 0;
}
