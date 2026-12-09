/* tailcomp counter driver (NOT a timing instrument): compiled as
 *   gcc -O2 -DART='"artifact.c"' drv.c
 * Reads a subject file and runs the bench's throughput protocol ITER times:
 * FIND-ALL with match_api.md §3.1's advance (pos = end, or start+1 after an
 * empty match), exactly testees/pcrec/timed.c's loop. Prints the match
 * count, the first span, and the mean ns/call (wall, informational only). */
#include ART
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: drv SUBJECT ITER\n"); return 2; }
    FILE *f = fopen(argv[1], "rb"); if (!f) return 2;
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char *s = malloc(n ? n : 1); if (fread(s, 1, n, f) != (size_t)n) return 2; fclose(f);
    long it = atol(argv[2]);
    ptrdiff_t caps[RX_NCAPS][2];
    long count = 0; long fs = -1, fe = -1; int give = 0;
    struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
    for (long i = 0; i < it; i++) {
        size_t pos = 0; count = 0; fs = fe = -1;
        for (;;) {
            int r = rx_search(s, (size_t)n, pos, caps);
            if (r == 0) break;
            if (r < 0) { give = r; break; }
            if (fs < 0) { fs = caps[0][0]; fe = caps[0][1]; }
            count++;
            size_t st = (size_t)caps[0][0], en = (size_t)caps[0][1];
            pos = en > st ? en : st + 1;
            if (pos > (size_t)n) break;
        }
    }
    clock_gettime(CLOCK_MONOTONIC, &b);
    double ns = ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / (double)it;
    printf("nmatch=%ld first=[%ld,%ld) giveup=%d n=%ld ns/call=%.1f ns/B=%.4f\n", count, fs, fe, give, n, ns, ns / (n ? n : 1));
    return 0;
}
