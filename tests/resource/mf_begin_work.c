/* mf_begin_work.c — how many strcmp calls one mf_art_begin makes (K223, R-61).
 *
 * usage: mf_begin_work N [dup] | mf_begin_work small
 *
 * Hands the kit N measured rows with N distinct `kit.` keys (in a shuffled
 * order, so no ordering lets a scan end early) and prints
 * `MFBEGIN rows=N strcmp=C err=E`: C the strcmp calls the library's objects
 * made during the call, E the art's error text ("-" for none). With `dup` the
 * last row repeats the first row's key, which the kit must refuse as "a key
 * twice" (the control: the check is still there, and still finds a twin at
 * the far end). `small` hands it three sets of two and three rows and prints
 * `MFSMALL <set> err=E` for each: a key twice in a set of two, a key twice
 * before a bad value, and a bad value between two equal keys, whose first
 * refusal in row order is the value's.
 *
 * It defines its own strcmp, which the library's objects bind to (the same
 * way strstr_work.c binds strstr). A row read against every earlier row is
 * N(N-1)/2 calls; a sort or a hash is about N log N. */
#include <memfn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned long long calls;

#undef strcmp
int strcmp(const char *a, const char *b)
{
    calls++;
    for (; *a && *a == *b; a++, b++) { }
    return (unsigned char)*a - (unsigned char)*b;
}

/* The arena keeps every block so the driver can free them at the end. */
static void **blocks;
static size_t nblocks, capblocks;

static void *a_alloc(void *u, size_t n)
{
    (void)u;
    void *p = malloc(n ? n : 1);
    if (!p) return NULL;
    if (nblocks == capblocks) {
        capblocks = capblocks ? capblocks * 2 : 64;
        blocks = realloc(blocks, capblocks * sizeof *blocks);
        if (!blocks) abort();
    }
    blocks[nblocks++] = p;
    return p;
}

/* One mf_art_begin over rows whose keys are `keys`' letters; a capital's row
 * carries a value over MF_MEASURE_MAX. */
static void small_set(const char *keys)
{
    static char key[3][8];
    mf_measure rows[3];
    uint32_t n = 0;
    for (; keys[n]; n++) {
        const int bad = keys[n] >= 'A' && keys[n] <= 'Z';
        snprintf(key[n], sizeof key[n], "kit.%c", keys[n]);
        rows[n] = (mf_measure){ .key = key[n], .value_e6 = bad ? MF_MEASURE_MAX + 1 : 1000000,
                                .unit = "ns", .source = "", .noise_state = MF_NOISE_UNMEASURED };
    }
    mf_measures ms = { .id = "small", .rev = 1, .values_digest = "0000000000000000",
                       .cls = "c", .tier = "synthetic", .nrows = n, .rows = rows };
    mf_arena ar = { NULL, a_alloc };
    mf_art *art = mf_art_begin(&ar, "mf", 0, &ms, NULL);
    const char *err = art ? mf_art_error(art) : "no art";
    printf("MFSMALL %s err=%s\n", keys, err ? err : "-");
}

int main(int argc, char **argv)
{
    if (argc == 2 && !strcmp(argv[1], "small")) {
        small_set("aa");
        small_set("aaB");
        small_set("aBa");
        for (size_t i = 0; i < nblocks; i++) free(blocks[i]);
        free(blocks);
        return 0;
    }
    if (argc < 2 || argc > 3) return 2;
    const size_t n = (size_t)strtoul(argv[1], NULL, 10);
    const int dup = argc == 3 && !strcmp(argv[2], "dup");
    if (n < 2) return 2;
    char (*keys)[24] = malloc(n * sizeof *keys);
    mf_measure *rows = calloc(n, sizeof *rows);
    if (!keys || !rows) return 2;
    for (size_t i = 0; i < n; i++) {
        /* 617 is prime to every n used here, so this is a permutation */
        snprintf(keys[i], sizeof keys[i], "kit.k%07u", (unsigned)((i * 617 + 1) % n));
        rows[i] = (mf_measure){ .key = keys[i], .value_e6 = 1000000, .unit = "ns",
                                .source = "", .noise_state = MF_NOISE_UNMEASURED };
    }
    if (dup) rows[n - 1].key = rows[0].key;
    mf_measures ms = { .id = "work", .rev = 1, .values_digest = "0000000000000000",
                       .cls = "c", .tier = "synthetic", .nrows = (uint32_t)n, .rows = rows };
    mf_arena ar = { NULL, a_alloc };
    const unsigned long long before = calls;
    mf_art *art = mf_art_begin(&ar, "mf", 0, &ms, NULL);
    const unsigned long long used = calls - before;
    const char *err = art ? mf_art_error(art) : "no art";
    printf("MFBEGIN rows=%zu strcmp=%llu err=%s\n", n, used, err ? err : "-");
    for (size_t i = 0; i < nblocks; i++) free(blocks[i]);
    free(blocks);
    free(keys);
    free(rows);
    return 0;
}
