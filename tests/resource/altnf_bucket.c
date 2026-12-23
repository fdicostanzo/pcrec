/* altnf_bucket.c -- prints the `bucket` witness of run_resource_tests.sh section 1g (review r297 F1): `N` one-interval
 * classes built to share ONE bucket of a hash table of 8,192 with the class `a`, one a branch, `a` after half of them,
 * then `|a` `M` times. In such a table every lookup of `a` walks about half of the classes; charged,
 * those walks spend the merge's whole limit. In C because it is a search: about 67 million hashes, half a second.
 * The hash is src/opt/altnf.c's (`anf_cls_hash`, `anf_slot`); the script's altnf_hash_copy holds the copy to it.
 * Usage: altnf_bucket N M */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static unsigned bucket(uint32_t lo, uint32_t hi)
{
    uint64_t h = 0xcbf29ce484222325u;
    h = (h ^ lo) * 0x100000001b3u;
    h = (h ^ hi) * 0x100000001b3u;
    h ^= 1;
    return (unsigned)((h ^ (h >> 32)) * 0x9e3779b97f4a7c15u >> 32) & 8191;
}

static void put(uint32_t c)   /* U+0800 to U+D7FF */
{
    putchar(0xe0 | (int)(c >> 12));
    putchar(0x80 | (int)(c >> 6 & 63));
    putchar(0x80 | (int)(c & 63));
}

int main(int argc, char **argv)
{
    int n = argc > 2 ? atoi(argv[1]) : 0, m = argc > 2 ? atoi(argv[2]) : 0, k = 0;
    unsigned want = bucket('a', 'a');
    for (uint32_t lo = 0x800; lo < 0xd7f0 && k < n; lo++)
        for (uint32_t hi = lo + 2; hi < 0xd7f0 && k < n; hi++) {
            if (bucket(lo, hi) != want) continue;
            if (k) putchar('|');
            if (k == n / 2) fputs("a|", stdout);
            putchar('[');
            put(lo);
            putchar('-');
            put(hi);
            putchar(']');
            k++;
        }
    for (int i = 0; i < m; i++) fputs("|a", stdout);
    return k == n && n > 0 ? 0 : 1;
}
