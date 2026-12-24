/* ks_name.h -- the ONE rule for a knowledge name: an analysis bundle's (and
 * every other `src/core/ksrc.h` kind's) name is a lowercase letter, then
 * lowercase letters, digits, `_` or `-` (docs/spec/rxt_format.md §1.10¶2).
 *
 * Two readers that must not link each other: the compiler, which refuses any
 * other name (`src/core/ksrc.h` includes this header), and
 * `build/pcrec-analyze`, which must not write a bundle under a name the
 * compiler refuses (K230). A header and no .c: `ksrc.c` may call nothing
 * outside libc (tests/core/ksrc_deps_check.sh), so the rule is inlined into
 * each reader. A leaf: libc headers only.
 */
#ifndef PCREC_SHARED_KS_NAME_H
#define PCREC_SHARED_KS_NAME_H

#include <stdbool.h>
#include <stddef.h>

/* Is `s[0..n)` a legal knowledge name? */
static inline bool pcrec_ks_name_ok(const char *s, size_t n)
{
    if (n == 0 || s[0] < 'a' || s[0] > 'z') return false;
    for (size_t i = 1; i < n; i++)
        if (!((s[i] >= 'a' && s[i] <= 'z') || (s[i] >= '0' && s[i] <= '9') ||
              s[i] == '_' || s[i] == '-'))
            return false;
    return true;
}

#endif
