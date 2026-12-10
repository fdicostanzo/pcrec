/* tests/lib/heapcap.h -- the ONE memory-cap mechanism of the test tier
 * (moved out of tests/growth/growth_driver.c, lane gfu2bfix3, r155 FIXES-1,
 * so tests/core/product_check.c's decline row reads the same bound rather
 * than growing a second one).
 *
 * `set_cap(bytes)` bounds what the process may allocate from here on
 * (0 = lift): RLIMIT_DATA by default, a live-heap budget under
 * -DGROWTH_HEAPCAP (the sanitizer build; see below). 0 on success.
 * Include it in EXACTLY ONE translation unit of a binary: the wrapped
 * allocators are definitions. Linux only: macOS does not enforce
 * RLIMIT_DATA (tests/resource/run_resource_tests.sh), so on a Mac a bound
 * set here is not a bound; no row built on it has run there.
 */
#ifndef PCREC_TESTS_HEAPCAP_H
#define PCREC_TESTS_HEAPCAP_H
#include <stddef.h>
#include <sys/resource.h>

#ifdef GROWTH_HEAPCAP
/* The cap as a LIVE-HEAP budget (build with -DGROWTH_HEAPCAP and
 * -Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free): malloc, calloc
 * and realloc in the objects linked here (pcrec's and this driver's) return
 * NULL when the live bytes would pass the cap, which is what an exhausted
 * address space does to them. For the ASan build, whose runtime cannot start
 * its shadow mappings under RLIMIT_DATA (the runner's library-mode ASan stage);
 * the counts are approximate (strdup and friends are libc-internal calls the
 * wrap does not see), so the cap is a ladder rung, not a measurement. */
#include <malloc.h>
static size_t heap_cap;
static long   heap_live;
void *__real_malloc(size_t), *__real_calloc(size_t, size_t), *__real_realloc(void *, size_t);
void  __real_free(void *);
static int over(size_t add)
{
    long live = __atomic_load_n(&heap_live, __ATOMIC_RELAXED);
    if (live < 0) live = 0;     /* an unwrapped alloc (strdup) freed through the wrap can drive it negative */
    return heap_cap && (size_t)live + add > heap_cap;
}
void *__wrap_malloc(size_t n)
{
    if (over(n)) return NULL;
    void *p = __real_malloc(n);
    if (p) __atomic_add_fetch(&heap_live, (long)malloc_usable_size(p), __ATOMIC_RELAXED);
    return p;
}
void *__wrap_calloc(size_t a, size_t b)
{
    if (b && a > (size_t)-1 / b) return NULL;
    if (over(a * b)) return NULL;
    void *p = __real_calloc(a, b);
    if (p) __atomic_add_fetch(&heap_live, (long)malloc_usable_size(p), __ATOMIC_RELAXED);
    return p;
}
void *__wrap_realloc(void *q, size_t n)
{
    long old = q ? (long)malloc_usable_size(q) : 0;
    if (over(n > (size_t)old ? n - (size_t)old : 0)) return NULL;
    void *p = __real_realloc(q, n);
    if (p) __atomic_add_fetch(&heap_live, (long)malloc_usable_size(p) - old, __ATOMIC_RELAXED);
    return p;
}
void __wrap_free(void *q)
{
    if (q) __atomic_sub_fetch(&heap_live, (long)malloc_usable_size(q), __ATOMIC_RELAXED);
    __real_free(q);
}
static int set_cap(size_t bytes) { heap_cap = bytes; return 0; }
#else
/* 0 on success; nonzero when the cap cannot be set (above the hard limit): the
 * run would be UNCAPPED and its cap column would read green. */
static int set_cap(size_t bytes)
{
    struct rlimit r;
    if (getrlimit(RLIMIT_DATA, &r) != 0) return -1;
    r.rlim_cur = bytes ? bytes : r.rlim_max;
    return setrlimit(RLIMIT_DATA, &r);
}
#endif

#endif
