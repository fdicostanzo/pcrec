/* find every match of the file argv[1]; print count and the last rc */
#include <stdio.h>
#include <stdlib.h>
#include "m.h"
int main(int argc, char **argv)
{
    static unsigned char buf[1 << 21];
    FILE *f = fopen(argv[1], "rb");
    if (argc < 2 || !f) return 2;
    size_t n = fread(buf, 1, sizeof buf, f), pos = 0; long count = 0; int rc = 0;
    ptrdiff_t caps[RX_NCAPS][2];
    while (pos <= n) {
        rc = rx_search(buf, n, pos, caps);
        if (rc != 1) break;
        count++;
        pos = (size_t)caps[0][1] > pos ? (size_t)caps[0][1] : pos + 1;
    }
    printf("%ld %d %td\n", count, rc, count ? caps[0][1] : (ptrdiff_t)-1);
    return 0;
}
