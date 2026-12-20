/* g2_pctx_oracle.h -- independent oracle of R-55's landmark-context check
 * (docs/design/memfn/landctx_design.md, "The ASSIGN semantics and the read
 * bound" and "G2 tests and sabotage rows", THE ORACLE).  Written from the
 * design's text only; reads no kit code. */
#ifndef G2_PCTX_ORACLE_H
#define G2_PCTX_ORACLE_H
#include <stddef.h>
#include <stdint.h>

typedef struct {
    unsigned w;                        /* context length, 0..MF_MAX_BACK (8) */
    const uint8_t (*ctx)[32];          /* w 256-bit sets; ctx[i] is offset -(w - i), so ctx[w-1] is offset -1 */
    int run;                           /* 0: member landmark, 1: run landmark */
    uint8_t lm_byte;                   /* member landmark: its byte at offset 0 */
    unsigned run_len;                  /* run landmark: L, its own positions */
    const uint8_t (*run_set)[32];      /* run landmark: L sets, own position j at run_set[j] */
    unsigned ver_lo, ver_len;          /* run landmark: the VERIFIED extent [ver_lo, ver_lo+ver_len) (a kit pick, an input) */
    unsigned nrest; const uint8_t *rest; /* verified members OTHER than the landmark (a kit pick, an input) */
    size_t lo;                         /* the search start */
    size_t cfloor;                     /* the candidate floor (lo for a member; max(0, lo+omin) for the run; an input) */
} g2_pctx_in;

/* The ASSIGN answer c, or n for NOMATCH. */
size_t g2_pctx_oracle(const uint8_t *s, size_t n, const g2_pctx_in *in);
/* Count mode: landmark hits in [cfloor, n) rejected ONLY by the context. */
size_t g2_pctx_oracle_count(const uint8_t *s, size_t n, const g2_pctx_in *in);
#endif
