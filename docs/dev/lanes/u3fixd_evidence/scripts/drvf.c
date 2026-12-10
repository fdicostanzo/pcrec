#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include ART
int main(void) {
    char line[4096];
    while (fgets(line, sizeof line, stdin)) {
        size_t n = strlen(line); if (n && line[n-1] == '\n') line[--n] = 0;
        ptrdiff_t caps[RX_NCAPS][2];
        int r = rx_search((const unsigned char *)line, n, 0, caps);
        if (r == 1) printf("%td %td\n", caps[0][0], caps[0][1]); else printf("-\n");
    }
#ifdef U3_MOVES
    printf("moves %lu\n", u3_moves);
#endif
    return 0;
}
