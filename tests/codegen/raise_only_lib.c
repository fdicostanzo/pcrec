/* tests/codegen/raise_only_lib.c -- the LIBRARY side of the raise-only rule
 * (RAISE-ONLY-FAMILY, r197 F1b; limits.md §3.3.2¶1, match_api.md §8.2¶2),
 * run by run_codegen's run_n1_budget.sh §9 against libpcrec.a.
 *
 * Usage: raise_only_lib FIELD VALUE [FIELD VALUE ...]
 * For each pair, compiles `a(?:b|c)+d` with that one `pcrec_options` member
 * set to VALUE (decimal, uint64) and prints one line:
 *   FIELD VALUE rc=RC msg=MSG
 * The caller judges the lines against the built-ins it read from
 * `pcrec --list-limits`. The member map below is this test's OWN hand table,
 * never src/core/raise_only.def (a control must not share a source with what
 * it controls): a member the library stops enforcing reds here even if the
 * .def lost its row. */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pcrec.h"

static const struct { const char *name; size_t off; } members[] = {
    { "max_emit_code_bytes",      offsetof(pcrec_options, max_emit_code_bytes) },
    { "max_emit_bytes",           offsetof(pcrec_options, max_emit_bytes) },
    { "max_nfa_states",           offsetof(pcrec_options, max_nfa_states) },
    { "max_dfa_states_goto",      offsetof(pcrec_options, max_dfa_states_goto) },
    { "max_subset_elems",         offsetof(pcrec_options, max_subset_elems) },
    { "max_auto_dfa_elems",       offsetof(pcrec_options, max_auto_dfa_elems) },
    { "max_lookaround_dfa_cells", offsetof(pcrec_options, max_lookaround_dfa_cells) },
    { "max_attempt_dfa_cells",    offsetof(pcrec_options, max_attempt_dfa_cells) },
};

int main(int argc, char **argv)
{
    for (int i = 1; i + 1 < argc; i += 2) {
        size_t m = 0, n = sizeof members / sizeof members[0];
        while (m < n && strcmp(members[m].name, argv[i])) m++;
        if (m == n) { printf("%s ? unknown member\n", argv[i]); continue; }
        pcrec_options o;
        pcrec_output out = { 0 };
        pcrec_error err;
        pcrec_default_options(&o);
        *(uint64_t *)(void *)((char *)&o + members[m].off) =
            (uint64_t)strtoull(argv[i + 1], NULL, 10);
        memset(&err, 0, sizeof err);
        int rc = pcrec_compile("a(?:b|c)+d", &o, &out, &err);
        if (rc == 0) pcrec_output_free(&out);
        printf("%s %s rc=%d msg=%s\n", argv[i], argv[i + 1], rc, rc ? err.msg : "");
    }
    return 0;
}
