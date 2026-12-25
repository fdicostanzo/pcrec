/* tests/codegen/tune_return_nomem.c: an allocation that fails in a LATER
 * run of a compile (docs/spec/tuning.md §5.5¶2) is reported as out of memory,
 * never as the size refusal of the first run (docs/spec/match_api.md §8.1¶1).
 *
 * Linked with -Wl,--wrap=malloc,--wrap=calloc: every malloc of libpcrec passes
 * here and the Nth fails. The trial points are placed back from the LAST malloc
 * of the whole compile, over less than half of what a compile at min-size alone
 * makes, so all of them lie in the second run.
 *
 * An attempt's own Job is one calloc, made before there is anything to report a
 * failure through, so it has its own path in the driver. It is told apart by its
 * size, the size of the FIRST calloc of a compile; the last one of that size is
 * the second run's.
 */
#include <stdio.h>
#include <string.h>

#include "pcrec.h"

void *__real_malloc(size_t n);
void *__wrap_malloc(size_t n);

void *__real_calloc(size_t n, size_t size);
void *__wrap_calloc(size_t n, size_t size);

static long calls, fail_at;     /* fail_at 0: never */
static long jobs, fail_job;     /* callocs of the first one's size */
static size_t job_size;

void *__wrap_malloc(size_t n)
{
    return ++calls == fail_at ? NULL : __real_malloc(n);
}

void *__wrap_calloc(size_t n, size_t size)
{
    if (!job_size) job_size = n * size;
    return n * size == job_size && ++jobs == fail_job ? NULL : __real_calloc(n, size);
}

/* One compile of the witness at position `tune`, its `at`th malloc or its
 * `job`th Job failing (0: none). */
static int compile_failing(int tune, long at, long job, pcrec_error *err)
{
    pcrec_options o;
    pcrec_output out;
    pcrec_default_options(&o);
    o.encoding = PCREC_ENC_UTF8;
    o.features = "all";
    o.warn_emit_bytes = 0;
    o.tune = tune;
    calls = jobs = 0;
    fail_at = at;
    fail_job = job;
    memset(err, 0, sizeof *err);
    const int rc = pcrec_compile("(?:\\p{L}{1,50} ){3}", &o, &out, err);
    fail_at = fail_job = 0;
    pcrec_output_free(&out);
    return rc;
}

int main(void)
{
    pcrec_error err;
    if (compile_failing(PCREC_TUNE_MIN_SIZE, 0, 0, &err) != 0) return printf("min-size refuses: %s\n", err.msg), 1;
    const long small = calls, small_jobs = jobs;
    if (compile_failing(PCREC_TUNE_BALANCED, 0, 0, &err) != 0) return printf("balanced refuses: %s\n", err.msg), 1;
    const long both = calls, both_jobs = jobs;
    if (small < 8 || both < small + 8) return printf("no second run: %ld mallocs against %ld\n", both, small), 1;
    if (small_jobs < 1 || both_jobs <= small_jobs) return printf("no second run: %ld Jobs against %ld\n", both_jobs, small_jobs), 1;
    int bad = 0;
    for (int i = 0; i < 8; i++) {
        const long at = both - i * (small / 16);
        const int rc = compile_failing(PCREC_TUNE_BALANCED, at, 0, &err);
        if (rc == 0 || !strstr(err.msg, "out of memory")) {
            printf("malloc %ld of %ld failed: rc %d, \"%s\"\n", at, both, rc, err.msg);
            bad = 1;
        }
    }
    for (long job = both_jobs - small_jobs + 1; job <= both_jobs; job++) {
        const int rc = compile_failing(PCREC_TUNE_BALANCED, 0, job, &err);
        if (rc == 0 || !strstr(err.msg, "out of memory")) {
            printf("Job %ld of %ld failed: rc %d, \"%s\"\n", job, both_jobs, rc, err.msg);
            bad = 1;
        }
    }
    if (!bad) printf("8 failures among mallocs %ld to %ld of %ld, and each of the second run's %ld Jobs\n",
                     both - 7 * (small / 16), both, both, small_jobs);
    return bad;
}
