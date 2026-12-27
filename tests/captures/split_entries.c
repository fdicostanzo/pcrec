/* tests/captures/split_entries.c -- [ENG-TDFA] U4d: writes the artifact of one pattern that exports the search entry and
 * nothing else (no iterator, so no `<p>__find`: the search's own prologue is then the only check of the caller's start).
 * No option asks for that; it is `PcrecEmitIn.req`, as tests/compound/compound_drive.c drives it.
 *   split_entries byte|utf8 split|default PATTERN > ARTIFACT.c
 * Built by run_split.sh with -DPROBE='"ARTIFACT.c"' it is instead the program that asks such an artifact: on each text,
 * the search from every start up to two past the end, those inside a character too, one line of answers. */
#ifdef PROBE
#include PROBE
#include <stdio.h>
int main(void)
{
    static const char *const text[] = { "", "x", "xb", "\xc3\xa9" "b", "x\xc3\xa9" "b\xc3\xa9" "b", "ab ab", "zzfoobar", "xaby\nab\n" };
    for (size_t t = 0; t < sizeof text / sizeof *text; t++) {
        const size_t n = strlen(text[t]);
        for (size_t p = 0; p <= n + 2; p++) {
            ptrdiff_t c[RX_NCAPS][2];
            memset(c, 0x55, sizeof c);
            const int rc = rx_search((const unsigned char *)text[t], n, p, c);
            printf("%d", rc);
            for (int g = 0; rc == 1 && g < RX_NCAPS; g++) printf(",%td-%td", c[g][0], c[g][1]);
            putchar(' ');
        }
        putchar('\n');
    }
    return 0;
}
#else
#include "core/internal.h"
#include <stdio.h>
#include <string.h>
int main(int argc, char **argv)
{
    if (argc != 4) return 2;
    pcrec_options o;
    pcrec_default_options(&o);
    o.prefix = "rx";
    o.features = "all";
    if (!strcmp(argv[1], "utf8")) o.encoding = PCREC_ENC_UTF8;
    const PcrecHarnessOptions h = { .vm_free_search = !strcmp(argv[2], "split") };
    const PcrecEntryReq req = { PCREC_ENTRY_BIT(PCREC_ENTRY_SEARCH), 0 };
    const PcrecEmitIn in = { .req = &req, .bound = PCREC_PB_UNSTATED, .harness = &h };
    pcrec_output out;
    pcrec_error err;
    if (pcrec_compile_driver(argv[3], &o, &out, &err, NULL, NULL, NULL, NULL, NULL, &in) != 0) {
        fprintf(stderr, "split_entries: %s\n", err.msg);
        return 1;
    }
    fputs(out.c_src, stdout);
    pcrec_output_free(&out);
    return 0;
}
#endif
