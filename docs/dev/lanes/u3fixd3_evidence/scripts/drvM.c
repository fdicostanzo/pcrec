#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include ART
int main(void) {
    static char line[1 << 16];
    while (fgets(line, sizeof line, stdin)) {
        size_t n = strlen(line); if (n && line[n-1] == '\n') line[--n] = 0;
        ptrdiff_t caps[RX_NCAPS][2];
#ifdef ALL
        int any = 0;
        rx_iter it = rx_iter_init((const unsigned char *)line, n);
        while (rx_next(&it, caps)) { printf("%s%td %td", any ? ";" : "", caps[0][0], caps[0][1]); any = 1; }
        printf(any ? "\n" : "-\n");
#else
        int r = rx_search((const unsigned char *)line, n, 0, caps);
        if (r == 1) printf("%td %td\n", caps[0][0], caps[0][1]); else printf("-\n");
#endif
    }
#ifdef U3_MOVES
    fprintf(stderr, "moves %lu retest %lu fallback %lu\n", u3_moves, u3_rt, u3_fb);
#endif
    return 0;
}
