/* tests/vm/need_driver.c -- the deepest use of each artifact's two stacks, over
 * buffers too large to fill, against the capacity it stamps (need_check.py, which
 * writes `units.h` and patches the counters into the artifacts).
 *
 * Texts: every word over `abcd` up to WORD letters, then the unit's own list.
 * One line a unit: "U <unit> <ceiling> <frames> <trail> <deepest frames> <deepest
 * trail> <texts>"; "SHORT <unit> frames|trail <deepest> <stamped> <text>" where
 * a subject the stamp covers needs more than it; "GAVE <unit> <text>" where only
 * the default entry gives up on capacity. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "units.h"

#define WORD 5
#define CAP (1u << 16)

unsigned long need_trail, need_resume;
static _Alignas(16) unsigned char frames[CAP * 64], trail[CAP * 32];
static ptrdiff_t caps[256][2];

typedef struct {
    const char *name;
    const struct rx_info *info;
    ptrdiff_t (*deep)(const rx_ctx *);
    ptrdiff_t (*plain)(const rx_ctx *);
    const char *const *texts;
    unsigned long nframes, ntrail;
} Unit;

#define NEED_UNIT(p, P) \
static ptrdiff_t deep_##p(const rx_ctx *x) \
{ \
    p##_buffers b = { .frames = frames, .nframes = CAP, .trail = trail, .ntrail = CAP }; \
    return p##_match_caps_in(x, caps, &b); \
} \
static ptrdiff_t plain_##p(const rx_ctx *x) { return p##_match_caps(x, caps); }
NEED_UNITS
#undef NEED_UNIT

static const Unit units[] = {
#define NEED_UNIT(p, P) \
    { #p, &p##_info, deep_##p, plain_##p, texts_##p, P##_RESUME_FRAMES, P##_TRAIL_FRAMES },
NEED_UNITS
#undef NEED_UNIT
};

typedef struct { unsigned long f, t, n; int gave; } Seen;

static void one(const Unit *u, const char *s, size_t n, Seen *m)
{
    const long long ceiling = u->info->subject_ceiling;
    if (ceiling && (ceiling == 1 || (long long)n > ceiling)) return;   /* 1 promises nothing */
    /* without a ceiling the stamp is the priced need and one entry more: the
     * price is what is held, or the spare entry hides a shortfall of one */
    const unsigned long spare = ceiling == 0;
    rx_ctx x;
    memset(&x, 0, sizeof x);
    x.subject = (const unsigned char *)s;
    x.len = n;
    need_trail = need_resume = 0;
    const ptrdiff_t big = u->deep(&x);
    if (need_resume > m->f) {
        if (need_resume + spare > u->nframes && m->f + spare <= u->nframes)
            printf("SHORT %s frames %lu %lu %.*s\n", u->name, need_resume, u->nframes, (int)n, s);
        m->f = need_resume;
    }
    if (need_trail > m->t) {
        if (need_trail + spare > u->ntrail && m->t + spare <= u->ntrail)
            printf("SHORT %s trail %lu %lu %.*s\n", u->name, need_trail, u->ntrail, (int)n, s);
        m->t = need_trail;
    }
    if (!m->gave && big != PCREC_ERR_FRAMES && u->plain(&x) == PCREC_ERR_FRAMES) {
        printf("GAVE %s %.*s\n", u->name, (int)n, s);
        m->gave = 1;
    }
    m->n++;
}

int main(void)
{
    for (size_t i = 0; i < sizeof units / sizeof *units; i++) {
        const Unit *u = &units[i];
        Seen m = { 0 };
        char w[WORD + 1];
        for (int n = 0; n <= WORD; n++)
            for (unsigned k = 0; k < 1u << 2 * n; k++) {
                for (int j = 0; j < n; j++) w[j] = "abcd"[k >> 2 * j & 3];
                one(u, w, (size_t)n, &m);
            }
        for (const char *const *t = u->texts; *t; t++) one(u, *t, strlen(*t), &m);
        printf("U %s %lld %lu %lu %lu %lu %lu\n", u->name, (long long)u->info->subject_ceiling,
               u->nframes, u->ntrail, m.f, m.t, m.n);
    }
    return 0;
}
