/* heap_peak.c — the most heap one compile holds at once, in bytes (K260).
 *
 * usage: heap_peak PATTERN_FILE
 *
 * Counts every block the library takes and gives back, by the allocator's own
 * size for it, so the number is the same on every run and no clock or page
 * size is in it. Link with -Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,
 * --wrap=free. The pattern is compiled under utf8 with every module on; the
 * size limits are raised, so a pattern past the shipped ones is measured to
 * its end. Prints `HEAP rc=R peak=B out=O`, O the bytes of C text. */
#include <pcrec.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef __APPLE__
#include <malloc/malloc.h>
#define block_size malloc_size
#else
#include <malloc.h>
#define block_size malloc_usable_size
#endif

static size_t live, peak;

void *__real_malloc(size_t), *__real_calloc(size_t, size_t), *__real_realloc(void *, size_t);
void  __real_free(void *);
void *__wrap_malloc(size_t), *__wrap_calloc(size_t, size_t), *__wrap_realloc(void *, size_t);
void  __wrap_free(void *);

/* A block of `was` bytes became `p`. */
static void *moved(size_t was, void *p)
{
    live -= was < live ? was : live;   /* a block libc made may be freed here */
    live += p ? block_size(p) : 0;
    if (live > peak) peak = live;
    return p;
}

void *__wrap_malloc(size_t n) { return moved(0, __real_malloc(n)); }
void *__wrap_calloc(size_t n, size_t sz) { return moved(0, __real_calloc(n, sz)); }
void *__wrap_realloc(void *q, size_t n)
{
    const size_t was = q ? block_size(q) : 0;
    void *p = __real_realloc(q, n);
    return p ? moved(was, p) : NULL;
}
void __wrap_free(void *q)
{
    if (q) moved(block_size(q), NULL);
    __real_free(q);
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    static char pat[1 << 20];
    FILE *f = fopen(argv[1], "rb");
    if (!f) return 2;
    pat[fread(pat, 1, sizeof pat - 1, f)] = '\0';
    fclose(f);
    pcrec_options o;
    pcrec_output out;
    pcrec_error err;
    pcrec_default_options(&o);
    o.features = "all";
    o.encoding = PCREC_ENC_UTF8;
    o.max_emit_code_bytes = o.max_emit_bytes = UINT64_MAX / 2;
    memset(&out, 0, sizeof out);
    live = peak = 0;
    const int rc = pcrec_compile(pat, &o, &out, &err);
    printf("HEAP rc=%d peak=%zu out=%zu\n", rc, peak,
           rc == 0 && out.c_src ? strlen(out.c_src) : (size_t)0);
    if (rc == 0) pcrec_output_free(&out);
    return 0;
}
