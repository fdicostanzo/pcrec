/* tests/memfn/nomem_inject.h -- R-59 (K222): the kit's C-heap calls,
 * counted and failed on demand, for tests/memfn/nomem_check.c.
 *
 * `-include`d into every memfn/src file of the check's OWN build of the kit
 * (tests/memfn/run_link_checks.sh, section R-59), never into the driver and
 * never into a build pcrec ships. Every malloc/calloc/realloc the kit makes
 * becomes a call the driver counts (`nm_calls`) and fails at the N-th
 * (`nm_fail_at`, 0: none); `free` is counted too, so the driver holds the
 * LIVE block count to its value before an entry (a refused path strands
 * nothing). The functions are the driver's.
 */
#ifndef PCREC_NOMEM_INJECT_H
#define PCREC_NOMEM_INJECT_H

#include <stddef.h>
#include <stdlib.h>

void *nm_malloc(size_t n);
void *nm_calloc(size_t n, size_t sz);
void *nm_realloc(void *p, size_t n);
void  nm_free(void *p);

#define malloc(n)      nm_malloc(n)
#define calloc(n, sz)  nm_calloc((n), (sz))
#define realloc(p, n)  nm_realloc((p), (n))
#define free(p)        nm_free(p)

#endif /* PCREC_NOMEM_INJECT_H */
