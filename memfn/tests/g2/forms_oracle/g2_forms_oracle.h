/* g2_forms_oracle.h -- independent reference for the kit's one-set FIND forms
 * (the spans design's "THE BOUND" and "THE FORM question").  Pure C99, no kit
 * dependency.  Written from the contract text only.
 *
 * A FIND form returns the cursor a skip ends at: the first byte in X at or
 * after c (forward) / before c (reverse), or the bound.  On an ADVANCE site X
 * is the EXIT set (complement of STAY); on a FIND site X is the stated set.
 * X is a 256-bit set: bit (b & 7) of X[b >> 3] is byte b. */
#ifndef G2_FORMS_ORACLE_H
#define G2_FORMS_ORACLE_H
#include <stddef.h>
#include <stdint.h>

/* more(c) iff c + end_back < n.  Reads s[c].  Result c.  c may be > n - end_back
 * at entry (c = n, n + 1): then no read, c returned unchanged, no wrap. */
size_t forms_ref_fwd(const uint8_t *s, size_t n, size_t end_back, size_t c, const uint8_t X[32]);

/* more(c) iff c > floor.  Reads s[c - 1].  Result c.  c <= floor at entry:
 * no read, c returned unchanged. */
size_t forms_ref_rev(const uint8_t *s, size_t floor, size_t c, const uint8_t X[32]);

int forms_set_has(const uint8_t X[32], uint8_t b);
#endif
