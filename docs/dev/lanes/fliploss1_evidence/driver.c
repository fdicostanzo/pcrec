/* find-all driver: argv[1]=subject file, argv[2]=reps. Prints match count. */
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include "PFX.h"
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); if (!f) return 2;
    static unsigned char buf[1 << 21]; size_t n = fread(buf, 1, sizeof buf, f); fclose(f);
    int reps = argc > 2 ? atoi(argv[2]) : 1; long total = 0;
    size_t chunk = argc > 3 ? (size_t)atol(argv[3]) : 0; /* 0 = one subject; else each chunk a separate subject */
    for (int r = 0; r < reps; r++) {
      long cnt = 0;
      for (size_t base = 0; base < n || base == 0; base += chunk ? chunk : n) {
        const unsigned char *sub = buf + base; size_t m = chunk && base + chunk < n ? chunk : n - base;
        size_t from = 0;
        while (from <= m) {
            ptrdiff_t sp[RX_NCAPS][2];
            int rc = rx_search(sub, m, from, sp);
            if (rc != 1) { if (rc < 0) { printf("giveup %d\n", rc); return 3; } break; }
            cnt++; from = (size_t)sp[0][1] > from ? (size_t)sp[0][1] : from + 1;
            if (sp[0][1] == sp[0][0] && (size_t)sp[0][1] == from) from++;
        }
      }
      total = cnt;
    }
    printf("%ld\n", total); return 0;
}
