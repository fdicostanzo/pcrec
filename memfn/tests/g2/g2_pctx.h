/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (G2's landmark-context
 *   family "pctx", R-55 unit LC-1b, lane lc1b).
 *
 * memfn/tests/g2/g2_pctx.h -- G2'S LANDMARK-CONTEXT FAMILY, the site table
 * the generator (g2_pctx_gen.c) writes and the driver (g2_pctx_run.c) reads
 * (docs/design/memfn/landctx_design.md "G2 tests and sabotage rows"). It does
 * not include memfn.h: every field is a FACT as G2 stated it (the landmark's
 * context sets, its own byte or run sets, omin) or one of the THREE kit
 * replies THE ORACLE reads (the HEAD, the run's verified extent, the verified
 * member set), copied as numbers. The expected choice (PC1/PC2) is NOT here:
 * the join (g2_pctx_join.py) derives it from stated facts and the trace's
 * BODY/RUNG picks and hands it to the driver as a TSV (--expect).
 */
#ifndef G2_PCTX_H
#define G2_PCTX_H

#include <stddef.h>
#include <stdint.h>

#define G2C_MAXBACK 8           /* memfn.h MF_MAX_BACK, restated (no kit header here) */
#define G2C_MAXREST 8

typedef int (*g2c_use_fn)(const unsigned char *s, size_t n, size_t lo, size_t *out);

enum { G2C_MEMBER, G2C_RUN };

typedef struct {
    int         id;
    const char *tag;
    int         kind;                   /* G2C_MEMBER / G2C_RUN: the landmark's kind   */
    int         lm_entry;               /* the landmark's pspans index (as stated)      */
    unsigned    w;                      /* the landmark's STATED context length (0..8)  */
    uint8_t     ctx[G2C_MAXBACK][32];   /* ctx[i] is offset -(w - i) (the oracle's order) */
    uint8_t     lm_byte;                /* member: the HEAD's byte (a reply)            */
    unsigned    run_len;                /* run: L, its own positions                    */
    const uint8_t (*run_set)[32];       /* run: L sets, as stated                       */
    unsigned    ver_lo, ver_len;        /* run: the verified extent (a reply)           */
    int         has_scan, scan;         /* run: the reply's scan (subject shaping only) */
    int32_t     omin;                   /* run: the stated omin                          */
    unsigned    nrest;                  /* verified members other than the landmark     */
    uint8_t     rest[G2C_MAXREST];
    int         rfail[G2C_MAXREST];     /* a byte outside rest k's own -1 context set, -1 none */
    g2c_use_fn  entry, reentry;
} g2c_site;

extern const g2c_site g2c_sites[];
extern const int g2c_nsites;

#endif
