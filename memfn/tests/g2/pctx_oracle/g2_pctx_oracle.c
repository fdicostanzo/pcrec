/* g2_pctx_oracle.c -- plain scalar byte loop, from THE RULE's text. */
#include "g2_pctx_oracle.h"

static int in_set(const uint8_t *set, uint8_t b) { return (set[b >> 3] >> (b & 7)) & 1; }

/* E's own positions hold at c ("as today"): member -> s[c] == lm_byte;
 * run -> every VERIFIED position j in [ver_lo, ver_lo+ver_len) has
 * s[c+j] in run_set[j] (and lies below n). */
static int own_holds(const uint8_t *s, size_t n, const g2_pctx_in *in, size_t c)
{
    if (!in->run) return s[c] == in->lm_byte;
    for (unsigned j = in->ver_lo; j < in->ver_lo + in->ver_len; j++) {
        if (c + j >= n) return 0;
        if (!in_set(in->run_set[j], s[c + j])) return 0;
    }
    return 1;
}

/* The context at c: c >= w FIRST, then s[c-d] in S_-d for d in 1..w. */
static int ctx_holds(const uint8_t *s, const g2_pctx_in *in, size_t c)
{
    if (c < in->w) return 0;
    for (unsigned d = 1; d <= in->w; d++)
        if (!in_set(in->ctx[in->w - d], s[c - d])) return 0;
    return 1;
}

/* every verified member other than the landmark occurs in [lo, n) */
static int rest_present(const uint8_t *s, size_t n, const g2_pctx_in *in)
{
    for (unsigned k = 0; k < in->nrest; k++) {
        int found = 0;
        for (size_t p = in->lo; p < n; p++)
            if (s[p] == in->rest[k]) { found = 1; break; }
        if (!found) return 0;
    }
    return 1;
}

size_t g2_pctx_oracle(const uint8_t *s, size_t n, const g2_pctx_in *in)
{
    if (!rest_present(s, n, in)) return n;
    for (size_t c = in->cfloor; c < n; c++)
        if (own_holds(s, n, in, c) && ctx_holds(s, in, c)) return c;
    return n;
}

size_t g2_pctx_oracle_count(const uint8_t *s, size_t n, const g2_pctx_in *in)
{
    size_t k = 0;
    for (size_t c = in->cfloor; c < n; c++)
        if (own_holds(s, n, in, c) && !ctx_holds(s, in, c)) k++;
    return k;
}
