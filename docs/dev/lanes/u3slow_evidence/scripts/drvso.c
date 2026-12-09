/* u3slow driver over the BENCH's own shim (pcrec-bench testees/pcrec/shim.c, read-only,
 * compiled into a .so in scratch exactly as adapter phase 2 does: -O2 -std=gnu11 -fPIC -shared
 * -DPB_ARTIFACT=...). Calls pb_search / pb_match_caps through dlsym pointers, as timed.c does.
 * usage: drvso LIB.so MODE ITERS [--utf8] FILE...   MODE = search | findall | match */
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
typedef int (*search_fn)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
typedef long long (*match_fn)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
static unsigned char *slurp(const char *p, size_t *n) {
    FILE *f = fopen(p, "rb"); if (!f) { perror(p); exit(2); }
    fseek(f, 0, SEEK_END); long l = ftell(f); fseek(f, 0, SEEK_SET);
    unsigned char *b = malloc(l + 1); if (fread(b, 1, l, f) != (size_t)l) exit(2);
    fclose(f); *n = (size_t)l; return b;
}
static size_t u8next(const unsigned char *b, size_t n, size_t pos) {
    size_t p = pos + 1; while (p < n && (b[p] & 0xC0u) == 0x80u) p++; return p;
}
int main(int argc, char **argv) {
    void *h = dlopen(argv[1], RTLD_NOW | RTLD_LOCAL); if (!h) { fprintf(stderr, "%s\n", dlerror()); return 2; }
    search_fn srch = (search_fn)dlsym(h, "pb_search"); match_fn mc = (match_fn)dlsym(h, "pb_match_caps");
    const char *mode = argv[2]; long iters = atol(argv[3]);
    int a = 4, utf8 = 0;
    if (a < argc && !strcmp(argv[a], "--utf8")) { utf8 = 1; a++; }
    int nf = argc - a;
    unsigned char **buf = malloc(nf * sizeof *buf); size_t *len = malloc(nf * sizeof *len);
    for (int i = 0; i < nf; i++) buf[i] = slurp(argv[a + i], &len[i]);
    ptrdiff_t caps[64][2]; long long sink = 0;
    for (long it = 0; it < iters; it++)
        for (int i = 0; i < nf; i++) {
            if (!strcmp(mode, "match")) {
                long long r = mc(buf[i], len[i], 0, caps); long ok = r >= 0 && (size_t)r == len[i];
                sink += ok; if (!it) printf("%s match=%ld\n", argv[a + i], ok);
            } else if (!strcmp(mode, "findall")) {
                size_t pos = 0; long count = 0;
                for (;;) { int r = srch(buf[i], len[i], pos, caps); if (r <= 0) break; count++;
                    size_t s = caps[0][0], e = caps[0][1];
                    pos = e > s ? e : utf8 ? u8next(buf[i], len[i], s) : s + 1; if (pos > len[i]) break; }
                sink += count; if (!it) printf("%s count=%ld\n", argv[a + i], count);
            } else {
                int r = srch(buf[i], len[i], 0, caps); sink += r == 1 ? caps[0][0] : -1;
                if (!it) printf("%s first=%ld\n", argv[a + i], r == 1 ? (long)caps[0][0] : -1L);
            }
        }
    fprintf(stderr, "sink=%lld\n", sink);
    return 0;
}
