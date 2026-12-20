/* forms_gen_main.c -- print the case stream (format in CLAUDE.md). */
#include "g2_forms_gen.h"
#include <stdio.h>
#include <string.h>

typedef struct { unsigned long serial; int started; unsigned long ncase; } W;

static void cb(const forms_case *k, void *ud)
{
    W *w = ud;
    if (!w->started || k->serial != w->serial) {
        w->serial = k->serial; w->started = 1;
        printf("U %zu ", k->m);
        if (!k->m) putchar('-');
        for (size_t i = 0; i < k->m; i++) printf("%02x", k->subj[i]);
        putchar('\n');
    }
    printf("C %c %u %zu %zu %zu %zu %zu %zu %zu %s\n", k->dir ? 'R' : 'F', k->set, k->floor, k->n, k->eb, k->c,
           k->ok_lo, k->ok_hi, k->exp, k->axis);
    w->ncase++;
}

int main(int argc, char **argv)
{
    forms_gen_opts o = FORMS_OPTS_DEFAULT;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--quick")) { forms_gen_opts q = FORMS_OPTS_QUICK; o = q; }
        else if (!strcmp(argv[i], "--deep")) { forms_gen_opts d = FORMS_OPTS_DEEP; o = d; }
        else { fprintf(stderr, "usage: forms_gen [--quick|--deep]\n"); return 2; }
    }
    printf("# forms_oracle stream v1\n");
    for (unsigned i = 0; i < forms_gen_nsets(); i++) {
        const forms_set *s = forms_gen_set(i);
        printf("S %u %s %c ", i, s->name, s->adv ? 'A' : 'F');
        for (int j = 0; j < 32; j++) printf("%02x", s->b[j]);
        putchar('\n');
    }
    W w = {0, 0, 0};
    forms_gen_run(&o, cb, &w);
    printf("# end cases=%lu\n", w.ncase);
    return 0;
}
