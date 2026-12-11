/* r208 CONTRACT-2's measurement driver: find-all of the compiled pattern
 * (rx_search from each match end, +1 past an empty match) over ONE line,
 * `(ab a{5000} c) x 200`, repeated REPS times. Prints the match count. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
#include "rx.h"
#define REPS 20
int main(void)
{
    const size_t blk = 2 + 5000 + 1, n = blk * 200;
    unsigned char *s = malloc(n);
    for (size_t i = 0; i < 200; i++) {
        unsigned char *p = s + i * blk;
        p[0] = 'a'; p[1] = 'b'; memset(p + 2, 'a', 5000); p[5002] = 'c';
    }
    ptrdiff_t caps[16][2];
    long found = 0;
    for (int r = 0; r < REPS; r++) {
        size_t at = 0;
        while (at <= n && rx_search(s, n, at, caps) > 0) {
            found++;
            size_t e = (size_t)caps[0][1];
            at = e > (size_t)caps[0][0] ? e : e + 1;
        }
    }
    printf("%ld\n", found);
    free(s);
    return 0;
}
