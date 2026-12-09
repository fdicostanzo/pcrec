/* tailcomp counter driver (NOT a timing instrument): compiled as
 *   gcc -O2 -DART='"artifact.c"' drv.c
 * Reads a subject file, calls rx_search(s, n, 0, caps) ITER times, prints the
 * answer once and the mean ns/call (wall, informational only). */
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
    int r = 0; volatile long sink = 0;
    struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
    for (long i = 0; i < it; i++) { r = rx_search(s, (size_t)n, 0, caps); sink += caps[0][0]; }
    clock_gettime(CLOCK_MONOTONIC, &b);
    double ns = ((b.tv_sec - a.tv_sec) * 1e9 + (b.tv_nsec - a.tv_nsec)) / (double)it;
    printf("r=%d span=[%td,%td) n=%ld ns/call=%.1f ns/B=%.4f\n", r, r == 1 ? caps[0][0] : -1, r == 1 ? caps[0][1] : -1, n, ns, ns / (n ? n : 1));
    return 0;
}
