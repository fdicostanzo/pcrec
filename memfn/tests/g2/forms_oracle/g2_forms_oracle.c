/* g2_forms_oracle.c -- the plain loops, straight from the contract. */
#include "g2_forms_oracle.h"

int forms_set_has(const uint8_t X[32], uint8_t b)
{
    return (X[b >> 3] >> (b & 7)) & 1;
}

size_t forms_ref_fwd(const uint8_t *s, size_t n, size_t end_back, size_t c, const uint8_t X[32])
{
    /* c + end_back < n, spelt overflow- and wrap-free. */
    while (c < n && n - c > end_back && !forms_set_has(X, s[c]))
        c++;
    return c;
}

size_t forms_ref_rev(const uint8_t *s, size_t floor, size_t c, const uint8_t X[32])
{
    while (c > floor && !forms_set_has(X, s[c - 1]))
        c--;
    return c;
}
