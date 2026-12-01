#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
int rx_search(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*capture_spans)[2]);
static ptrdiff_t caps[64][2];
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "rb"); if (!f) return 2;
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char *s = malloc(n + 1); if (fread(s, 1, n, f) != (size_t)n) return 2; fclose(f);
    size_t pos = 0, cnt = 0; int rc;
    while (pos <= (size_t)n && (rc = rx_search(s, n, pos, caps)) == 1) {
        cnt++; pos = caps[0][1] > caps[0][0] ? (size_t)caps[0][1] : (size_t)caps[0][1] + 1;
    }
    printf("%zu %d\n", cnt, rc);
    return 0;
}
