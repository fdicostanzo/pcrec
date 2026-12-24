/* K235 evidence: a pcrec whose compound parts log how they ended (PART_LOG=FILE) and can be made to fail
 * (PLANT_ROLE, PLANT_AT = the n-th arena allocation, PLANT_MSG). Built against the base f5fd29092 (its PcrecEmitIn.broke):
 * gcc -O2 -std=gnu11 -Ilib -Isrc -o pcrec-w cli/main.c part_log_wrap.c build/libpcrec.a \
 *     -Wl,--wrap=pcrec_arena_alloc -Wl,--wrap=pcrec_compile_driver */
#include "core/internal.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void *__real_pcrec_arena_alloc(Arena *a, size_t n);
int __real_pcrec_compile_driver(const char*,const pcrec_options*,pcrec_output*,pcrec_error*,char**,const RxtDefs*,PcrecComposeFn,PcrecFactsHook,void*,const PcrecEmitIn*);
static long n;
void *__wrap_pcrec_arena_alloc(Arena *a, size_t sz)
{
    const char *r = getenv("PLANT_ROLE"), *at = getenv("PLANT_AT"), *m = getenv("PLANT_MSG");
    if (r && a->cx && a == &a->cx->arena && a->cx->emit_in && a->cx->emit_in->part_role &&
        !strcmp(r, a->cx->emit_in->part_role) && ++n == atol(at ? at : "1"))
        pcrec_ctx_fail(a->cx, 0, "%s", m ? m : "internal error: planted");
    return __real_pcrec_arena_alloc(a, sz);
}
int __wrap_pcrec_compile_driver(const char*p,const pcrec_options*o,pcrec_output*out,pcrec_error*err,char**ir,const RxtDefs*d,PcrecComposeFn c,PcrecFactsHook h,void*u,const PcrecEmitIn*in)
{
    int rc = __real_pcrec_compile_driver(p,o,out,err,ir,d,c,h,u,in);
    const char *f = getenv("PART_LOG");
    if (f && in && in->part_role) {
        FILE *l = fopen(f, "a");
        if (l) { char b[2048]; int k = snprintf(b, sizeof b, "%s\t%d\t%d\t%s\t%.200s\t%.300s\n", in->part_role, rc, in->broke ? (int)*in->broke : -1,
              in->derive_report && in->derive_report->decline ? in->derive_report->decline : "-", rc ? err->msg : "-", p);
              if (k > (int)sizeof b) k = sizeof b; fwrite(b, 1, (size_t)k, l); fclose(l); }
    }
    return rc;
}
