/* Usage: x FILE. Searches once from 0; prints rc, a hash of the groups, and by how many KB the stack grew. */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
int rx_search(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static long stk(void) { char l[200]; long k = 0; FILE *f = fopen("/proc/self/status", "r"); while (fgets(l, 200, f)) sscanf(l, "VmStk: %ld", &k); fclose(f); return k; }
int main(int c, char **v)
{
    (void)c;
    FILE *f = fopen(v[1], "rb"); fseek(f, 0, SEEK_END); size_t n = (size_t)ftell(f); rewind(f);
    unsigned char *b = malloc(n + 1); if (fread(b, 1, n, f) != n) return 9;
    ptrdiff_t o[64][2] = {{0}}; unsigned long h = 1; long a = stk();
    int rc = rx_search(b, n, 0, o);
    for (int g = 0; g < 64; g++) h = (h * 1000003 + (unsigned long)o[g][0]) * 1000003 + (unsigned long)o[g][1];
    printf("%d %lx %ld %ld\n", rc, h, (long)(o[0][1] - o[0][0]), stk() - a); free(b); return 0;
}
