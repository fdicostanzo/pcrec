#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include <stdlib.h>
#include ART
int main(int argc, char **argv) {
    const unsigned char *s = (const unsigned char *)argv[1];
    size_t from = argc > 2 ? strtoul(argv[2], 0, 10) : 0;
    ptrdiff_t caps[RX_NCAPS][2];
    int r = rx_search(s, strlen(argv[1]), from, caps);
    if (r == 1) printf("%td %td\n", caps[0][0], caps[0][1]); else printf("nomatch(%d)\n", r);
    return 0;
}
