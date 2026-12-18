/* flipcen: exhaustive differential driver. argv[1] = file of subjects, one per line (no newline in subjects).
   For every subject and every start offset prints the match span (or -1). Compare A's output to B's with cmp. */
#include <stdio.h>
#include <string.h>
#include <stddef.h>
#include "PFX.h"
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); if (!f) return 2;
    static char line[4096];
    while (fgets(line, sizeof line, f)) {
        size_t n = strlen(line); if (n && line[n - 1] == '\n') line[--n] = 0;
        for (size_t from = 0; from <= n; from++) {
            ptrdiff_t sp[RX_NCAPS][2];
            int rc = rx_search((const unsigned char *)line, n, from, sp);
            if (rc == 1) printf("%zd,%zd ", sp[0][0], sp[0][1]); else printf("%d ", rc);
        }
        printf("\n");
    }
    return 0;
}
