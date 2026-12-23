/* tests/core/cli_alloc_shim.c -- the allocation injector for the COMMAND LINE
 * (cli_alloc_check.py): cli/main.c is compiled with alloc_inject.h, as the
 * library is, and linked with these. The allocation numbered by
 * PCREC_FAIL_AT returns NULL, and its site is written to fd 3, so the runner
 * knows when N has passed the run's last allocation. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static int fails(const char *file, int line)
{
    static long n, at = -1;
    if (at < 0) at = getenv("PCREC_FAIL_AT") ? atol(getenv("PCREC_FAIL_AT")) : 0;
    if (++n != at) return 0;
    dprintf(3, "%s:%d\n", file, line);
    return 1;
}
void *pcrec_inject_malloc_at(size_t n, const char *f, int l) { return fails(f, l) ? NULL : malloc(n); }
void *pcrec_inject_calloc_at(size_t a, size_t b, const char *f, int l) { return fails(f, l) ? NULL : calloc(a, b); }
void *pcrec_inject_realloc_at(void *p, size_t n, const char *f, int l) { return fails(f, l) ? NULL : realloc(p, n); }
char *pcrec_inject_strdup_at(const char *s, const char *f, int l) { return fails(f, l) ? NULL : strdup(s); }
void pcrec_inject_free_at(void *p, const char *f, int l) { (void)f; (void)l; free(p); }
