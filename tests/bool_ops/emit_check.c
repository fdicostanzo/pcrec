/* tests/bool_ops/emit_check.c -- [CHECKERS] U7d: the emitted C of `A & B` programs, compiled by gcc and run.
 *
 *   emit_check write ANSWERS OUT.c   compiles every program of a file of span_answers.py twice, P and `(?:P)\z`, writes
 *                                    both artifacts into OUT.c, which then includes emit_drive.h and is the program that
 *                                    asks them (usage there). A program marked R must be refused with row 8's text.
 *
 * One gcc run per file, not per program: every artifact has its own prefix (`pN`, `wN`). A program pcrec refuses gets an
 * empty row, which the driver counts as wrong. What the machines answer before anything is emitted is span_check.c's. */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "pcrec.h"

#define ROW8 "this anchor is at the edge of the matched text on only some paths, which is not supported inside '&'"
enum { LINE_CAP = 8192, MAX_PROGRAMS = 4096 };

/* Compiles `pat` under prefix `prefix` and appends its C to `out`; returns NULL, or the refusal's text. `enc` is the
 * answer line's own word: `byte` or `utf8`, `,i` after it for a case-insensitive program. */
static const char *emit(FILE *out, const char *pat, const char *enc, const char *prefix)
{
    static pcrec_error err;
    pcrec_options o;
    pcrec_output res;
    pcrec_default_options(&o);
    o.features = "all,bool-ops";
    o.encoding = !strncmp(enc, "utf8", 4) ? PCREC_ENC_UTF8 : PCREC_ENC_BYTE;
    if (strstr(enc, ",i")) o.flags |= PCREC_CASELESS;
    o.prefix = prefix;
    memset(&res, 0, sizeof res);
    memset(&err, 0, sizeof err);
    if (pcrec_compile(pat, &o, &res, &err) != 0) return err.msg;
    fputs(res.c_src, out);
    pcrec_output_free(&res);
    return NULL;
}

int main(int argc, char **argv)
{
    static char line[LINE_CAP], whole[LINE_CAP + 8];
    static bool built[MAX_PROGRAMS];
    if (argc != 4 || strcmp(argv[1], "write")) { fprintf(stderr, "usage: emit_check write ANSWERS OUT.c\n"); return 2; }
    FILE *in = fopen(argv[2], "r"), *out = fopen(argv[3], "w");
    if (!in || !out) { perror("emit_check"); return 2; }
    int n = 0, nbuilt = 0;
    while (fgets(line, sizeof line, in)) {
        if (!strchr(line, '\n')) { fprintf(stderr, "emit_check: a line is too long\n"); return 2; }
        line[strcspn(line, "\n")] = 0;
        if (line[0] != 'P' || line[1] != '\t') continue;
        char *enc = line + 2, *pat = strchr(enc, '\t'), *r = pat ? strchr(pat + 1, '\t') : NULL;
        if (!r || n == MAX_PROGRAMS) { fprintf(stderr, "emit_check: bad line or too many programs: %s\n", line); return 2; }
        *pat++ = 0; *r++ = 0;
        char pre[2][16];
        snprintf(pre[0], sizeof pre[0], "p%d", n);
        snprintf(pre[1], sizeof pre[1], "w%d", n);
        snprintf(whole, sizeof whole, "(?:%s)\\z", pat);
        const char *msg = emit(out, pat, enc, pre[0]);
        if (*r == 'R') {
            built[n] = false;
            if (!msg || strcmp(msg, ROW8)) fprintf(stderr, "WRONG %s: should be refused as row 8: %s\n", pat, msg ? msg : "compiled");
            fprintf(out, "#define REFUSED%d %d\n", n, msg && !strcmp(msg, ROW8));
        } else {
            built[n] = !msg && !(msg = emit(out, whole, enc, pre[1]));
            if (msg) fprintf(stderr, "WRONG %s: refused: %s\n", pat, msg);
        }
        if (!built[n] && *r != 'R') fprintf(out, "#define REFUSED%d 0\n", n);
        nbuilt += built[n++];
    }
    if (!nbuilt) { fprintf(stderr, "emit_check: no program of %s compiled\n", argv[2]); return 2; }   /* the driver needs an artifact's types */
    fprintf(out, "\n#include \"emit_drive.h\"\nstatic const Program programs[] = {\n");
    for (int i = 0; i < n; i++)
        if (built[i]) fprintf(out, "    PROGRAM(p%d, P%d, w%d),\n", i, i, i);
        else fprintf(out, "    { .refused = REFUSED%d },\n", i);
    fprintf(out, "};\nint main(int argc, char **argv) { return drive(programs, %d, argc, argv); }\n", n);
    fclose(in);
    if (fclose(out)) { perror(argv[3]); return 2; }
    return 0;
}
