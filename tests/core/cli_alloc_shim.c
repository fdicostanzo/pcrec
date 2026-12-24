/* tests/core/cli_alloc_shim.c -- the allocation injector for the COMMAND LINE
 * (cli_alloc_check.py): cli/main.c is compiled with alloc_inject.h, as the
 * library is, and linked with these. The allocation numbered by
 * PCREC_FAIL_AT returns NULL, and its site is written to fd 3, so the runner
 * knows when N has passed the run's last allocation. With PCREC_FAIL_ERRNO the
 * count is of the file calls alone, and the call fails with that error (K234);
 * its site then names its function too. */
#include <dirent.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

const char *pcrec_inject_func = "";
static int env_int(const char *name) { return getenv(name) ? atoi(getenv(name)) : 0; }
static int count(const char *file, int line, int err)
{
    static long n, at = -1;
    if (at < 0) at = env_int("PCREC_FAIL_AT");
    if (++n != at) return 0;
    dprintf(3, "%s:%d %s\n", file, line, env_int("PCREC_FAIL_ERRNO") ? pcrec_inject_func : "");
    errno = err;
    return 1;
}
static int fails(const char *file, int line)
{
    return env_int("PCREC_FAIL_ERRNO") ? 0 : count(file, line, ENOMEM);
}
static int file_fails(const char *file, int line)
{
    const int err = env_int("PCREC_FAIL_ERRNO");
    return count(file, line, err ? err : ENOMEM);
}
void *pcrec_inject_malloc_at(size_t n, const char *f, int l) { return fails(f, l) ? NULL : malloc(n); }
void *pcrec_inject_calloc_at(size_t a, size_t b, const char *f, int l) { return fails(f, l) ? NULL : calloc(a, b); }
void *pcrec_inject_realloc_at(void *p, size_t n, const char *f, int l) { return fails(f, l) ? NULL : realloc(p, n); }
char *pcrec_inject_strdup_at(const char *s, const char *f, int l) { return fails(f, l) ? NULL : strdup(s); }
void pcrec_inject_free_at(void *p, const char *f, int l) { (void)f; (void)l; free(p); }
char *pcrec_inject_strndup_at(const char *s, size_t n, const char *f, int l) { return fails(f, l) ? NULL : strndup(s, n); }
char *pcrec_inject_realpath_at(const char *p, char *b, const char *f, int l) { return file_fails(f, l) ? NULL : realpath(p, b); }
FILE *pcrec_inject_fopen_at(const char *p, const char *m, const char *f, int l) { return file_fails(f, l) ? NULL : fopen(p, m); }
int pcrec_inject_fclose_at(FILE *s, const char *f, int l) { (void)f; (void)l; return fclose(s); }
DIR *pcrec_inject_opendir_at(const char *p, const char *f, int l) { return file_fails(f, l) ? NULL : opendir(p); }
int pcrec_inject_closedir_at(DIR *d, const char *f, int l) { (void)f; (void)l; return closedir(d); }
struct dirent *pcrec_inject_readdir_at(DIR *d, const char *f, int l) { return file_fails(f, l) ? NULL : readdir(d); }
int pcrec_inject_stat_at(const char *p, struct stat *s, const char *f, int l) { return file_fails(f, l) ? -1 : stat(p, s); }
int pcrec_inject_lstat_at(const char *p, struct stat *s, const char *f, int l) { return file_fails(f, l) ? -1 : lstat(p, s); }
