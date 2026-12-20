/* g2_forms_gen.h -- the predicate-space generator for the FIND forms.
 * Emits cases through a callback; forms_gen_main.c prints them as the
 * documented line stream (see CLAUDE.md).  Uses only the oracle. */
#ifndef G2_FORMS_GEN_H
#define G2_FORMS_GEN_H
#include <stddef.h>
#include <stdint.h>

typedef struct {
    const char *name;
    int adv;               /* 1: ADVANCE flavour (X is a complement/EXIT set), 0: FIND flavour */
    uint8_t b[32];
} forms_set;

typedef struct {
    int dir;               /* 0 forward, 1 reverse */
    unsigned set;          /* index into forms_gen_set() */
    size_t floor, n, eb, c;/* eb is 0 for reverse */
    size_t ok_lo, ok_hi;   /* the exact readable window [ok_lo, ok_hi), empty (0,0) when entry is past the bound */
    size_t exp;            /* the oracle's answer */
    const char *axis;      /* exh | hit1 | past | none */
    const uint8_t *subj;   /* m bytes; bytes at >= n (fwd) and < floor (rev) may be TRAPS (members of X) */
    size_t m;
    unsigned long serial;  /* changes whenever the subject changes */
} forms_case;

typedef struct { int len_other, len_core, len_deep; } forms_gen_opts;
#define FORMS_OPTS_DEFAULT {2, 3, 4}
#define FORMS_OPTS_QUICK   {1, 2, 3}
#define FORMS_OPTS_DEEP    {3, 4, 5}

unsigned forms_gen_nsets(void);
const forms_set *forms_gen_set(unsigned i);
void forms_gen_run(const forms_gen_opts *o, void (*cb)(const forms_case *, void *), void *ud);
#endif
