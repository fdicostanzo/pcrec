/* pcrec command-line interface.
 *
 *   pcrec [options] -o OUT FILE.rxt...             compile from .rxt file(s)
 *   pcrec [options] -o OUT.c --pattern 'PATTERN'    compile a literal pattern
 *   pcrec [options] -o - --pattern 'PATTERN'        self-contained C on stdout
 *
 * [REL-1.10]/D118: the gcc SHAPE — a positional operand is an input FILE,
 * never a pattern; --pattern is the only way to give a literal one.
 */

#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdarg.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

#include "pcrec.h"
/* The syntax-query modes read the construct registry, which is internal: the
 * CLI and the test suite are its only consumers, so it is not part of the
 * public surface (see src/dump/syntax_dump.c). main.c touches no registry
 * type — it calls two functions that hand back finished text. */
#include "core/internal.h"
/* [M5-SEAM] the ENCODING REGISTRY: the one table the `byte`/`utf8` names are
 * defined by, so this file maps no encoding name of its own (see D58/SR-10). */
#include "enc/enc.h"
#include "../shared/message.h"
#ifdef PCREC_HARNESS
/* [MEMFN] R17-b' B1 the harness lever `--harness=measures=FILE` hands the
 * kit a measurement set (memfn.h `mf_measures`, R-MS1). */
#include "gen/memfn_sites.h"
#endif

/* ---- THE CLI DIAGNOSTIC CHANNEL ([REVW.1] wave 1) -----------------------
 *
 * ONE diagnostic: `"pcrec: "`, the message, a newline, on stderr. Returns 1,
 * so a call site that refuses stays `return cli_err(...)`; a site that only
 * WARNS ignores it.
 *
 * IT IS CLI-LOCAL AND STAYS THAT WAY. The library does not print — every
 * refusal below `lib/pcrec.h` travels as a `pcrec_error`, and `src/`'s only
 * stdio is the four dump surfaces handing back finished text. That separation
 * is already right and this channel must not become the crack in it.
 *
 * D26: THE WORDING DOES NOT MOVE. This function owns the PREFIX and the
 * NEWLINE — the two things 73 call sites were each spelling by hand — and
 * nothing else. Every word of every message is the word it was.
 *
 * A message quotes text that is not ours (a library's line, a path), so its
 * control bytes are escaped on the way out (shared/message.h; K254). A message
 * is therefore ONE line: advice on lines of its own is printed after it.
 *
 * NO `where` PARAMETER. Lens 2's sketch and the wave-1 charter both give this
 * a leading `const char *where` rendered as `" (<where>)"`; MEASURED on this
 * tree, not one of the 79 stderr sites has that shape — the parentheticals in
 * these messages are prose inside the sentence, at a dozen different
 * positions, and none of them is a location this channel could compose. A
 * parameter with no caller is machinery ahead of a measured need (D77), so it
 * is not built; the day a site wants one, it is a two-line change here. */
static int cli_err(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
/* Prints "pcrec: <formatted message>\n" to stderr and returns 1 -- the ONE
 * place the "pcrec: " prefix and trailing newline are spelled, replacing 73
 * hand-written call sites. No `where` parameter: measured, no stderr site
 * needs one (see the comment above). */
static int cli_err(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    pcrec_message_line(stderr, "pcrec: ", fmt, ap);
    va_end(ap);
    return 1;
}

/* Prints "<path>: <why>", the form `perror` gives, for an output or input file
 * the command line named. */
static void path_err(const char *path, const char *why)
{
    pcrec_message_text(stderr, path);
    fprintf(stderr, ": %s\n", why);
}

/* The exit code `rc`, or 1 when something this run wrote to stdout was lost (a
 * full disk): a cut output is never exit 0. `main` asks it once, after every
 * form that prints. */
static int output_done(int rc)
{
    if (fflush(stdout) == 0 && !ferror(stdout)) return rc;
    return cli_err("write error on stdout");
}

/* Writes a listing the library built to stdout and frees it. NULL is a
 * listing that ran out of memory (K99): diagnosed. Returns the exit code. */
static int cli_print_listing(char *text)
{
    if (!text) return cli_err("%s", PCREC_LISTING_NOMEM);
    fputs(text, stdout);
    free(text);
    return 0;
}

#ifdef PCREC_HARNESS
/* [MEMFN] R17-b' B1 (r17b_prime.md §1.6 [rev3 B6], §3.1): THE HARNESS'S SET
 * READER, the test build's `--harness=measures=FILE` lever until [MEASURE-SET]
 * M0's loader ([KNOW-SRC]'s ksrc.c) gives a shipped compile one. FILE is a set
 * in measure_sets.md §1.2's section shape (TAB-separated; `#section NAME`;
 * each section's columns named by its last `#` line before data): the
 * `header` section's `id`/`rev`/`values_digest`/`class`/`tier`/`composite`
 * rows, and the `rows` section's `key`/`unit`/`value_e6`/`status`/`source`
 * columns. Only `kit.` rows with a value and a status other than `null` are
 * handed over (R-MS1: pcrec hands the kit its own rows, NULL ones not at all).
 * Every row is UNMEASURED: this reader reads no `format` and copies the digest
 * verbatim, so it cannot hold a noise to the digest that covers it
 * (span_cards.md §4.2; the MEASURED path is the loader's `--measures=FILE`).
 * It checks nothing the kit checks (the kit refuses a bad set at
 * mf_art_begin); a file it cannot read is a usage error. */
static char *hm_dup(const char *p, size_t n)
{
    char *d = malloc(n + 1);
    if (!d) { perror("malloc"); exit(1); }
    memcpy(d, p, n);
    d[n] = '\0';
    return d;
}

/* Loads a measurement set file for `--harness=measures=`: the set, or NULL
 * after its diagnostic. The set lives for the PROCESS (never freed: a test
 * build's one-shot CLI; a refused file's partial set too). */
static const mf_measures *harness_measures_load(const char *path)
{
    FILE *f = fopen(path, "r");
    if (!f) { cli_err("--harness=measures=%s: %s", path, strerror(errno)); return NULL; }
    mf_measures *ms = calloc(1, sizeof *ms);
    if (!ms) { perror("calloc"); exit(1); }
    mf_measure *rows = NULL;
    size_t cap = 0;
    char line[8192], cols[16][32];
    int ncol = 0, sect = 0;     /* 1 header, 2 rows, 0 other */
    while (fgets(line, sizeof line, f)) {
        size_t n = strlen(line);
        while (n && (line[n - 1] == '\n' || line[n - 1] == '\r')) line[--n] = '\0';
        if (!strncmp(line, "#section ", 9)) {
            sect = !strcmp(line + 9, "header") ? 1 : !strcmp(line + 9, "rows") ? 2 : 0;
            ncol = 0;
            continue;
        }
        if (line[0] == '#') {           /* the latest `#` line names the columns */
            ncol = 0;
            for (char *t = line + 1; ncol < 16; ) {
                char *e = strchr(t, '\t');
                size_t l = e ? (size_t)(e - t) : strlen(t);
                snprintf(cols[ncol++], sizeof cols[0], "%.*s", (int)l, t);
                if (!e) break;
                t = e + 1;
            }
            continue;
        }
        if (!n || !sect) continue;
        const char *cell[16] = { 0 };
        size_t clen[16] = { 0 };
        int nc = 0;
        for (char *t = line; nc < 16; ) {
            char *e = strchr(t, '\t');
            cell[nc] = t;
            clen[nc++] = e ? (size_t)(e - t) : strlen(t);
            if (!e) break;
            t = e + 1;
        }
        const char *get[6] = { 0 };     /* key value unit value_e6 status source */
        size_t gl[6] = { 0 };
        static const char *const want[6] = { "key", "value", "unit", "value_e6",
                                             "status", "source" };
        for (int c = 0; c < ncol && c < nc; c++)
            for (int w = 0; w < 6; w++)
                if (!strcmp(cols[c], want[w])) { get[w] = cell[c]; gl[w] = clen[c]; }
        if (sect == 1 && get[0] && get[1]) {
            char *v = hm_dup(get[1], gl[1]);
            if (gl[0] == 2 && !strncmp(get[0], "id", 2)) ms->id = v;
            else if (gl[0] == 3 && !strncmp(get[0], "rev", 3)) ms->rev = (uint32_t)strtoul(v, NULL, 10);
            else if (gl[0] == 13 && !strncmp(get[0], "values_digest", 13)) ms->values_digest = v;
            else if (gl[0] == 5 && !strncmp(get[0], "class", 5)) ms->cls = v;
            else if (gl[0] == 4 && !strncmp(get[0], "tier", 4)) ms->tier = v;
            else if (gl[0] == 9 && !strncmp(get[0], "composite", 9)) ms->composite = (uint8_t)atoi(v);
            else free(v);
        } else if (sect == 2 && get[0] && get[3]) {
            if (gl[0] < 4 || strncmp(get[0], "kit.", 4) || !gl[3]) continue;
            if (get[4] && gl[4] == 4 && !strncmp(get[4], "null", 4)) continue;
            if (ms->nrows == cap) {
                cap = cap ? cap * 2 : 64;
                rows = realloc(rows, cap * sizeof *rows);
                if (!rows) { perror("realloc"); exit(1); }
            }
            char *v = hm_dup(get[3], gl[3]), *end;
            long long x = strtoll(v, &end, 10);
            if (*end) {
                cli_err("--harness=measures=%s: value_e6 %s is not an integer", path, v);
                fclose(f);
                return NULL;
            }
            free(v);
            rows[ms->nrows++] = (mf_measure){ hm_dup(get[0], gl[0]), x,
                                              get[2] ? hm_dup(get[2], gl[2]) : NULL,
                                              get[5] ? hm_dup(get[5], gl[5]) : NULL,
                                              MF_NOISE_UNMEASURED, 0 };
        }
    }
    if (ferror(f)) {
        cli_err("--harness=measures=%s: %s", path, strerror(errno));
        fclose(f);
        return NULL;
    }
    fclose(f);
    ms->rows = rows;
    if (!ms->id) { cli_err("--harness=measures=%s: no `id` in its header section", path); return NULL; }
    return ms;
}
#endif

/* [ART-SIZE] Parse a RAISE-ONLY size override. Shared by both caps so the
 * two cannot drift in what they accept, and so the "below the default is a
 * malformed option" rule has exactly one implementation. */
static int parse_raise_only(const char *arg, const char *flag,
                            unsigned long long floor, uint64_t *slot)
{
    char *end = NULL;
    errno = 0;
    unsigned long long v = strtoull(arg, &end, 10);
    /* ERANGE: a number past 2^64 - 1 is not a value of the field; strtoull
     * would hand back ULLONG_MAX for it (r197 F1). */
    if (!end || *end || arg[0] == '-' || v == 0 || errno == ERANGE) {
        cli_err("%s wants a positive integer below 2^64 (got '%s')",
                flag, arg);
        return 1;
    }
    if (v < floor) {
        cli_err("%s is RAISE-ONLY: %llu is below the built-in "
                        "limit of %llu. These overrides exist to let a caller "
                        "accept a larger artifact, never to make a build "
                        "refuse one it would have accepted",
                flag, v, floor);
        return 1;
    }
    *slot = (uint64_t)v;
    return 0;
}

/* [LIM-2] N1 THE GENERAL RAISE-ONLY SURFACE (D84 ruling 1, generalized here
 * rather than hand-copied four more times). `parse_raise_only` above still
 * owns the ONE "below the built-in default is a malformed option" rule and
 * its ONE error message; this table is what DISPATCHES an argv token to it —
 * a flag's argv spelling, the built-in floor it may only rise above, and the
 * `pcrec_options` field it writes, addressed by `offsetof` rather than a
 * hand-written setter. Its rows are src/core/raise_only.def's, the ONE
 * declaration the library's accessor and its own refusal also expand
 * (RAISE-ONLY-FAMILY, r197 F1b): a new raise-only cap is one row THERE.
 *
 * `PCREC_MAX_DFA_STATES_TABLE` carries NO row: its consumer is the
 * table-engine's EMITTED cell type (a C `short`/`unsigned short`,
 * src/gen/emit_dfa.c), so raising the CHECK here past what that format can
 * represent would be a lever whose number the artifact cannot honour — see
 * limits.def's own comment on that row and docs/spec/limits.md §3.6. */
typedef struct {
    const char *flag;   /* argv spelling, no trailing '=' */
    unsigned long long floor;
    size_t offset;      /* offsetof(pcrec_options, <field>) */
} RaiseOnlyLimit;

static const RaiseOnlyLimit raise_only_limits[] = {
#define PCREC_RAISE_ONLY(row, field, flag) \
    { flag, (row), offsetof(pcrec_options, field) },
#include "core/raise_only.def"
#undef PCREC_RAISE_ONLY
};
#define N_RAISE_ONLY_LIMITS \
    ((int)(sizeof raise_only_limits / sizeof raise_only_limits[0]))

/* Is argv token `a` spelled "<flag>=<value>" for one of the rows above?
 * Returns the row index, or -1. Called once per argv token regardless of
 * match — the same shape every other flag in this file's `else if` chain
 * already costs on a non-matching token. */
static int raise_only_match(const char *a)
{
    for (int i = 0; i < N_RAISE_ONLY_LIMITS; i++) {
        size_t n = strlen(raise_only_limits[i].flag);
        if (!strncmp(a, raise_only_limits[i].flag, n) && a[n] == '=')
            return i;
    }
    return -1;
}

/* Prints the CLI's usage text to `f` -- one large string literal, no logic. */
static void usage(FILE *f)
{
    fputs("usage: pcrec [options] -o OUT FILE.rxt...\n"
          "       pcrec [options] -o OUT.c --pattern 'PATTERN'\n"
          "       pcrec [-p PREFIX] [-e ENC] -o OUT.c --subst 'TEMPLATE'\n"
          "       pcrec --emit-support [-o FILE]\n"
          "  FILE.rxt ...   one or more existing .rxt SOURCE files (see\n"
          "                 below); each is compiled exactly as the other\n"
          "                 form compiles a literal --pattern. A prefix\n"
          "                 collision across files is refused, naming both\n"
          "  --pattern 'X'  compile the literal pattern X instead of a file.\n"
          "                 Exactly one; does not combine with a FILE operand\n"
          "  --subst 'T'    compile the SUBSTITUTION TEMPLATE T ($n ${n}\n"
          "                 $name ${name} $$, and ${!var}) into a subst\n"
          "                 artifact: a render element any rx whose groups\n"
          "                 fit binds to at run time (docs/spec/subst_api.md)\n"
          "  --subst-file F the template is FILE's bytes, verbatim\n"
          "  --emit-support the subst SUPPORT UNIT (flatten, replace-all, the\n"
          "                 by-name map helper) to stdout or -o FILE; takes\n"
          "                 no other option (docs/spec/subst_api.md 10)\n"
          "  -o FILE        output C file; a matching header FILE with .h is\n"
          "                 also written. '-o -' prints self-contained C to\n"
          "                 stdout with no header file. '-o DIR' writes\n"
          "                 <dir>/<prefix>.c and .h per target, for several\n"
          "                 targets pooled across one or more .rxt files\n"
          "  -p PREFIX      symbol prefix for generated identifiers (default rx)\n"
          "  -e ENCODING, --encoding=ENCODING\n"
          "                 subject encoding for THIS pattern: byte (default)\n"
          "                 or utf8, both compile. Per-compile, never global:\n"
          "                 two patterns in one binary may use different\n"
          "                 encodings\n"
          "  -i             match case-insensitively; folded into the\n"
          "                 automaton, no run-time cost. The fold follows\n"
          "                 the encoding: byte = ASCII letters (plus the\n"
          "                 Latin-1 pairs under --ucp), utf8 = Unicode\n"
          "                 simple case folding\n"
          "  --ucp          Unicode semantics for \\d \\s \\w and the POSIX\n"
          "                 classes (PCRE2_UCP; the pattern spelling is\n"
          "                 (*UCP)). Module 'ucp', implied by -e utf8; under\n"
          "                 byte it means Latin-1. See docs/spec/cli.md\n"
          "  --emit-main    append a standalone main() (subject from argv[1])\n"
          "  --pattern-esc  the --pattern VALUE is the .rxt format's quoted-\n"
          "                 escape form (\\\" \\\\ \\n \\t \\r \\f \\v \\xHH), decoded by\n"
          "                 pcrec's own decoder. Lets a multi-line or high-byte\n"
          "                 pattern be written on one line; \\x00 is refused (K9)\n"
          "  --no-captures  emit a matcher with no capture output (RX_NCAPS 1;\n"
          "                 the DFA wherever the pattern allows one). Captures\n"
          "                 are ON by default; this is the generation axis\n"
          "                 that recovers the pre-M4.5 pure-DFA artifact for\n"
          "                 a group-bearing pattern\n"
          "  --emit-ir      print the VM PROGRAM LISTING for the pattern and exit:\n"
          "                 labels, choice points with their preference order,\n"
          "                 capture slot assignments, island boundaries and\n"
          "                 callout sites. A query -- takes no -o, emits no C.\n"
          "                 Produced by the emitter's own walk, so it cannot\n"
          "                 drift from the code it describes. TAB-separated,\n"
          "                 one #section per table with its own column header\n"
          "                 (docs/spec/ir_listing.md); a DEBUG listing, VM-only\n"
          "  --emit-facts[=ENC,...]\n"
          "                 print the PATTERN-FACTS record for the pattern (or\n"
          "                 one target of a .rxt FILE: --target NAME) and\n"
          "                 exit: every fact (necessary byte/run/set, start\n"
          "                 anchor, end window), its status, whether a pass\n"
          "                 asked for it, and WHY, plus the artifact's own\n"
          "                 decision stamps -- one compile per listed encoding\n"
          "                 (default: the -e in effect). A query -- takes no -o,\n"
          "                 emits no C. TAB-separated #sections\n"
          "                 (docs/spec/facts_listing.md); a DEBUG listing\n"
          "  --trace        emit an INSTRUMENTED matcher that prints every\n"
          "                 resume-frame push/pop and capture write to stderr\n"
          "                 as it runs. A generation axis: never the default,\n"
          "                 and the artifact says so. A search the DFA finishes\n"
          "                 (<PREFIX>_VM_SEARCH \"dfa\") prints nothing; add\n"
          "                 -fno-vm-free-search to trace it\n"
          "  --engine=E     dfa | vm | auto (default auto). Diagnostic: a\n"
          "                 request the pattern cannot honour is REFUSED, never\n"
          "                 silently downgraded. --engine=vm also disables the\n"
          "                 DFA prefilter, so the VM derives the whole span\n"
          "                 independently -- which is what makes it usable as a\n"
          "                 cross-check against the DFA rather than an echo of it\n"
          "  --memfn=OPTS   the search-code kit's options, one opaque comma-\n"
          "                 separated string (e.g. no-NAME denies a kit row);\n"
          "                 validated by the kit, whose refusal is shown as\n"
          "                 is. Inert at -fno-memfn-simd for SIMD-layer rows\n"
          "                 (docs/spec/cli.md). --list-axes lists the rows\n"
          "  --tune=N       the SPEED-VS-SIZE DIAL: -2 | -1 | 0 | 1 | 2, or\n"
          "                 equivalently min-size | size | balanced | speed |\n"
          "                 max-speed (default 0/balanced, today's defaults\n"
          "                 byte for byte). A NEGATIVE value needs the = form\n"
          "                 (--tune=-2); the aliases have no leading dash and\n"
          "                 are the preferred spelling. Out of range is an\n"
          "                 error, never a clamp. Every position answers\n"
          "                 identically; the artifact stamps <PREFIX>_TUNE.\n"
          "                 The per-position switch table is docs/spec/\n"
          "                 tuning.md section 5\n"
          "  --part-layout=CLASS:V[,CLASS:V...]  how a PART class is linked\n"
          "                 into its callers: CLASS prefilter | compound |\n"
          "                 find | wrap, V auto | shared | inline\n"
          "  --part-inline-rank=R  inline every copyable part whose hottest\n"
          "                 call site ranks R or above: none | R3 | R2 | R1 |\n"
          "                 R0 | measured\n"
          "  --part-residual=V  the layout of every part neither decided:\n"
          "                 auto | shared | inline. All three answer\n"
          "                 identically; a part a layout cannot apply to keeps\n"
          "                 its own, stamped <PREFIX>_PART_LAYOUT (docs/spec/\n"
          "                 tuning.md sections 2.51-2.53)\n"
          "  --step-budget=N  backtrack resumptions the emitted VM may spend\n"
          "                 before returning PCREC_ERR_STEPS (default:\n"
          "                 500,000,000, D51; docs/spec/limits.md)\n"
          "  --work-budget=N  work units the emitted VM may spend on forward\n"
          "                 work the fail label does not see (frames discarded\n"
          "                 at a cut, frameless scan iterations) before\n"
          "                 returning PCREC_ERR_WORK. A SEPARATE counter\n"
          "                 from the step budget (default: 1,000,000,000, D49;\n"
          "                 docs/spec/limits.md)\n"
          "  --fno-step-budget  emit no step counter at all -- and no work\n"
          "                 counter either, one gate for both. Zero cost, and\n"
          "                 honest because the artifact says so\n"
          "  --warn-emit-bytes=N   warn (never refuse) when an accepted\n"
          "                        artifact exceeds N total bytes; 0 disables\n"
          "  --max-emit-code-bytes=N, --max-emit-bytes=N\n"
          "                 RAISE the two emitted-size limits (bytes of\n"
          "                 emitted C source, comments excluded; the .o is\n"
          "                 ~17% of that). Raise-only: a value below the\n"
          "                 built-in limit is refused. Defaults 500,000 code\n"
          "                 / 1,000,000 total. For a real build put these in\n"
          "                 the pattern source's config block instead\n"
          "  --size-cap=refuse|degrade  what an artifact over either limit,\n"
          "                 or over the VM-node limit, gets. refuse: REFUSE\n"
          "                 it rather than ship a slower one that fits\n"
          "                 (denies every size-cap retry that\n"
          "                 costs run time). degrade (default): ship the\n"
          "                 first smaller form that fits (docs/spec/limits.md)\n"
          "  --max-nfa-states=N, --max-dfa-states-goto=N, --max-subset-elems=N\n"
          "                 [LIM-2] RAISE three compile-time construction\n"
          "                 budgets (NFA states, the states of the DFA that\n"
          "                 tries one start at a time, and K7's subset-\n"
          "                 construction element total). Same raise-only\n"
          "                 rule as above. Defaults 131,072 / 10,000 /\n"
          "                 48,000,000. --engine=dfa pays whichever of\n"
          "                 these applies in full; see docs/spec/limits.md\n"
          "  --max-auto-dfa-elems=N\n"
          "                 [LIM-2] RAISE the AUTO route's own DFA-attempt\n"
          "                 work budget (K7 elements; default 30,000,000,\n"
          "                 below --max-subset-elems by design). Only\n"
          "                 applies under --engine=auto: over budget there,\n"
          "                 the DFA attempt is abandoned and the compile\n"
          "                 falls back to the VM (a pattern with an '&' of\n"
          "                 module bool-ops has no other engine and is\n"
          "                 refused). --engine=dfa is unaffected\n"
          "                 and pays --max-subset-elems' own cap instead\n"
          "  --max-lookaround-dfa-cells=N\n"
          "                 RAISE the cells budget of a compile attempt whose\n"
          "                 lookarounds the DFA hosts (default 16,384 table\n"
          "                 cells, summed over the attempt's machines). Over\n"
          "                 it the lookaround DFA is declined: the compile\n"
          "                 ships the artifact it builds without it, or, under\n"
          "                 --engine=dfa, refuses where that compile does.\n"
          "                 Raise-only\n"
          "  --max-attempt-dfa-cells=N\n"
          "                 RAISE the size a DFA that tries one start at a\n"
          "                 time may have: states times (byte classes + 24,\n"
          "                 at least 36), default 111,000. Over it the\n"
          "                 pattern goes to the VM, or, under --engine=dfa,\n"
          "                 is refused.\n"
          "                 Raise-only\n"
          "  --backtrack-frames=N  the resume-stack capacity. Default: sized\n"
          "                 exactly where the pattern's depth is statically\n"
          "                 bounded, a stamped default otherwise\n"
          "  -h, --help     this help\n"
          "  --version      print the pcrec version and exit\n"
          "\n"
          "compiling from a .rxt SOURCE file (docs/spec/rxt_format.md):\n"
          "  FILE.rxt       (see above) compiles the `target` lines of a\n"
          "                 .rxt source. Each target is its own artifact\n"
          "                 under its own prefix, built from the pattern\n"
          "                 block its definition names, under the configs\n"
          "                 its `with` list composes. Several files may be\n"
          "                 given; their targets are pooled before -o's\n"
          "                 rule (above) is applied. A file that declares no\n"
          "                 target is a library and builds nothing, at exit 0\n"
          "  --target NAME  build only the target with this prefix\n"
          "  --lib-path DIR, -I DIR\n"
          "                 a directory to resolve `lib \"path\"` references\n"
          "                 against. Repeatable; order is the search order,\n"
          "                 after the source file's own directory\n"
          "\n"
          "syntax queries (no pattern, no -o):\n"
          "  --list-syntax     TSV of every non-base construct pcrec knows\n"
          "  --list-definitions  TSV of the replacement/definition table\n"
          "                    (D85): one line per (row, definition), the\n"
          "                    core-syntax substitution and the option-scope\n"
          "                    tag it fires under. Joins --list-syntax on\n"
          "                    kind/selector/syntax\n"
          "  --list-verbs      TSV of the (*VERB) names pcrec recognises\n"
          "  --list-families   TSV of the construct FAMILIES (D71): one line\n"
          "                    per family, `built` ANDed over its spellings\n"
          "  --list-axes       TSV of the optimization-axis registry ([CHK-2]):\n"
          "                    one line per (axis, candidate), preference order,\n"
          "                    with its stamp, deny/force flag and one-line\n"
          "                    description. No --flavour axis\n"
          "  --list-limits     TSV of every numeric limit (D90/[LIM-1]): one\n"
          "                    line per limit, its value, unit, kind, whether\n"
          "                    a flag/-D/nothing overrides it, and a one-line\n"
          "                    description. No --flavour axis\n"
          "  --list-cpu-targets  TSV of the CPU families and targets\n"
          "                    -fmemfn-simd=LIST accepts, the host's family\n"
          "                    marked; every cell the kit's own text\n"
          "  --list-schema     TSV of the .rxt FORMAT's own schema\n"
          "                    ([DD-13b.W23.1]): one line per (scope, line\n"
          "                    kind), with its value shape, what may be\n"
          "                    indented under it, cardinality, constraints and\n"
          "                    which readers validate it, plus a `surface`\n"
          "                    section naming what it does NOT validate and\n"
          "                    why. No --flavour axis\n"
          "  --explain SYNTAX  what pcrec knows about one construct, e.g. '\\\\v'\n"
          "  --flavour NAME    restrict either query to a flavour (only 'pcre2'\n"
          "                    exists today; a second one arrives with SR-7)\n"
          "  --count-groups --pattern PATTERN\n"
          "                    check the pattern as a compile does, emit\n"
          "                    nothing, and print the number of capturing\n"
          "                    groups. A pattern pcrec refuses is refused\n"
          "                    here too, with the same diagnostic\n"
          "  --callout N:ATTRS declare numbered callout N's attributes for\n"
          "                    --pattern (consume, once; repeatable); a .rxt\n"
          "                    block says 'callout N ATTRS'\n"
          "  --allow-code=LANGS\n"
          "                    grant the compile its pattern's embedded code\n"
          "                    ((?C`c: ...`), language 'c'); the only way to\n"
          "                    enable it: no --features list or file can\n"
          "  --code-header LANG:HEADER\n"
          "                    #include HEADER (\"name\" or <name>; a bare name\n"
          "                    means \"name\") after the matcher for --pattern's\n"
          "                    LANG code (repeatable); a .rxt file says\n"
          "                    'code-header LANG HEADER'\n"
          "  --include-block FRAGMENT:LINE\n"
          "                    with one file operand ENTRY: the pattern is\n"
          "                    the `pattern` block at LINE of FRAGMENT, a\n"
          "                    file ENTRY's include lines reach; its code is\n"
          "                    allowed only through sha256-pinned lines\n"
          "  --list-callouts FILE\n"
          "                    TSV, one row per callout site of each target\n"
          "                    of FILE: source, binding, firing class, the\n"
          "                    trust a build would give its code and the\n"
          "                    pinned lines it came through, and the code,\n"
          "                    escaped. Needs no --allow-code; writes no C\n"
          "  --features LIST   enable feature modules for this invocation:\n"
          "                    'none', or a comma-separated list of names\n"
          "                    from --list-syntax's module column, a frozen\n"
          "                    named set ('std1') and 'all', which leaves out\n"
          "                    'bool-ops' (default: std1 — an explicit\n"
          "                    --features always wins over the default; see\n"
          "                    docs/dev/decisions.md D37). Composes with\n"
          "                    every mode. Most modules have no producer\n"
          "                    yet, so enabling one changes no verdict —\n"
          "                    the gate's state is visible via --probe-ask's\n"
          "                    answered_at either way\n"
          "  --list-source FILE\n"
          "                    TSV of a `.rxt` SOURCE file AS WRITTEN (DD-13b\n"
          "                    W1): one row per head declaration and per\n"
          "                    pattern block, in FILE ORDER. The head ends at\n"
          "                    the first `pattern` row, so a head row is\n"
          "                    exactly one preceding it. Never resolved --\n"
          "                    `config` composition is validated, not applied\n"
          "  --probe-ask WANT CONSTRUCT\n"
          "                    drive the construct's doorway ONCE at ask\n"
          "                    level WANT (claim|verdict|result) and report\n"
          "                    the parser cursor. TSV: doorway, want,\n"
          "                    answered_at, pos_before, pos_after, outcome,\n"
          "                    at, ep_set_certain, end, msg. The cursor rule\n"
          "                    (pos moves only under result) is what\n"
          "                    tests/spec_mod0's check06 compares here\n", f);
}

/* [M5-SEAM] (D58) The encoding is a PER-COMPILE scalar, so this sets a field
 * of THIS invocation's options and nothing else — there is no global to set.
 * The name is looked up in the ENCODING REGISTRY (src/enc/) rather than
 * mapped by hand here: [SR-10]'s motivating instance was precisely this site
 * hand-mapping "utf8" while src/core/compile.c separately hand-wrote the
 * diagnostic for it. Whether the named encoding is IMPLEMENTED is not asked
 * here — pcrec_compile() owns that refusal, so the CLI and a library caller
 * get the same answer for the same request. */
static int set_encoding(pcrec_options *opt, const char *v)
{
    const PcrecEnc *e = pcrec_enc_by_name(v);
    if (!e) {
        char names[128];
        pcrec_enc_names(names, sizeof names);
        cli_err("unknown encoding '%s' (want %s)", v, names);
        return -1;
    }
    opt->encoding = e->id;
    return 0;
}

/* The path's final component after the last '/', or the whole path if none. */
static const char *base_name(const char *path)
{
    const char *s = strrchr(path, '/');
    return s ? s + 1 : path;
}

/* Writes `text` to `path` in place, checking fopen/ferror/fclose and
 * diagnosing each failure by name; returns -1 on any of them. Used only for
 * a target that is not a regular file (a device, a FIFO, a symlink), where a
 * rename would replace the thing the caller named. */
static int write_in_place(const char *path, const char *text)
{
    FILE *f = fopen(path, "w");
    if (!f) { path_err(path, strerror(errno)); return -1; }
    fputs(text, f);
    if (ferror(f)) { fclose(f); path_err(path, "write error"); return -1; }
    if (fclose(f) != 0) { path_err(path, strerror(errno)); return -1; }
    return 0;
}

/* Sets *same to whether the existing file `path` holds exactly `text`
 * (`n` bytes). Returns -1, diagnosed, when it cannot be read. */
static int file_equals(const char *path, const char *text, size_t n, int *same)
{
    FILE *f = fopen(path, "rb");
    if (!f) { path_err(path, strerror(errno)); return -1; }
    char buf[4096];
    size_t off = 0;
    *same = 1;
    while (*same) {
        size_t got = fread(buf, 1, sizeof buf, f);
        if (got == 0) break;
        if (got > n - off || memcmp(buf, text + off, got) != 0) *same = 0;
        else off += got;
    }
    if (ferror(f)) { fclose(f); path_err(path, "read error"); return -1; }
    fclose(f);
    if (*same && off != n) *same = 0;
    return 0;
}

/* [CLI-OUTKEEP] Writes `text` to `path` ONLY WHEN THE BYTES CHANGE, so a
 * Makefile may re-run pcrec on every build without forcing a recompile
 * (docs/spec/cli.md §1.2¶3). An existing regular file that already holds the
 * text is not touched (bytes and mtime). Otherwise the text goes to a temp
 * file in the SAME directory, which is renamed over `path`: an interrupted or
 * failed run leaves the old file whole. The replacement keeps the old file's
 * permission bits (owner and group are not preserved); a new file gets the
 * umask default. A target that is not a regular file is written in place.
 * Returns -1, diagnosed, on any failure, the old file intact. */
static int write_file(const char *path, const char *text)
{
    size_t n = strlen(text);
    struct stat st;
    int have = lstat(path, &st) == 0;
    if (!have && errno != ENOENT) { path_err(path, strerror(errno)); return -1; }
    if (have && !S_ISREG(st.st_mode)) return write_in_place(path, text);
    if (have) {
        int same;
        if (file_equals(path, text, n, &same) != 0) return -1;
        if (same) return 0;
    }

    size_t tl = strlen(path) + 32;
    char *tmp = malloc(tl);
    if (!tmp) { perror("malloc"); return -1; }
    snprintf(tmp, tl, "%s.pcrec-tmp.%ld", path, (long)getpid());
    int fd = open(tmp, O_WRONLY | O_CREAT | O_EXCL, 0666);
    if (fd < 0) { path_err(tmp, strerror(errno)); free(tmp); return -1; }
    int ok = 1;
    for (size_t off = 0; ok && off < n;) {
        ssize_t w = write(fd, text + off, n - off);
        if (w < 0 && errno == EINTR) continue;
        if (w <= 0) { path_err(tmp, "write error"); ok = 0; }
        else off += (size_t)w;
    }
    if (ok && have && fchmod(fd, st.st_mode & 07777) != 0) { path_err(tmp, strerror(errno)); ok = 0; }
    if (close(fd) != 0 && ok) { path_err(tmp, strerror(errno)); ok = 0; }
    if (ok && rename(tmp, path) != 0) { path_err(path, strerror(errno)); ok = 0; }
    if (!ok) unlink(tmp);
    free(tmp);
    return ok ? 0 : -1;
}

/* [DD-13b.W1.2] EVERY OPTION THIS CLI UNDERSTANDS, IN ONE PLACE.
 *
 * These were locals of `main` until a `.rxt` source's `config` block gained
 * a `pcrec <raw>` line, which has to mean the SAME thing the command line
 * means — a flag that reads one way on the command line and another in a
 * config block is exactly the two-homes drift D24 exists to prevent, one
 * surface over. So the argument loop became `cli_parse` over this struct
 * and the config block is a second CALLER of it, never a second parser.
 *
 * THE LAYOUT IS LOAD-BEARING: `opt` is FIRST and everything else follows,
 * because a config block may set the compile options and nothing else, and
 * `cli_extras_clean` checks that by testing the bytes PAST `opt` against
 * zero. Written as a field list it would be a list to keep in step with
 * this struct; written as one span it covers a field added tomorrow by an
 * author who never reads this comment. `saw_prefix` is in the tail rather
 * than being inferred from `opt.prefix` for exactly that reason — `-p` sets
 * a field inside `opt`, so the span cannot see it, and this is how it is
 * brought back under the same guard. */
#ifdef PCREC_HARNESS
/* K172: ONE gate over the WHOLE lever record (it is zeroed at start, so a
 * member added to PcrecHarnessOptions joins by existing): any set member
 * makes a `.rxt` compile carry the emit input, as `--pattern`'s does. */
static int harness_any(const PcrecHarnessOptions *h)
{
    static const PcrecHarnessOptions zero;
    return memcmp(h, &zero, sizeof zero) != 0;
}

/* [CHECKERS] U2e-2 R3: the VALUED levers' parsers (harness_levers.def's
 * `parse` column), each given the text after `--harness=SPELLING`; 0 on
 * success, 1 after its diagnostic. */
/* [MEMFN] R17-b' B1: the set handed to the kit (a test build's); it lives
 * for the process (r170 MEMSTRUCT-1: a repeated lever leaves the earlier
 * set allocated, never read) */
static int lever_parse_measures(const char *v, PcrecHarnessOptions *h)
{
    h->measures = harness_measures_load(v);
    return h->measures ? 0 : 1;
}

/* [MEMFN] R-45: the kit's valued lever, the span forms' inline head. N is
 * parsed here as strictly as mf_lever parses it (plain decimal digits, no
 * sign or space; review r35 F23), its top the kit's own constant, so a
 * refusal is the option's, never a compile's. */
static int lever_parse_span_head(const char *v, PcrecHarnessOptions *h)
{
    unsigned long n = 0;
    int bad = !*v;
    for (; *v && !bad; v++)
        bad = *v < '0' || *v > '9' ||
              (n = n * 10 + (unsigned long)(*v - '0')) > MF_SPAN_HEAD_MAX;
    if (bad) {
        cli_err("--harness=span-head= wants a head of 0..%d positions in decimal digits",
                MF_SPAN_HEAD_MAX);
        return 1;
    }
    h->span_head = (unsigned)n + 1;
    return 0;
}

/* [REQ-EMPTYCAT] span_arms §3.7: the necessary-run walk's restored arms,
 * names joined by '+' (src/facts/walk_arms.def). */
static int lever_parse_restore(const char *v, PcrecHarnessOptions *h)
{
    int bad = pcrec_walk_arms_parse(v, &h->walk_arms);
    if (bad >= 0) {
        const char *bp = v + bad;
        cli_err("--harness=restore= wants walk arm names joined by '+' "
                "(no arm '%.*s')", (int)strcspn(bp, "+"), bp);
        return 1;
    }
    return 0;
}

/* [CHOICE-TIES] one reader of "what does the scan prove" given an answer
 * (src/gen/scan_asks.def). */
static int lever_parse_scan_ask(const char *v, PcrecHarnessOptions *h)
{
    h->scan_ask = pcrec_scan_ask_parse(v);
    if (h->scan_ask) return 0;
    cli_err("--harness=scan-ask= wants READER:yes or READER:no, a reader of "
            "src/gen/scan_asks.def (not '%s')", v);
    return 1;
}

/* [CHECKERS] U2e-2 R3: `--harness=` + `x` against every lever row: -1 no
 * row's spelling (the caller's unknown-option path), 0 set, 1 a valued
 * lever's parser refused (its diagnostic printed). A bit row matches its
 * whole spelling, a valued row (spelling ends `=`) its prefix. */
static int harness_lever_arg(const char *x, PcrecHarnessOptions *h)
{
#define LEVER_ARG_BIT(SPELLING, FIELD, PARSE) \
    if (!strcmp(x, SPELLING)) { h->FIELD = 1; return 0; }
#define LEVER_ARG_VALUE(SPELLING, FIELD, PARSE) \
    if (!strncmp(x, SPELLING, sizeof SPELLING - 1)) \
        return PARSE(x + sizeof SPELLING - 1, h);
/* [FLAG-DEMOTE] the AXIS row: `x` against each internal key's lever cell
 * (core/axes.def's `PCREC_XAXIS` rows), less its `--harness=` prefix. */
#define LEVER_ARG_AXIS(SPELLING, FIELD, PARSE) \
    { const PcrecXKey k_ = pcrec_xaxis_by_lever(x); \
      if (k_) { pcrec_xset_add(&h->FIELD, k_); return 0; } }
#define PCREC_LEVER(ID, KIND, SPELLING, FIELD, PARSE) \
    LEVER_ARG_##KIND(SPELLING, FIELD, PARSE)
#include "core/harness_levers.def"
#undef PCREC_LEVER
#undef LEVER_ARG_AXIS
#undef LEVER_ARG_VALUE
#undef LEVER_ARG_BIT
    return -1;
}
#endif
typedef struct {
    pcrec_options opt;

    const char *outpath;
    /* [REL-1.10] the literal PATTERN, set ONLY by `--pattern` (D118): the
     * positional slot is FILE OPERANDS now (below), never a pattern. */
    const char *pattern;
    /* [M4-SUBST] a SUBST compile (docs/spec/subst_api.md §5): the template text
     * (`--subst`) or its file (`--subst-file`); and `--emit-support`, the
     * support unit (§10), a mode that takes no other option. */
    const char *subst;
    const char *subst_file;
    int         emit_support;
    int         list_syntax;
    int         list_definitions;
    int         list_verbs;
    int         list_families;
    int         list_axes;
    int         list_limits;
    int         list_cpu_targets;
    int         list_schema;
    int         count_groups;
    int         emit_ir;
    /* [PATFACTS] `--emit-facts[=ENC,...]`: "" for the bare flag (the
     * compile's own `-e`), else the comma-separated encoding list. */
    const char *emit_facts;
    /* [DD-13b.W23.3] the `--pattern` VALUE is the `.rxt` format's
     * quoted-escape form, decoded by pcrec's one decoder (§2.19). */
    int         pattern_esc;
    int         saw_prefix;
    int         want_help;
    /* [REL-1.4] `--version` -- same shape as `want_help` immediately above
     * (a FLAG, not a print-and-exit here): a `config` block's `pcrec
     * --version` must not print and exit 0 in the middle of a compile, and
     * `cli_extras_clean`'s byte-span check already refuses any nonzero byte
     * in CliState's tail with no clause of its own, this field included. */
    int         want_version;
    const char *explain;
    const char *flavour;
    const char *probe_want;
    /* [REL-1.10] `--probe-ask WANT CONSTRUCT`'s CONSTRUCT is the flag's OWN
     * second argument now (D118 addendum item i) -- a syntax fragment, not
     * a pattern, and never through the operand slot below. */
    const char *probe_construct;
    const char *features;
    const char *list_source;
    /* [INLINE-C] stage 3 `--list-callouts FILE`, the reviewer's view
     * (docs/spec/cli.md §2.15). */
    const char *list_callouts;
    /* [FINDINGS] B2 the two analysis listings (docs/spec/findings.md §8):
     * `--list-analyses` (the store's names) and `--list-analysis X`, X a
     * bundle NAME or a `.rxt` FILE (the per-target view). */
    int         list_analyses;
    const char *list_analysis;
    /* [KNOW-SRC] K3 `--view=V`: `--list-analysis NAME`'s view of the
     * bundle itself (`canonical` or `decoded`, docs/spec/findings.md
     * §8.4/§8.5) instead of the chain-and-resolution listing; NULL for that
     * listing. A modifier of that one mode, not a mode of its own. */
    const char *list_view;
    /* [MEASURE-SET] M0 `--list-measurements` ("" : the sets index) and
     * `--list-measurements=X` (X a set NAME, NAME@REV or FILE: that set's
     * canonical view, or `--view`'s), docs/spec/measures.md §6. */
    const char *list_measurements;
    const char *target;
    const char **libdirs;
    size_t      nlibdirs, libcap;
    /* [REL-1.10] POSITIONAL OPERANDS ARE INPUT FILES NOW (D118): each an
     * existing `.rxt` source, compiled exactly as the retired `--source
     * FILE` did. Zero or more -- `compile_sources` is the sole reader. */
    const char **files;
    size_t      nfiles, filecap;
    /* [INLINE-C] 1b `--callout N:attrs` (repeatable): the numbered
     * callouts' declarations for a `--pattern` compile. In the tail, so a
     * `config` block's `pcrec` line cannot set one: a declaration belongs
     * to one pattern, which is why the `.rxt` spelling is a BLOCK line. */
    PcrecCalloutDecl *callouts;
    int         ncallouts;
    /* [INLINE-C] stage 2 `--allow-code=LANGS` (cli.md §1.22), copied into
     * `opt.allow_code` by the compile paths, and `--code-header LANG:HDR`
     * (repeatable). In the tail, so no `config` block's `pcrec` line can
     * set either: code is enabled by the invoker, never by a file
     * (inline_c.md §5.1). */
    const char *allow_code;
    PcrecCodeHeader *code_headers;
    int         ncode_headers;
    /* [INLINE-C] stage 3 `--include-block FRAGMENT:LINE` (cli.md §1.23):
     * the pattern is the block at LINE of FRAGMENT, a file the one file
     * operand (the ENTRY) includes, read from the entry's own parse; the
     * `block_*` fields are its source position and its reach graph, filled
     * by `cli_include_block` (which empties the operand slot). */
    const char *include_block;
    const char *block_file;
    size_t      block_line, block_col;
    int         block_esc;
    const char *block_origin;
    const struct RxtReach *block_reach;
#ifdef PCREC_HARNESS
    /* [COMPOUND] the harness lever (docs/design/compound.md §A.11): only
     * `build/pcrec-harness` has the field or the option; in the tail, so a
     * `config` block cannot set it. */
    PcrecHarnessOptions harness;
#endif
} CliState;

/* [REVW.4] wave 4 (L11-F4) — THE MODE RELATION, WRITTEN ONCE.
 *
 * `main` dispatches on MODES: the seven registry queries, `--explain`,
 * `--count-groups`, `--emit-ir`, `--probe-ask`, `--list-source` and
 * compiling from a FILE OPERAND (D118 -- the retired `--source`'s own
 * mechanism, `nfiles != 0`). Each mode that RETURNS from `main` on its own
 * first refuses
 * the other modes it does not compose with — and until this wave that
 * refusal was spelled out SIX TIMES as an `||` chain, with FOUR DIFFERENT
 * memberships (13 / 12 / 9 / 8 flags), no two of which a reader could
 * compare without counting. Adding a mode meant remembering six chains and
 * knowing which of the four each one belongs to; the review's finding is
 * that the arrangement is correct today only because of BLOCK ORDER.
 *
 * ONE TABLE of modes, ONE activity test, and a NAMED MASK per site. The
 * memberships below are the NARROWEST-PER-SITE, i.e. exactly what each site
 * accepts and refuses today (Frank's ruling for this item): this is an
 * extraction, not a contract change, and `docs/spec/cli.md` is unchanged by
 * it.
 *
 * [REVW.5.1] `--flavour` is NOT a mode row here — see
 * `CLI_MODES_FLAVOUR_APPLIES` below. w4_report.md's own motivating example
 * for widening every site to the union ("`--probe-ask --flavour=pcre2` is
 * accepted today") is FALSE (w5_report.md §2, measured): that combination
 * is refused today, by the probe-ask site's own applies-to check — every
 * mode+flavour pair outside the three flavour composes with already
 * refuses, so only WHICH check refuses differed, and `--flavour` carried
 * that difference alone. Carving it into its own relation is what lets
 * this table drop a fourteenth row without a behaviour change; the
 * remaining thirteen modes' four narrowed masks below are otherwise
 * UNCHANGED from wave 4 — `--probe-ask`/`--emit-ir` are the one pair among
 * them that is deliberately NOT mutually exclusive (comment at
 * `CLI_MODES_VS_PATTERN_QUERY`), so widening those masks to a literal
 * thirteen-mode union would flip that pair from accepted to refused
 * (measured live: `--probe-ask claim --emit-ir -- '\d'` answers the probe
 * and exits 0) — not built here.
 *
 * [PATFACTS] `--emit-facts` joins as a FOURTEENTH mode, and adds only
 * refusals: its own mask (`CLI_MODES_VS_EMIT_FACTS`) refuses every other
 * query, and its bit rides `CLI_MODES_VS_PATTERN_QUERY` so the blocks that
 * run before it refuse it rather than answering and ignoring it. No pair of
 * the thirteen changed acceptance.
 *
 * THE SUMMED-COUNT RELATION AT THE SEVEN-QUERY SITE IS NOT FOLDED IN, and
 * that is also ruled. "Is some OTHER mode active" and "is at most one of
 * these co-equal flags set" are two different relations over one set; one
 * mechanism per relation kind, so the count relation gets
 * `cli_modes_count` and keeps its own shape.
 *
 * [INLINE-C] stage 3 (review 2026-10-27-r1-ic2 F27) THE ENTRY CLASS is the
 * last column (inline_c.md §5.9): WRITES (the mode writes C: the invoker's
 * `--allow-code` is the grant), DESCRIBE (it parses code to describe the
 * pattern and writes none: every language is opened, whatever the grant),
 * TAKES (it takes no pattern: the grant changes nothing). The dispatcher
 * reads it (`cli_mode_class`) and so does tests/code's entry-point arm, so
 * a new mode states its class where it is declared. */
#define CLI_MODE_TABLE(X)                                                          \
    X(LIST_SYNTAX,      list_syntax,       INT, "--list-syntax",       TAKES)    \
    X(LIST_DEFINITIONS, list_definitions,  INT, "--list-definitions",  TAKES)    \
    X(LIST_VERBS,       list_verbs,        INT, "--list-verbs",        TAKES)    \
    X(LIST_FAMILIES,    list_families,     INT, "--list-families",     TAKES)    \
    X(LIST_AXES,        list_axes,         INT, "--list-axes",         TAKES)    \
    X(LIST_LIMITS,      list_limits,       INT, "--list-limits",       TAKES)    \
    X(LIST_CPU_TARGETS, list_cpu_targets,  INT, "--list-cpu-targets",  TAKES)    \
    X(LIST_SCHEMA,      list_schema,       INT, "--list-schema",       TAKES)    \
    X(EXPLAIN,          explain,           PTR, "--explain",           TAKES)    \
    X(COUNT_GROUPS,     count_groups,      INT, "--count-groups",      DESCRIBE)    \
    X(EMIT_IR,          emit_ir,           INT, "--emit-ir",           DESCRIBE)    \
    X(EMIT_FACTS,       emit_facts,        PTR, "--emit-facts",        DESCRIBE)    \
    X(PROBE_ASK,        probe_want,        PTR, "--probe-ask",         TAKES)    \
    X(LIST_SOURCE,      list_source,       PTR, "--list-source",       TAKES)    \
    X(LIST_CALLOUTS,    list_callouts,     PTR, "--list-callouts",     DESCRIBE)    \
    X(LIST_ANALYSES,    list_analyses,     INT, "--list-analyses",     TAKES)    \
    X(LIST_ANALYSIS,    list_analysis,     PTR, "--list-analysis",     TAKES)    \
    X(LIST_MEASUREMENTS, list_measurements, PTR, "--list-measurements", TAKES)    \
    X(FILES,            nfiles,            INT, "a file operand",      WRITES)

typedef enum {
#define CLI_MODE_ENUM_ROW(id, field, kind, spelling, class) CM_##id,
    CLI_MODE_TABLE(CLI_MODE_ENUM_ROW)
#undef CLI_MODE_ENUM_ROW
    CM_N
} CliModeId;

#define CMB(id) (1u << CM_##id)

/* The two field SHAPES a mode is stored in: a flag, and a value-bearing
 * option whose presence IS the mode. The table's `kind` column dispatches
 * here, so `cli_modes_active` has no per-mode line of its own. */
#define CLI_MODE_LIVE_INT(v) ((v) != 0)
#define CLI_MODE_LIVE_PTR(v) ((v) != NULL)

/* The bitmask of every pattern-query mode `st` has live, one bit per
 * CLI_MODE_TABLE row, dispatched through the row's own INT/PTR liveness test
 * -- so no mode gets its own hand-written line here. */
static unsigned cli_modes_active(const CliState *st)
{
    unsigned m = 0u;
#define CLI_MODE_TEST_ROW(id, field, kind, spelling, class) \
    if (CLI_MODE_LIVE_##kind(st->field)) m |= CMB(id);
    CLI_MODE_TABLE(CLI_MODE_TEST_ROW)
#undef CLI_MODE_TEST_ROW
    return m;
}

/* The FIRST active mode's own spelling, in table order — which is the order
 * the hand-written conditional ladder it replaces used. */
static const char *cli_mode_name(unsigned modes)
{
#define CLI_MODE_NAME_ROW(id, field, kind, spelling, class) \
    if (modes & CMB(id)) return spelling;
    CLI_MODE_TABLE(CLI_MODE_NAME_ROW)
#undef CLI_MODE_NAME_ROW
    return "";
}

/* The entry classes, the table's last column. */
typedef enum { CEC_TAKES, CEC_DESCRIBE, CEC_WRITES } CliEntryClass;

/* The class of the FIRST active mode in table order; WRITES when none is
 * active (a `--pattern` compile writes C). */
static CliEntryClass cli_mode_class(unsigned modes)
{
#define CLI_MODE_CLASS_ROW(id, field, kind, spelling, class) \
    if (modes & CMB(id)) return CEC_##class;
    CLI_MODE_TABLE(CLI_MODE_CLASS_ROW)
#undef CLI_MODE_CLASS_ROW
    return CEC_WRITES;
}

/* Popcount of `modes`. */
static int cli_modes_count(unsigned modes)
{
    int n = 0;
    for (; modes; modes >>= 1) n += (int)(modes & 1u);
    return n;
}

/* THE FOUR MEMBERSHIPS, each named for the site that owns it. Every one is
 * built from the one below it, so the nesting a reader had to infer by
 * comparing six `||` chains is now the definition itself. */

/* The seven registry queries plus `--explain`: they answer from the registry
 * and compile nothing, so they take no pattern and no -o. */
#define CLI_MODES_REGISTRY_QUERY                                          \
    (CMB(LIST_SYNTAX) | CMB(LIST_DEFINITIONS) | CMB(LIST_VERBS) |         \
     CMB(LIST_FAMILIES) | CMB(LIST_AXES) | CMB(LIST_LIMITS) |             \
     CMB(LIST_CPU_TARGETS) |                                              \
     CMB(LIST_SCHEMA) | CMB(EXPLAIN) | CMB(LIST_ANALYSES) |               \
     CMB(LIST_ANALYSIS) | CMB(LIST_MEASUREMENTS))

/* `--count-groups` refuses the registry queries and nothing else: it TAKES
 * a pattern, so it composes with the pattern-bearing modes below it. */
#define CLI_MODES_VS_COUNT_GROUPS CLI_MODES_REGISTRY_QUERY

/* `--probe-ask` and `--emit-ir` additionally refuse `--count-groups` — the
 * other pattern-bearing query — but not each other, which is block order
 * doing the work and is preserved exactly as it stands. */
#define CLI_MODES_VS_PATTERN_QUERY \
    (CLI_MODES_REGISTRY_QUERY | CMB(COUNT_GROUPS) | CMB(EMIT_FACTS) |    \
     CMB(LIST_CALLOUTS))

/* [PATFACTS] `--emit-facts` is a pattern-bearing query that composes with
 * NONE of the others — `--emit-ir` and `--probe-ask` included, unlike that
 * pair's own block-order arrangement — so it refuses the pattern-query set
 * (minus itself) plus both; not FILES, because it reads a `.rxt` file operand
 * (`--emit-facts FILE --target NAME`). `CLI_MODES_VS_PATTERN_QUERY` carries its bit so
 * the `--probe-ask`/`--emit-ir` blocks, which run first, refuse it too
 * rather than silently answering and ignoring it. */
#define CLI_MODES_VS_EMIT_FACTS                                           \
    ((CLI_MODES_VS_PATTERN_QUERY & ~CMB(EMIT_FACTS)) | CMB(EMIT_IR) |     \
     CMB(PROBE_ASK) | CMB(LIST_SOURCE))

/* `--list-source` READS a `.rxt` file: it refuses every query above plus the
 * other two pattern-bearing ones and compiling from a FILE OPERAND.
 * `--flavour` is deliberately absent — that site refuses it separately,
 * through the applies-to relation below, which is a different rule. */
#define CLI_MODES_VS_LIST_SOURCE                                          \
    (CLI_MODES_VS_PATTERN_QUERY | CMB(EMIT_IR) | CMB(PROBE_ASK) | CMB(FILES))

/* [REL-1.10] A FILE OPERAND COMPILES a `.rxt` file (D118 — the retired
 * `--source FILE`'s own mechanism, now the positional operand) and refuses
 * every query surface there is but one (`--emit-facts`, which compiles one
 * target; its own block). `--flavour` refuses against it too (checked
 * at that site directly, since [REVW.5.1] it is not a table mode any
 * `CMB()` can name), and this is the one site where that refusal is worded
 * like a MODE conflict ("does not compose with a query surface") rather
 * than through the applies-to relation's own sentence — preserved exactly,
 * D26. */
#define CLI_MODES_VS_FILES                                                \
    (CLI_MODES_VS_PATTERN_QUERY | CMB(EMIT_IR) | CMB(PROBE_ASK) |         \
     CMB(LIST_SOURCE))

/* [INLINE-C] stage 3 `--list-callouts FILE` READS and compiles a `.rxt`
 * file to describe its sites: it composes with no other mode. Its bit
 * rides `CLI_MODES_VS_PATTERN_QUERY`, so every mode refuses it too. */
#define CLI_MODES_VS_LIST_CALLOUTS                                        \
    (((1u << CM_N) - 1u) & ~CMB(LIST_CALLOUTS))

/* [REVW.5.1] `--flavour`'s OWN applies-to relation (item 1, w5r): the three
 * modes it composes with. Every other mode refuses it — each site keeps
 * the diagnostic wording it already had (D26: no wording change), so this
 * macro states the RULE those sites already independently enforced rather
 * than replacing their text. */
#define CLI_MODES_FLAVOUR_APPLIES \
    (CMB(LIST_SYNTAX) | CMB(LIST_DEFINITIONS) | CMB(EXPLAIN))

/* [MEMFN] RQ-1: replaces `*s` with a copy that lives to process exit. The
 * copies stay reachable from `kept`, so the leak tier does not report them. */
static char **kept;
static size_t nkept;
static int cli_keep_string(const char **s)
{
    char **nk = realloc(kept, (nkept + 1) * sizeof *kept);
    if (!nk) { perror("realloc"); return 1; }
    kept = nk;
    if (!(kept[nkept] = strdup(*s))) { perror("strdup"); return 1; }
    *s = kept[nkept++];
    return 0;
}

/* Everything past `opt` is zero — i.e. this invocation asked for compile
 * options and nothing else. The comparison is over the raw bytes of the
 * tail, which is well defined here because every `CliState` in this file is
 * `memset` to zero before a field is assigned, so padding is zero too. */
static int cli_extras_clean(const CliState *st)
{
    const unsigned char *p = (const unsigned char *)st + sizeof st->opt;
    size_t n = sizeof *st - sizeof st->opt;
    for (size_t i = 0; i < n; i++) if (p[i]) return 0;
    return 1;
}

/* Appends `dir` to st->libdirs, growing the realloc'd array (doubling from 4)
 * as needed; diagnoses and returns 1 on a failed realloc. [FINDINGS] B2: the
 * array is kept NULL-TERMINATED (one slot beyond `nlibdirs`), because it is
 * also `pcrec_options.analysis_dirs`, the library's S2 search list. */
static int libdir_push(CliState *st, const char *dir)
{
    if (st->nlibdirs + 1 >= st->libcap) {
        size_t cap = st->libcap ? st->libcap * 2 : 4;
        const char **v = realloc(st->libdirs, cap * sizeof *v);
        if (!v) { perror("realloc"); return 1; }
        st->libdirs = v;
        st->libcap = cap;
    }
    st->libdirs[st->nlibdirs++] = dir;
    st->libdirs[st->nlibdirs] = NULL;
    return 0;
}

/* [REVW.4] wave 4 (L2-L2-7, M3) — THE ENGINE VOCABULARY, in one place.
 * `--engine=`'s three-arm `strcmp` ladder, `engine_name`'s three-arm reverse
 * ladder and the `.rxt` `engine` row's own one-value test were three
 * independent spellings of one three-value set. They are one table; the
 * format's VM-ONLY restriction is now stated AS a restriction, applied after
 * the shared parse, rather than implemented as a second, narrower parser. */
static const struct { const char *name; int value; } ENGINE_NAMES[] = {
    { "auto", PCREC_ENGINE_AUTO },
    { "dfa",  PCREC_ENGINE_DFA  },
    { "vm",   PCREC_ENGINE_VM   },
};
#define N_ENGINE_NAMES (sizeof ENGINE_NAMES / sizeof ENGINE_NAMES[0])

/* Looks up `v` in ENGINE_NAMES (the one shared engine vocabulary -- see the
 * comment above), writing its value into `*out`; returns 1 for an unrecognised
 * name. */
static int engine_by_name(const char *v, int *out)
{
    for (size_t i = 0; i < N_ENGINE_NAMES; i++)
        if (!strcmp(v, ENGINE_NAMES[i].name)) { *out = ENGINE_NAMES[i].value; return 0; }
    return 1;
}

/* The engine name for value `e`, or "auto" for an unrecognised one. */
static const char *engine_name(int e)
{
    for (size_t i = 0; i < N_ENGINE_NAMES; i++)
        if (ENGINE_NAMES[i].value == e) return ENGINE_NAMES[i].name;
    return "auto";
}

/* [REVW.4] wave 4 (L2-L2-7) — ONE JOIN POLICY for every valid-value MENU a
 * diagnostic in this file prints. `pcrec_enc_names` (src/enc/enc.c) and
 * `pcrec_tune_names` (src/core/tune.c) each render their own registry's menu
 * because the registry is theirs; this is for the menus whose vocabulary is
 * the CLI's own. Its bounded-join policy is those two functions' exactly —
 * an ordered PREFIX rather than a gap, and the separator written under the
 * SAME bound as the name it follows, so a tight cap can never emit a
 * dangling ", " ([REVW.1] wave 1's L10-2).
 *
 * `last` is the connective before the final name (" or " today), because the
 * sentences these menus sit in read "must be auto, dfa or vm" and D26 forbids
 * re-wording a shipped diagnostic to suit a helper. */
static void cli_menu(const char *const *names, size_t n, const char *last,
                     char *buf, size_t cap)
{
    size_t k = 0;
    if (!cap) return;
    buf[0] = 0;
    for (size_t i = 0; i < n; i++) {
        const char *sep = (i == 0) ? "" : (i + 1 == n ? last : ", ");
        size_t ls = strlen(sep), ln = strlen(names[i]);
        if (k + ls + ln + 1 > cap) break;     /* an ordered PREFIX, never a gap */
        memcpy(buf + k, sep, ls); k += ls;
        memcpy(buf + k, names[i], ln); k += ln;
    }
    buf[k] = 0;
}

/* [REVW.4] wave 4 (L1-X10) — ONE bounded-integer VALUE parser for the five
 * `--flag=N` arms that each spelled `strtol`/`strtoll` plus the same
 * no-junk-and-in-range test for themselves.
 *
 * IT DELIBERATELY DOES NOT REJECT AN EMPTY VALUE OF ITS OWN ACCORD, and that
 * is measured rather than assumed: `strtol("")` returns 0 leaving `*end` at
 * the terminator, so today `--unroll=`, `--step-budget=` and
 * `--backtrack-frames=` are refused by their RANGE (0 is below every one of
 * their floors) while `--vm-entry-shape=` is ACCEPTED as rung 0, auto. An
 * emptiness test here would be a fourth behaviour change nobody asked for.
 *
 * The DIAGNOSTIC stays at each call site: every one of the five names its own
 * range and its own advice, and D26 forbids folding five shipped sentences
 * into one. What is shared is the RULE, which is what was repeated. */
static int cli_int_value(const char *s, long long lo, long long hi, long long *out)
{
    char *end = NULL;
    long long v = strtoll(s, &end, 10);
    if (!end || *end || v < lo || v > hi) return 1;
    *out = v;
    return 0;
}

/* [REVW.4] wave 4 (D111, L1-X9) — THE OPTIMIZATION-AXIS GRAMMAR, in one
 * loop over `src/core/axes.def`.
 *
 * Twenty-two `else if (!no_more_opts && !strcmp(a, "-fno-X")) opt.flags |=
 * PCREC_NO_X;` arms stood here, each one line of grammar under a paragraph of
 * prose, and their flag-text-to-bit pairing was one of the THREE hand-
 * maintained spellings of the axis table that two `awk` scrapers existed to
 * reconcile. The prose did not move far: every one of those paragraphs said
 * "this axis is deny-only / a force pair, and here is why — see
 * lib/pcrec.h", which is a fact about the AXIS and now lives on its row.
 *
 * Returns 1 when `a` was an axis spelling and the bit was set, 0 otherwise —
 * so the caller's chain reads as one arm and an unknown `-f...` still falls
 * through to the unknown-option diagnostic, unchanged. Order within the
 * chain is immaterial: every spelling here is an exact `strcmp` against a
 * distinct literal. */
static int cli_axis_apply(const char *a, uint64_t *flags)
{
#define PCREC_AXIS(dm, df, fm, ff, defst)                                 \
    if ((dm) && (df)[0] && !strcmp(a, (df))) { *flags |= (dm); return 1; } \
    if ((fm) && (ff)[0] && !strcmp(a, (ff))) { *flags |= (fm); return 1; }
#define PCREC_XAXIS(n, NAME, lever, defst)   /* internal keys: no public bit */
#include "core/axes.def"
    return 0;
}

/* [ENTRY-TABLE] E1 the part-layout controls' words, off
 * `src/core/part_layout.def` (the table every reader derives from). Each
 * looks `w[0..n)` up and returns its `lib/pcrec.h` value, or -1. */
static int cli_part_class(const char *w, size_t n)
{
#define PL_CLASS(v, tok, subj) if (strlen(tok) == n && !strncmp(w, tok, n)) return (v);
#include "core/part_layout.def"
    return -1;
}
static int cli_part_value(const char *w, size_t n)
{
#define PL_VALUE(v, tok, m) if (strlen(tok) == n && !strncmp(w, tok, n)) return (v);
#include "core/part_layout.def"
    return -1;
}
static int cli_part_rank(const char *w)
{
#define PL_RANK(v, tok, m) if (!strcmp(w, tok)) return (v);
#include "core/part_layout.def"
    return -1;
}

/* `--part-layout=CLASS:V[,CLASS:V...]` into `*word`, slot by slot, so a
 * later item for one class wins and a class not named is left as it was
 * (a config's raw `pcrec` line therefore sets only the classes it names).
 * Returns 0, or 1 after a diagnostic naming the bad item. */
static int cli_part_layout(const char *spec, uint32_t *word)
{
    const char *p = spec;
    if (!*p) {
        cli_err("--part-layout wants CLASS:V[,CLASS:V...] (got '')");
        return 1;
    }
    while (*p) {
        const char *end = strchr(p, ',');
        size_t n = end ? (size_t)(end - p) : strlen(p);
        const char *colon = memchr(p, ':', n);
        int cls = colon ? cli_part_class(p, (size_t)(colon - p)) : -1;
        int v = colon ? cli_part_value(colon + 1, n - (size_t)(colon - p) - 1) : -1;
        if (cls < 0 || v < 0) {
            cli_err("--part-layout: '%.*s' is not CLASS:V (CLASS prefilter, "
                    "compound, find or wrap; V auto, shared or inline)",
                    (int)n, p);
            return 1;
        }
        PCREC_PART_LAYOUT_SET(*word, cls, v);
        p += n;
        if (*p == ',') p++;
    }
    return 0;
}

/* A FILE OPERAND (D118): pushed onto `st->files`, growing it exactly as
 * `libdir_push` above grows `st->libdirs`. Its own function because
 * `cli_parse` reaches it from TWO places — after `--`, and as the option
 * chain's own fall-through — and duplicating the growth logic to save a
 * helper is how a rule ends up with two spellings. Collection only: N
 * operands are accepted here, and whether each one is an existing file (a
 * plain compile) or refused outright (a query mode takes none) is a
 * question for the caller once the invocation's MODE is known — see
 * main's dispatch. */
static int cli_operand(CliState *st, const char *a)
{
    if (st->nfiles == st->filecap) {
        size_t cap = st->filecap ? st->filecap * 2 : 4;
        const char **v = realloc(st->files, cap * sizeof *v);
        if (!v) { perror("realloc"); return 1; }
        st->files = v;
        st->filecap = cap;
    }
    st->files[st->nfiles++] = a;
    return 0;
}

/* [M4-SUBST] THE OPTIONS EACH COMPILE-LESS MODE ADMITS (subst_api.md §5¶1,
 * §10¶2): `--subst`/`--subst-file` and `--emit-support` refuse every other
 * option by its PRESENCE, whatever value it spells (`--engine=auto` is
 * refused like `--engine=vm`). A row ending in `=` admits that spelling's
 * `=VALUE` form. Read once per option token by `cli_parse`. */
static const struct { const char *tok; bool subst, support; } MODE_ADMITS[] = {
    { "-o",             true,  true  },
    { "--emit-support", false, true  },
    { "--subst",        true,  false },
    { "--subst-file",   true,  false },
    { "-p",             true,  false },
    { "-e",             true,  false },
    { "--encoding=",    true,  false },
    { "--features",     true,  false },
    { "--features=",    true,  false },
};

/* The first option token on the command line each compile-less mode does
 * not admit (MODE_ADMITS), or NULL. */
typedef struct { const char *subst, *support; } CliUnadmitted;

/* Records option token `a` in `*u` where a mode does not admit it. */
static void mode_admits_note(const char *a, CliUnadmitted *u)
{
    bool subst = false, support = false;
    for (size_t r = 0; r < sizeof MODE_ADMITS / sizeof MODE_ADMITS[0]; r++) {
        const char *t = MODE_ADMITS[r].tok;
        const size_t l = strlen(t);
        if (t[l - 1] == '=' ? !strncmp(a, t, l) : !strcmp(a, t)) {
            subst = MODE_ADMITS[r].subst;
            support = MODE_ADMITS[r].support;
            break;
        }
    }
    if (!subst && !u->subst) u->subst = a;
    if (!support && !u->support) u->support = a;
}

/* THE ONE OPTION PARSER (w1_impl §1.5). `argv`/`argc` exclude argv[0].
 * `where` names the surface for diagnostics — "command line", or a config
 * block — and changes nothing else: both callers get the same grammar, the
 * same values and the same refusals. `u` (NULL for a config block, which
 * no compile-less mode reads) collects the options the modes do not admit. */
/* [INLINE-C] 1b one numbered callout's declaration, `N<sep>ATTRS`, read by
 * the library's one shape reader (`pcrec_callout_decl_read`, which the `.rxt`
 * `callout` line's reader also calls); which attributes exist is the
 * compile's question. The echo of the value is escaped (`pcrec_sb_ctext`):
 * no control byte and no non-ASCII byte (a bidi control) reaches the terminal. 0, or 1 with a diagnostic. */
static int cli_callout_decl(const char *v, char sep, PcrecCalloutDecl *d)
{
    if (pcrec_callout_decl_read(v, sep, d)) return 0;
    StrBuf b = { 0 };
    pcrec_sb_echo(&b, v);
    cli_err("a callout declaration is N%sATTRS (N a number 0-255, ATTRS a "
            "comma-separated list such as consume,once; got %s)",
            sep == ':' ? ":" : " ", pcrec_sb_echoed(&b));
    pcrec_sb_free(&b);
    return 1;
}

/* [INLINE-C] stage 2 one `--code-header LANG:HDR` value into `*h`: HDR is
 * `"name"`, `<name>`, or a bare name the `"..."` form is written for
 * (cli.md §1.22). Diagnoses and returns 1 on a malformed value. The
 * strings are the argument's own bytes or a malloc'd quoted copy, owned
 * by `h` (freed with the CLI state). */
static int cli_code_header(const char *v, PcrecCodeHeader *h)
{
    const char *colon = strchr(v, ':');
    const char *why = "wants LANG:HEADER, e.g. c:octet.h or 'c:<stdint.h>'";
    /* An empty HEADER is the shape refusal, never an allocation failure
     * (review 2026-10-27-r1-ic2 F14: it printed "malloc: Success"). */
    if (colon && colon > v && colon[1]) {
        char *lang = strndup(v, (size_t)(colon - v));
        const char *hv = colon + 1;
        char *hdr = (*hv == '"' || *hv == '<') ? strdup(hv) : NULL;
        if (!hdr && *hv) {
            size_t n = strlen(hv);
            hdr = malloc(n + 3);
            if (hdr) { hdr[0] = '"'; memcpy(hdr + 1, hv, n); hdr[n + 1] = '"'; hdr[n + 2] = 0; }
        }
        if (!lang || !hdr) { free(lang); free(hdr); perror("malloc"); return 1; }
        why = pcrec_code_header_check(lang, hdr);
        if (!why) { h->lang = lang; h->header = hdr; return 0; }
        free(lang);
        free(hdr);
    }
    StrBuf b = { 0 };
    pcrec_sb_echo(&b, v);
    cli_err("--code-header: %s (got %s)", why, pcrec_sb_echoed(&b));
    pcrec_sb_free(&b);
    return 1;
}

/* Appends one `--code-header` value (either spelling) to the CLI state's
 * list, diagnosing a malformed one. Returns 0, or 1 having diagnosed. */
static int cli_push_code_header(CliState *st, const char *v)
{
    PcrecCodeHeader *hv = realloc(st->code_headers,
        (size_t)(st->ncode_headers + 1) * sizeof *hv);
    if (!hv) { perror("realloc"); return 1; }
    st->code_headers = hv;
    /* line/file are never set by --code-header: a realloc'd slot holds
     * whatever the heap did (the emitter strlen()s .file). */
    hv[st->ncode_headers] = (PcrecCodeHeader){ 0 };
    if (cli_code_header(v, &hv[st->ncode_headers]) != 0) return 1;
    st->ncode_headers++;
    return 0;
}

/* Refuses the unknown option `a` met in `where` (the usage text too on the
 * command line); returns 1. */
static int cli_unknown_option(const char *a, const char *where)
{
    cli_err("unknown option '%s' in the %s (use -- "
                    "before a pattern that starts with '-')",
            a, where);
    if (!strcmp(where, "command line")) usage(stderr);
    return 1;
}

static int cli_parse(int argc, char **argv, CliState *st, const char *where, CliUnadmitted *u)
{
    pcrec_options opt = st->opt;
    int no_more_opts = 0;
    for (int i = 0; i < argc; i++) {
        const char *a = argv[i];
        /* [LIM-2] N1: computed once per token so the dispatch below and its
         * body read the SAME match rather than re-scanning the table. */
        const int rom_idx = raise_only_match(a);
        /* [REVW.4] wave 4 (L11-F3) — THE `--` GUARD, WRITTEN ONCE.
         *
         * Every arm of the chain below used to re-type the same conjunct for
         * itself: 59 times before this wave, 37 after item 4 retired the axis
         * arms. The repetition was a named CORRECTNESS HAZARD, not a tidiness
         * one — a new arm written without the conjunct silently breaks `--`
         * for that one flag, and nothing structural reminded an author to add
         * it. Handling the after-`--` case HERE, once, with a `continue`,
         * makes the reminder structural instead: reaching the chain at all now
         * MEANS options are still live, so an arm cannot forget a guard it
         * does not have.
         *
         * The chain's own fall-through still reaches the operand, for an
         * argument that is neither an option nor after `--`. */
        if (no_more_opts) {
            if (cli_operand(st, a) != 0) return 1;
            continue;
        }
        if (u && a[0] == '-' && a[1] && strcmp(a, "--") != 0) mode_admits_note(a, u);
        if (!strcmp(a, "--")) no_more_opts = 1;
        /* `-h` sets a FLAG rather than printing and exiting, because this
         * function has a second caller: a `config` block's `pcrec -h` must
         * not print usage and exit 0 in the middle of a compile. The flag
         * lives in the tail of `CliState`, so `cli_extras_clean` refuses it
         * there with no clause of its own. */
        else if ((!strcmp(a, "-h") || !strcmp(a, "--help")))
            st->want_help = 1;
        /* [REL-1.4] `--version` -- parsed identically to `-h`/`--help` just
         * above, for the same reason (the second caller, `config` blocks). */
        else if (!strcmp(a, "--version"))
            st->want_version = 1;
        else if (!strcmp(a, "--emit-main")) opt.flags |= PCREC_EMIT_MAIN;
        else if (!strcmp(a, "-i")) opt.flags |= PCREC_CASELESS;
        /* [UCP] a SEMANTIC axis (D130 Q1), `(*UCP)`'s CLI spelling. */
        else if (!strcmp(a, "--ucp")) opt.flags |= PCREC_UCP;
        /* [PF-DROP] (D135) a size-cap POLICY, not a `-f` axis: it selects
         * no shape (lib/pcrec.h at the bit). */
        else if (!strncmp(a, "--size-cap=", 11)) {
            if (!strcmp(a + 11, "refuse")) opt.flags |= PCREC_SIZE_CAP_REFUSE;
            else if (!strcmp(a + 11, "degrade")) opt.flags &= ~PCREC_SIZE_CAP_REFUSE;
            else {
                cli_err("--size-cap must be refuse or degrade (got '%s')", a + 11);
                return 1;
            }
        }
        /* [M4.5b] the generation axes engine_m4.md §4.6/§5.3/§5.6 name.
         * `--engine=` takes its value with `=` rather than as a separate
         * argument because it is a MODE, not a file or a name — and the
         * separate-argument forms above (-o/-p/-e) all take one. */
        else if (!strcmp(a, "--no-captures"))
            opt.flags |= PCREC_NO_CAPTURES;
        else if (!strcmp(a, "--trace"))
            opt.flags |= PCREC_TRACE;
        else if (!strcmp(a, "--emit-ir")) st->emit_ir = 1;
        /* [PATFACTS] a MODE with an optional `=value`, `--engine=`'s shape:
         * the value is a comma-separated encoding list, validated where it is
         * used so the diagnostic names the one bad name. */
        else if (!strcmp(a, "--emit-facts")) st->emit_facts = "";
        else if (!strncmp(a, "--emit-facts=", 13)) st->emit_facts = a + 13;
        else if (!strcmp(a, "--pattern-esc"))
            st->pattern_esc = 1;
        /* [REL-1.10] `--pattern 'X'` (D118 item 2): THE LITERAL PATTERN,
         * long form only (`-e` is encoding, `-p` is prefix). A positional
         * operand is a FILE now, never a pattern, so this is the one way
         * to give pcrec a pattern text directly. */
        else if (!strcmp(a, "--pattern")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            if (st->pattern) {
                cli_err("exactly one --pattern expected");
                return 1;
            }
            st->pattern = argv[++i];
        }
        /* [M4-SUBST] a template, not a pattern: its own compile mode. */
        else if (!strcmp(a, "--subst") || !strcmp(a, "--subst-file")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            if (st->subst || st->subst_file) {
                cli_err("exactly one --subst or --subst-file expected");
                return 1;
            }
            if (a[7] == '-') st->subst_file = argv[++i];
            else st->subst = argv[++i];
        }
        else if (!strcmp(a, "--emit-support")) st->emit_support = 1;
        else if (!strcmp(a, "--fno-step-budget"))
            opt.step_budget = PCREC_STEP_BUDGET_NONE;
        /* [REVW.4] wave 4 (D111): THE TWENTY-TWO AXIS SPELLINGS, one arm.
         * `cli_axis_apply` walks `src/core/axes.def`, the one home of each
         * axis's bit, its `-fno-X` / `-fX` spellings and its default
         * polarity. An unknown `-f...` returns 0 here and falls through to
         * the unknown-option diagnostic below exactly as it always did. */
        /* [XARCH-DEV] P1 THE ONE SIMD/CPU FLAG, gcc `-f` semantics: the last
         * of `-fmemfn-simd[=LIST]` and `-fno-memfn-simd` wins, and the list
         * belongs to the `-fmemfn-simd` that carried it, so a CPU list can
         * never sit beside SIMD off. The tokens are the kit's: parsed HERE,
         * at option parse, and refused with the kit's text. */
        else if (!strcmp(a, "-fmemfn-simd") || !strncmp(a, "-fmemfn-simd=", 13)) {
            char terr[256];
            opt.flags = pcrec_flags_without(opt.flags, PCREC_NO_MEMFN_SIMD) |
                        PCREC_FORCE_MEMFN_SIMD;
            opt.memfn_simd = a[12] == '=' ? a + 13 : NULL;
            if (pcrec_memfn_simd_check(opt.flags, opt.memfn_simd, terr,
                                       sizeof terr) != 0)
                return cli_err("%s", terr);
        }
        else if (!strcmp(a, "-fno-memfn-simd")) {
            opt.flags = pcrec_flags_without(opt.flags, PCREC_FORCE_MEMFN_SIMD) |
                        PCREC_NO_MEMFN_SIMD;
            opt.memfn_simd = NULL;
        }
        else if (cli_axis_apply(a, &opt.flags)) { }
        /* [UTF-VALID] the contract axis's RESERVED second value
         * (docs/design/utf_valid_design.md §2.2, ruled D133: recorded, not
         * built). Refused by name rather than as an unknown option: the
         * spelling is taken, and a caller who writes it is told what it would
         * mean and why it is not here. It has no bit, so it has no axes.def
         * row. */
        else if (!strcmp(a, "-futf-check=extent")) {
            cli_err("-futf-check=extent is reserved and not built: the "
                    "'check as you move forward' contract "
                    "(docs/design/utf_valid_design.md section 2.2) waits for "
                    "a measured need; -futf-check is the whole-subject check");
            return 1;
        }
        /* [ENG-BREP] K, the counter rung's value parameter. One per artifact,
         * never per quantifier (D47 ADDENDUM). */
        else if (!strncmp(a, "--unroll=", 9)) {
            long long v;
            if (cli_int_value(a + 9, 1, 4096, &v) != 0) {
                cli_err("--unroll wants an integer in %d..%d "
                                "(got '%s')", 1, 4096, a + 9);
                return 1;
            }
            opt.unroll_k = (int)v;
        }
        /* [CC-DIFF] STEP 2 `--vm-entry-shape=N` — the VM entry chain's rung,
         * an ORDINAL in the dial's own direction (1 min size .. 4 max speed),
         * `--unroll=`'s value-parameter shape rather than a `-f` bit. 0 is
         * AUTO, the default, where the size term decides; naming it
         * explicitly is legal and means the same thing. A rung this artifact
         * cannot legally take is a SELECTION OUTCOME, not a refusal — see
         * lib/pcrec.h's `vm_entry_shape` and docs/spec/tuning.md §2.21. */
        else if (!strncmp(a, "--vm-entry-shape=", 17)) {
            long long v;
            if (cli_int_value(a + 17, 0, PCREC_VM_ENTRY_INLINE, &v) != 0) {
                /* [REVW.4] wave 4: the RUNG MENU is rendered from
                 * `src/core/tune.c`'s own name table, which `src/gen/
                 * emit_vm.c`'s `<PREFIX>_VM_ENTRY_SHAPE` stamp also reads —
                 * it was hand-typed here, a THIRD spelling of five words. */
                char rungs[128];
                pcrec_vm_entry_shape_names(rungs, sizeof rungs);
                cli_err("--vm-entry-shape wants an integer in "
                                "0..%d (%s; got '%s')",
                        PCREC_VM_ENTRY_INLINE, rungs, a + 17);
                return 1;
            }
            opt.vm_entry_shape = (int)v;
        }
        /* [COVER-CAP] stage 2 `--window-search-width=N`: the widest fixed
         * width the window search reports (lib/pcrec.h's
         * `window_search_width`; docs/spec/tuning.md §2.56). Settable both
         * ways; out of range is refused, never clamped. */
        else if (!strncmp(a, "--window-search-width=", 22)) {
            long long v;
            if (cli_int_value(a + 22, 1, PCREC_ANCHORED_MAX_STATES - 1, &v) != 0) {
                cli_err("--window-search-width wants an integer in %d..%d "
                                "(got '%s')", 1, PCREC_ANCHORED_MAX_STATES - 1, a + 22);
                return 1;
            }
            opt.window_search_width = (int)v;
        }
        /* [OPT-DIAL] `--tune=N` — the speed-vs-size dial, an ORDINAL in
         * -2..+2 with five mnemonic aliases accepted on equal terms
         * (`src/core/tune.c` owns both spellings, so the CLI cannot drift
         * from the stamp). `--vm-entry-shape=`'s value-parameter shape.
         *
         * THE `=` FORM IS REQUIRED FOR A NEGATIVE VALUE, and the separated
         * form is REFUSED BY NAME rather than accepted by look-ahead:
         * `--tune -2` is two tokens whose second begins with `-`, which
         * every argv parser in this CLI would have to special-case, and a
         * look-ahead that guessed would make `--tune -o out.c` mean
         * something nobody typed. The diagnostic names the `=` spelling.
         *
         * OUT OF RANGE IS AN ERROR, NEVER A CLAMP. A clamp would let a
         * caller believe they had asked for something the artifact does not
         * have, and `<PREFIX>_TUNE` exists precisely so an artifact says how
         * it was built. */
        else if (!strncmp(a, "--tune=", 7)) {
            int v = 0;
            if (pcrec_tune_parse(a + 7, &v) != 0) {
                /* [REVW.4] wave 4 (L2-L2-7): the menu is RENDERED from
                 * `src/core/tune.c`'s own alias table, which D103 makes the
                 * dial's one home — it was hand-typed here, a second
                 * spelling that a sixth position would have left stale. */
                char menu[128];
                pcrec_tune_names(menu, sizeof menu);
                cli_err("--tune wants -2..2 or one of %s (got '%s')",
                        menu, a + 7);
                return 1;
            }
            opt.tune = v;
        }
        else if (!strcmp(a, "--tune")) {
            cli_err("--tune takes its value with '=' "
                    "(--tune=-2, --tune=min-size)");
            return 1;
        }
        /* [ENTRY-TABLE] E1 the three part-layout controls, valued `--X=y`
         * parameters like `--vm-entry-shape=` (they consume no flag bit).
         * Every word comes off `src/core/part_layout.def`. A later value for
         * the same control (or class) wins; an unknown word is refused by
         * name. docs/spec/tuning.md §2.51-§2.53. */
        else if (!strncmp(a, "--part-layout=", 14)) {
            if (cli_part_layout(a + 14, &opt.part_layout) != 0) return 1;
        }
        else if (!strncmp(a, "--part-inline-rank=", 19)) {
            int v = cli_part_rank(a + 19);
            if (v < 0) {
                cli_err("--part-inline-rank wants none, R3, R2, R1, R0 or "
                        "measured (got '%s')", a + 19);
                return 1;
            }
            opt.part_inline_rank = v;
        }
        else if (!strncmp(a, "--part-residual=", 16)) {
            int v = cli_part_value(a + 16, strlen(a + 16));
            if (v < 0) {
                cli_err("--part-residual wants auto, shared or inline "
                        "(got '%s')", a + 16);
                return 1;
            }
            opt.part_residual = v;
        }
        /* [M5-SEAM] (D58) `--encoding=` is the long spelling of `-e`, in the
         * `=value` MODE form `--engine=` already uses (the separate-argument
         * forms are for files and names). Both spellings reach the same
         * lookup, so they cannot drift. */
        else if (!strncmp(a, "--encoding=", 11)) {
            if (set_encoding(&opt, a + 11) != 0) return 1;
        }
        /* [MEMFN] RQ-1 the kit's option string, carried OPAQUE: validated by
         * the kit inside the compile (pcrec_compile), never parsed here. A
         * later flag wins (any value option's argv rule). */
        else if (!strncmp(a, "--memfn=", 8)) opt.memfn = a + 8;
#ifdef PCREC_HARNESS
        /* [CHECKERS] U2e-2 R3 (checkers.md (h)): every test-only lever,
           matched against src/core/harness_levers.def's rows by
           `harness_lever_arg` (one X-macro-unrolled test per row, first
           match wins; bit rows are bit-fields, so there is no offsetof
           table to loop over) */
        else if (!strncmp(a, "--harness=", 10)) {
            const int hl = harness_lever_arg(a + 10, &st->harness);
            if (hl < 0) return cli_unknown_option(a, where);
            if (hl) return 1;
        }
#endif
        else if (!strncmp(a, "--engine=", 9)) {
            const char *v = a + 9;
            int want;
            if (engine_by_name(v, &want) != 0) {
                /* [REVW.4] wave 4: the menu is the TABLE's, rendered with
                 * this file's one join policy, so a fourth engine name would
                 * appear here without an edit. */
                const char *names[N_ENGINE_NAMES];
                char menu[64];
                for (size_t k = 0; k < N_ENGINE_NAMES; k++) names[k] = ENGINE_NAMES[k].name;
                cli_menu(names, N_ENGINE_NAMES, " or ", menu, sizeof menu);
                cli_err("--engine must be %s (got '%s')", menu, v);
                return 1;
            }
            opt.engine = want;
        }
        else if (!strncmp(a, "--step-budget=", 14)) {
            long long v;
            if (cli_int_value(a + 14, 1, LLONG_MAX, &v) != 0) {
                cli_err("--step-budget wants a positive integer "
                                "(use --fno-step-budget for no counter)");
                return 1;
            }
            opt.step_budget = v;
        }
        /* [ENG-BREP counter-K] The value knob for the THIRD bound. There is
         * deliberately no `--fno-work-budget`: v1 rides ONE existence gate, so
         * `--fno-step-budget` above suppresses both counters (D49). */
        else if (!strncmp(a, "--work-budget=", 14)) {
            long long v;
            if (cli_int_value(a + 14, 1, LLONG_MAX, &v) != 0) {
                cli_err("--work-budget wants a positive integer "
                                "(use --fno-step-budget for no counters)");
                return 1;
            }
            opt.work_budget = v;
        }
        /* [ART-SIZE] The two emitted-size caps' RAISE-ONLY overrides (D84
         * ruling 1). Rejecting a value BELOW the built-in default is the
         * point, not a convenience: raise-only means these can never be used
         * to MANUFACTURE a refusal on someone else's build. For a real build
         * the override belongs in the pattern-source file's `config` block
         * (D84 addendum 3); this flag is for one-off compiles and the
         * harness. */
        else if (rom_idx >= 0) {
            const RaiseOnlyLimit *r = &raise_only_limits[rom_idx];
            uint64_t *slot = (uint64_t *)((char *)&opt + r->offset);
            if (parse_raise_only(a + strlen(r->flag) + 1, r->flag, r->floor,
                                 slot) != 0) return 1;
        }
        /* [OPT-4] THE ADVISORY WARNING, and it is deliberately NOT
         * `parse_raise_only`. The two caps above are raise-only so no caller
         * can manufacture someone else's refusal; a warning has no such
         * authority — the build succeeds either way — so LOWERING it is the
         * whole point for a project that wants earlier notice, and 0 turns it
         * off. Accepting any value is the correct policy here precisely
         * because this option cannot fail a build. */
        else if (!strncmp(a, "--warn-emit-bytes=", 18)) {
            char *end = NULL;
            unsigned long long v = strtoull(a + 18, &end, 10);
            if (!end || *end || a[18] == '\0') {
                cli_err("--warn-emit-bytes wants a "
                                "non-negative integer (0 disables the "
                                "warning)");
                return 1;
            }
            opt.warn_emit_bytes = (uint64_t)v;
        }
        else if (!strncmp(a, "--backtrack-frames=", 19)) {
            long long v;
            if (cli_int_value(a + 19, 1, 1000000, &v) != 0) {
                cli_err("--backtrack-frames wants a positive "
                                "integer (the array is a LOCAL of the search "
                                "entry, so this is stack)");
                return 1;
            }
            opt.frame_capacity = (int)v;
        }
        else if (!strcmp(a, "--list-syntax")) st->list_syntax = 1;
        else if (!strcmp(a, "--list-definitions")) st->list_definitions = 1;
        else if (!strcmp(a, "--list-verbs"))  st->list_verbs = 1;
        else if (!strcmp(a, "--list-families")) st->list_families = 1;
        else if (!strcmp(a, "--list-axes"))   st->list_axes = 1;
        else if (!strcmp(a, "--list-limits")) st->list_limits = 1;
        else if (!strcmp(a, "--list-cpu-targets")) st->list_cpu_targets = 1;
        else if (!strcmp(a, "--list-schema")) st->list_schema = 1;
        else if (!strcmp(a, "--count-groups")) st->count_groups = 1;
        /* [FINDINGS] B2 `--analysis NAME` (or `=NAME`): the bundle a compile
         * reads its rates from, FILL-ONLY against a target's config (D123-8
         * item 2; `apply_target`). It sets a `pcrec_options` field, so a
         * config's `pcrec` line could reach it — which the `.rxt` reader
         * refuses by name before this parser ever sees that line. The name
         * grammar is the knowledge module's one rule, under the analysis
         * row's `flag_classify` (name-only; src/core/ksrc.c). */
        else if (!strcmp(a, "--analysis") || !strncmp(a, "--analysis=", 11)) {
            const char *v;
            if (a[10] == '=') v = a + 11;
            else if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            } else v = argv[++i];
            if (pcrec_ks_classify(pcrec_ks_analysis.flag_classify, v) !=
                KS_REQ_NAME) {
                cli_err("--analysis '%s': analysis names are LOWERCASE — a "
                        "letter a-z, then a-z, 0-9, '_' or '-'", v);
                return 1;
            }
            opt.analysis = v;
        }
        /* [MEASURE-SET] M0 `--measures NAME|NAME@REV|FILE` (or `=`): the
         * measurement set a compile reads (docs/spec/measures.md §5),
         * FILL-ONLY against a target's `measures` config line like
         * `--analysis`. Any non-empty value is a NAME or a FILE by spelling
         * (the row's `name-else-file`); the library resolves and refuses. */
        else if (!strcmp(a, "--measures") || !strncmp(a, "--measures=", 11)) {
            const char *v;
            if (a[10] == '=') v = a + 11;
            else if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            } else v = argv[++i];
            if (!*v) {
                cli_err("missing value for --measures");
                return 1;
            }
            opt.measures = v;
        }
        else if (!strcmp(a, "--list-measurements")) st->list_measurements = "";
        else if (!strncmp(a, "--list-measurements=", 20)) {
            if (!a[20]) {
                cli_err("missing value for --list-measurements=");
                return 1;
            }
            st->list_measurements = a + 20;
        }
        else if (!strcmp(a, "--list-analyses")) st->list_analyses = 1;
        else if (!strcmp(a, "--view") || !strncmp(a, "--view=", 7)) {
            if (a[6] == '=') st->list_view = a + 7;
            else if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            } else st->list_view = argv[++i];
        }
        else if (!strcmp(a, "--list-analysis")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->list_analysis = argv[++i];
        }
        /* [DD-13b.W1.1] `--list-source FILE` — the `.rxt` SOURCE dump.
         * Takes its file as the option's VALUE, like --explain and
         * --probe-ask take theirs, rather than as the bare positional
         * argument: that slot is the PATTERN's, and a query that quietly
         * reinterpreted it would make `pcrec --list-source 'a(b|c)'` read
         * a file named after a regex. */
        else if (!strcmp(a, "--list-source")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->list_source = argv[++i];
        }
        /* [INLINE-C] stage 3 `--list-callouts FILE` (cli.md §2.15), its
         * file the option's value as `--list-source`'s is. */
        else if (!strcmp(a, "--list-callouts")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->list_callouts = argv[++i];
        }
        /* [INLINE-C] stage 3 `--include-block FRAGMENT:LINE` (§1.23). */
        else if (!strcmp(a, "--include-block")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->include_block = argv[++i];
        }
        /* [REL-1.10] `--probe-ask WANT CONSTRUCT` (D118 addendum item i):
         * CONSTRUCT is the flag's OWN second argument now, consumed here
         * exactly like `--explain`'s SYNTAX just below rather than through
         * the operand slot — it is a syntax fragment, not a pattern and
         * not a file. */
        else if (!strcmp(a, "--probe-ask")) {
            if (i + 2 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->probe_want = argv[++i];
            st->probe_construct = argv[++i];
        }
        else if (!strcmp(a, "--features")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->features = argv[++i];
        }
        else if (!strcmp(a, "--callout")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            PcrecCalloutDecl *v = realloc(st->callouts, (size_t)(st->ncallouts + 1)
                                                        * sizeof *v);
            if (!v) { perror("realloc"); return 1; }
            st->callouts = v;
            if (cli_callout_decl(argv[++i], ':', &v[st->ncallouts]) != 0)
                return 1;
            st->ncallouts++;
        }
        /* [INLINE-C] stage 2 the code grant and the code headers, both
         * spellings; a later `--allow-code` wins, as `--features` does. */
        else if (!strcmp(a, "--allow-code")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->allow_code = argv[++i];
        }
        else if (!strcmp(a, "--code-header")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            if (cli_push_code_header(st, argv[++i]) != 0) return 1;
        }
        else if (!strncmp(a, "--allow-code=", 13)) st->allow_code = a + 13;
        else if (!strncmp(a, "--code-header=", 14)) {
            if (cli_push_code_header(st, a + 14) != 0) return 1;
        }
        /* `--features=LIST`, the `=value` spelling `--engine=`/`--encoding=`
         * also take; a later spelling wins either way. */
        else if (!strncmp(a, "--features=", 11)) st->features = a + 11;
        else if (!strcmp(a, "--explain") || !strcmp(a, "--flavour")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            const char *v = argv[++i];
            if (a[2] == 'e') st->explain = v; else st->flavour = v;
        }
        else if (!strcmp(a, "-o") || !strcmp(a, "-p") || !strcmp(a, "-e")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            const char *v = argv[++i];
            if (a[1] == 'o') st->outpath = v;
            else if (a[1] == 'p') { opt.prefix = v; st->saw_prefix = 1; }
            else if (set_encoding(&opt, v) != 0) return 1;
        }
        /* [DD-13b.W1.2][REL-1.10] `--target`/`--lib-path`: the `.rxt`
         * SOURCE SURFACE's remaining two flags (S11) — `--source` itself is
         * RETIRED (D118): the positional FILE OPERAND is the mechanism now,
         * collected by `cli_operand` above. Both take their value as a
         * separate argument, like -o/-p/-e and unlike the `=value` MODE
         * flags: a name and a directory are exactly what that spelling is
         * for. */
        else if (!strcmp(a, "--target")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            st->target = argv[++i];
        }
        /* REPEATABLE, and order is the search order — the one flag in this
         * CLI that accumulates rather than replacing. A single-valued
         * --lib-path would make two libraries an either/or. [REL-1.10] `-I
         * DIR` is the short spelling (D118 item 3): one mechanism, two
         * spellings, gcc's own long options are the precedent. */
        else if (!strcmp(a, "--lib-path") || !strcmp(a, "-I")) {
            if (i + 1 >= argc) {
                cli_err("missing value for %s", a);
                return 1;
            }
            if (libdir_push(st, argv[++i]) != 0) return 1;
        }
        else if (a[0] == '-' && a[1]) return cli_unknown_option(a, where);
        else if (cli_operand(st, a) != 0) return 1;
    }
    st->opt = opt;
    return 0;
}

/* ------------- [DD-13b.W1.2] compiling from a `.rxt` SOURCE ------------- */

/* Splits a `config` block's `pcrec <raw>` text into an argv on whitespace.
 * DELIBERATELY NOT A SHELL: there is no quoting, no escaping and no
 * variable expansion, because no flag in this CLI's surface takes a value
 * containing a space and inventing a quoting language for a case that does
 * not exist is a grammar somebody would then have to keep. The returned
 * vector and its one backing buffer are freed together by the caller. */
static int raw_split(const char *raw, char ***vout, int *nout, char **bufout)
{
    size_t len = strlen(raw);
    char *buf = malloc(len + 1);
    if (!buf) { perror("malloc"); return 1; }
    memcpy(buf, raw, len + 1);

    int cap = 8, n = 0;
    char **v = malloc((size_t)cap * sizeof *v);
    if (!v) { perror("malloc"); free(buf); return 1; }

    char *p = buf;
    while (*p) {
        while (*p == ' ' || *p == '\t') p++;
        if (!*p) break;
        if (n == cap) {
            cap *= 2;
            char **nv = realloc(v, (size_t)cap * sizeof *nv);
            if (!nv) { perror("realloc"); free(v); free(buf); return 1; }
            v = nv;
        }
        v[n++] = p;
        while (*p && *p != ' ' && *p != '\t') p++;
        if (*p) *p++ = '\0';
    }
    *vout = v; *nout = n; *bufout = buf;
    return 0;
}

/* [M4.5b] `pcrec_options.engine`'s three values, for a diagnostic only —
 * `PCREC_ENGINE_AUTO` is the only `enum` member (`lib/pcrec.h`'s [ABI-NS]
 * comment explains why DFA/VM are `#define`s instead), so this is the one
 * place that needs all three spellings back as text. */


/* The target's composed settings, ON TOP OF the command line's options.
 *
 * THE FILE WINS, and the precedent is in the tree rather than invented
 * here: `tests/harness/run.sh` appends `RXTFLAGS` LAST to its flag array
 * "so a directive on the same axis wins". A `.rxt` source states the build
 * its patterns are meant to have, and that build should not change with the
 * invocation that happened to trigger it; a command-line flag is the BASE a
 * file has not spoken about.
 *
 * WITHIN a target, `pcrec <raw>` is applied FIRST and the typed directives
 * on top. The typed spellings are the format's own named axes and are the
 * only ones a pattern BLOCK can write, so they are the more specific of the
 * two; `pcrec` is the general escape hatch, which is what makes it the
 * base rather than the override.
 *
 * **`engine` IS THE ONE NAMED EXCEPTION** (Frank's ruling, w235 finding 2,
 * 2026-09-15): an EXPLICIT `--engine=` on the actual command line wins over
 * a target's `engine vm` row rather than being silently discarded by it, and
 * a conflict is reported (stderr, non-fatal) naming both sources and both
 * values. "Explicit" is exactly `ts.opt.engine != PCREC_ENGINE_AUTO` at the
 * point this function reaches the `engine` row: the only two writers of that
 * field are this exact `--engine=` flag (parsed identically whether it came
 * from the real argv or from a `config` block's own `pcrec <raw>` line,
 * reparsed above through the SAME `cli_parse`) and the `engine` row below —
 * so a non-AUTO value here can only mean an explicit flag was typed, never
 * an inferred default. `--engine=auto` typed explicitly is INDISTINGUISHABLE
 * from no flag at all (both leave the field at its zero default) and this
 * function does not try to tell them apart — AUTO is what "the CLI is
 * silent" already means, so the two cases want the identical outcome
 * (the file's `engine` row applies) regardless of which one actually
 * happened. */
static int apply_target(const CliState *cli, const RxtTarget *t,
                        const char *src_path, pcrec_options *out)
{
    CliState ts;
    memset(&ts, 0, sizeof ts);
    ts.opt = cli->opt;
    ts.opt.prefix = t->prefix;
    ts.opt.name = t->name;

    if (t->pcrec_raw) {
        char **v = NULL, *buf = NULL;
        int n = 0;
        if (raw_split(t->pcrec_raw, &v, &n, &buf) != 0) return 1;
        /* 24 literal bytes + a prefix capped by the RXT_TARGET_PREFIX_MAX
         * row (docs/spec/limits.md §3.5) + a quote + NUL = 153 worst case,
         * so this cannot truncate — stated because `-Wformat-truncation`
         * has bitten this tree once (src/parse/rxt_source.c's rxt_fail).
         * The row's name is kept on ONE line: the [LIM-1] bare-numeric
         * guard reads tokens, and a wrapped name reads as a bare limit. */
        char where[160];
        snprintf(where, sizeof where, "`pcrec` line of target '%s'", t->prefix);
        int rc = cli_parse(n, v, &ts, where, NULL);
        /* [MEMFN] RQ-1 `--memfn=` carries a POINTER into the split tokens,
         * which die just below: a value the raw line set (it differs from
         * the CLI's own) is kept for the process's life first. */
        if (rc == 0 && ts.opt.memfn && ts.opt.memfn != cli->opt.memfn &&
            cli_keep_string(&ts.opt.memfn) != 0) rc = 1;
        /* [XARCH-DEV] P1 `-fmemfn-simd=LIST` points into the same tokens. */
        if (rc == 0 && ts.opt.memfn_simd &&
            ts.opt.memfn_simd != cli->opt.memfn_simd &&
            cli_keep_string(&ts.opt.memfn_simd) != 0) rc = 1;
        free(v); free(buf);
        if (rc != 0) { free(ts.libdirs); free(ts.callouts); return 1; }
        /* THE CONTAINMENT, and it is one test rather than a list. A config
         * block sets COMPILE OPTIONS; anything else it could have set — an
         * output path, a pattern, a query mode, another source file, `-h`,
         * or `-p`, which would silently overrule the target's own prefix —
         * is refused here, and a flag added to this CLI tomorrow is covered
         * without an edit because the check is over the whole tail of the
         * struct rather than over a list of names.
         *
         * SHORTENED (msgtrim, 2026-09-10): this refusal joins `.rxt` source
         * resolution's 256-byte-buffer messages on `tests/rxtsource/
         * run_rxtsource_tests.sh`'s truncation CLASS check even though it
         * has no fixed-size buffer of its own — `src_path` grows with
         * `TMPDIR` exactly as `rxt_fail`'s path prefix does, so the same
         * "shorten the prose, keep the path and the raw line" rule applies. */
        if (!cli_extras_clean(&ts)) {
            free(ts.libdirs);   /* a config that reached for --lib-path */
            free(ts.callouts);  /* ...or for --callout */
            for (int i = 0; i < ts.ncode_headers; i++) {
                free((char *)ts.code_headers[i].lang);
                free((char *)ts.code_headers[i].header);
            }
            free(ts.code_headers);   /* ...or for --code-header */
            cli_err("%s:%zu: `pcrec` line: compile options only, "
                    "not output/pattern/prefix/query/source: '%s'",
                    src_path, t->line, t->pcrec_raw);
            return 1;
        }
        /* [K86] A raw `--engine=` is the SAME axis as the typed `engine`
         * row, so the explicit CLI value wins over it, reported, whatever
         * the spelling (option_sets.md R2). The reparse above started from
         * the CLI's options and let the raw line overwrite them; restore the
         * CLI's choice here. A typed `engine` row, if present, reports its
         * own conflict below against the restored value, so this reports
         * only when no typed row will. */
        if (cli->opt.engine != PCREC_ENGINE_AUTO &&
            ts.opt.engine != cli->opt.engine) {
            if (ts.opt.engine != PCREC_ENGINE_AUTO && !t->engine)
                cli_err("%s:%zu: target '%s': CLI --engine=%s and this "
                        "file's `pcrec` line --engine=%s disagree; using "
                        "the CLI's explicit choice",
                        src_path, t->line, t->prefix,
                        engine_name(cli->opt.engine),
                        engine_name(ts.opt.engine));
            ts.opt.engine = cli->opt.engine;
        }
    }

    /* [DD-13b.W1.3] ONE HOME for the letter -> bit mapping
     * (`src/parse/rxt_source.c`), because a DEFINITION's own `flags` are
     * read there too and a letter added to one loop and not the other would
     * make a library mean one thing built as a target and another bound into
     * a caller. */
    {
        unsigned long long f = 0;
        char bad = 0;
        if (pcrec_rxt_flags_from_letters(t->flags, &f, &bad) != 0) {
            cli_err("%s:%zu: unknown flag letter '%c' in "
                    "`flags %s`", src_path, t->block_line, bad,
                    t->flags);
            return 1;
        }
        ts.opt.flags |= f;
    }
    if (t->encoding && set_encoding(&ts.opt, t->encoding) != 0) {
        cli_err("%s:%zu: in `encoding %s`",
                src_path, t->block_line, t->encoding);
        return 1;
    }
    if (t->engine) {
        /* [REVW.4] wave 4 (L2-L2-7): parsed through the ONE engine
         * vocabulary, then narrowed by the FORMAT's own restriction. It used
         * to be a second, separately-worded engine menu that happened to
         * know one word; stating the restriction as a restriction is what
         * keeps `dfa` spelled once in this file. `dfa` and a typo are
         * refused with the same sentence here, exactly as before. */
        int want;
        if (engine_by_name(t->engine, &want) != 0 || want != PCREC_ENGINE_VM) {
            cli_err("%s:%zu: `engine %s` is not a value this format "
                    "accepts (only `vm`)",
                    src_path, t->block_line, t->engine);
            return 1;
        }
        /* An explicit CLI `--engine=` (this invocation's own argv, or a
         * `config` block's `pcrec <raw>` line reparsed above) WINS over this
         * row rather than being silently overridden by it — see this
         * function's own header comment for why `!= PCREC_ENGINE_AUTO` here
         * is exactly "a flag was typed". */
        if (ts.opt.engine != PCREC_ENGINE_AUTO && ts.opt.engine != want) {
            cli_err("%s:%zu: target '%s': CLI --engine=%s and this "
                    "file's `engine %s` disagree; using the CLI's explicit "
                    "choice",
                    src_path, t->block_line, t->prefix,
                    engine_name(ts.opt.engine), t->engine);
        } else {
            ts.opt.engine = want;
        }
    }
    /* [OPT-DIAL] `tune` IS NOT A SECOND `--engine` EXCEPTION: THE FILE WINS
     * (Frank's ruling 2026-09-16, decisions.md D93's addendum), which is the
     * GENERAL D93 rule unchanged, plus a loud non-fatal conflict diagnostic.
     *
     * The shape below is `--engine`'s own, with the OPPOSITE winner, and the
     * asymmetry is ruled rather than accidental. D93 rests on two supports:
     * a target is the artifact's DEFINITION, and letting an ambient flag
     * reshape a target breaks H11's free identity control. The second is
     * VACUOUS for `tune`, which is answer-preserving by its own acceptance
     * criterion — so H11's control survives either precedence and only the
     * definition argument is left standing, and that one says the file wins.
     * `--engine`'s exception had a forcing reason `tune` lacks: it is a
     * comparability facility (a caller types `--engine=vm` precisely to
     * compare two builds of one pattern) and it can make a pattern REFUSE.
     * `tune` can do neither.
     *
     * "AN EXPLICIT CLI --tune" IS `ts.opt.tune != PCREC_TUNE_BALANCED`, and
     * that carries the same accepted residual `--engine`'s does: a caller
     * who types `--tune=balanced` is indistinguishable from one who typed
     * nothing, because both leave the field at its zero default. Here that
     * costs nothing at all — under file-wins the two want the identical
     * outcome (the file's row applies), so there is no case to tell apart.
     * The general fix is explicit-set PROVENANCE for every D93-composed
     * axis, and it is DEFERRED to its own trigger (D77): the THIRD axis that
     * needs the distinction. `--engine` is the first and shipped without it;
     * this is the second and does not need it.
     *
     * THERE IS NO `--force-tune`. If an override is ever wanted, D93's own
     * revisit-when already names its shape — an explicit loud override flag,
     * never a silent precedence flip — and this diagnostic deliberately does
     * not advertise a flag no section of the spec defines. */
    if (t->tune) {
        int want = 0;
        if (pcrec_tune_parse(t->tune, &want) != 0) {
            /* Unreachable through `--source`: the parser validated this row
             * with this same function. It is a diagnosed internal error
             * rather than an assert because a library caller can build an
             * RxtTarget of its own. */
            cli_err("%s:%zu: internal error: `tune %s` reached the "
                    "CLI unvalidated",
                    src_path, t->block_line, t->tune);
            return 1;
        }
        /* [K86] Name the SOURCE of the losing value: it is the command
         * line's only if the config's raw `pcrec` line left it as the CLI
         * had it (a raw `--tune=` reparsed above overwrote it otherwise). */
        if (ts.opt.tune != PCREC_TUNE_BALANCED && ts.opt.tune != want)
            cli_err("%s:%zu: target '%s': %s --tune=%s and this "
                    "file's `tune %s` disagree; using the file's value "
                    "(--tune is not the --engine exception)",
                    src_path, t->block_line, t->prefix,
                    ts.opt.tune == cli->opt.tune ? "CLI"
                                                 : "this file's `pcrec` line",
                    pcrec_tune_token(ts.opt.tune), t->tune);
        ts.opt.tune = want;
    }
    /* [FINDINGS] B2 `analysis` IS FILL-ONLY, NOT A THIRD EXCEPTION (D123-8
     * item 2, D93): a target whose configs name an analysis gets THAT one,
     * and the CLI's `--analysis` only fills a target whose configs name
     * none. `tune`'s conflict shape above, with the same winner and a note
     * naming both. An experiment is a config VARIANT in the file (design
     * §3.2), which the file can show and `--list-source` can list; an
     * invisible command-line override of what the file says is exactly
     * what this rule refuses to be. `ts.opt.analysis` already carries the
     * CLI's value (it is `cli->opt`'s copy), so a target naming none keeps
     * it. [KNOW-SRC] K1: the decision is the knowledge module's one
     * fill-only rule (`pcrec_ks_pick`), returned as data; the note naming
     * this kind's flag and line stays here, because the library has no
     * stderr. */
    {
        KsPick pk = pcrec_ks_pick(ts.opt.analysis, t->analysis);
        if (pk.disagree)
            cli_err("%s:%zu: target '%s': CLI --analysis %s and this file's "
                    "analysis %s disagree; using the file's value "
                    "(--analysis is fill-only)",
                    src_path, t->analysis_line, t->prefix,
                    pk.flag_value, pk.file_value);
        ts.opt.analysis = pk.chosen;
    }
    /* [MEASURE-SET] M0 `measures` is fill-only by the same rule and the
     * same part (measure_sets.md §3.3). */
    {
        KsPick pk = pcrec_ks_pick(ts.opt.measures, t->measures);
        if (pk.disagree)
            cli_err("%s:%zu: target '%s': CLI --measures %s and this file's "
                    "measures %s disagree; using the file's value "
                    "(--measures is fill-only)",
                    src_path, t->measures_line, t->prefix,
                    pk.flag_value, pk.file_value);
        ts.opt.measures = pk.chosen;
    }

    /* `budget frames=` sizes the ARTIFACT's resume stack, which is
     * `--backtrack-frames`, not the caller-supplied buffer of §10 —
     * tests/harness/run.sh maps the same directive the same way. */
    if (t->budget_steps  >= 0) ts.opt.step_budget = t->budget_steps;
    if (t->budget_frames >= 0) ts.opt.frame_capacity = (int)t->budget_frames;

    /* [REL-1.11] The enabled set used to be installed into
     * src/parse/enabled.c's process-global here, which `pcrec_compile()`
     * read implicitly; the compile's own gating now comes SOLELY from
     * `ts.opt.features` below (D19 — a per-call field, not a global write,
     * so two concurrent `pcrec_compile()` calls with different specs
     * cannot race). This block still ALSO installs the global — early,
     * with the CLI's own error text and timing unchanged — because that
     * global is still what `--probe-ask`/`--count-groups`/`--list-source`
     * read (src/parse/enabled.c's own top comment names the customer
     * list), and this same `apply_target` path is reached before those
     * modes' own dispatch in some callers. One spec, one resolution,
     * fed to both the (still-live, for those OTHER surfaces) global and
     * the (new, load-bearing for THIS compile) options field. */
    {
        char ferr[256];
        const char *fspec = t->features ? t->features
                          : (cli->features ? cli->features
                                           : pcrec_default_features);
        if (pcrec_enabled_set_spec(fspec, ferr, sizeof ferr) != 0) {
            const bool both = t->features && !t->features_only;
            cli_err("%s:%zu: features: %s%s", src_path, t->block_line, ferr,
                    both ? "." : "");
            if (both)
                fputs("       This list is the UNION of the target's "
                      "configs and the block's own `features` line. "
                      "`features only <list>` on the block makes the "
                      "block's list stand alone.\n", stderr);
            return 1;
        }
        ts.opt.features = fspec;
    }
    /* [INLINE-C] stage 2 the invoker's grant reaches every target. */
    ts.opt.allow_code = cli->allow_code;

    *out = ts.opt;
    return 0;
}

/* 1 when `p` names an existing path of any kind, its `stat` in `*sb`; 0 when
 * it names none; -1, diagnosed, when that could not be learned. */
static int path_stat(const char *p, struct stat *sb)
{
    const KsThere there = pcrec_ks_there(stat(p, sb) == 0);
    if (there.is != KS_NOT_KNOWN) return there.is == KS_THERE;
    KsErr err;
    pcrec_ks_unread(&(KsAlloc){ 0 }, p, there.why, &err);
    cli_err("%s", err.msg);
    return -1;
}

/* [REL-1.10] One resolved target paired with the FILE it came from.
 * Positional operands are now 1..N `.rxt` files (D118), so every target
 * downstream of resolution has to carry its own source path rather than
 * assuming the whole compile came from one file, the way `apply_target`'s
 * diagnostics and the file:line prefix `compile_sources` prints both do. */
typedef struct { RxtTarget *t; const char *owner; } OwnedTarget;

/* Appends one (target, owner) pair to `*v`, growing it (doubling from 4,
 * `libdir_push`'s own shape); diagnoses and returns 1 on a failed realloc. */
static int owned_push(OwnedTarget **v, size_t *n, size_t *cap,
                      RxtTarget *t, const char *owner)
{
    if (*n == *cap) {
        size_t c = *cap ? *cap * 2 : 4;
        OwnedTarget *nv = realloc(*v, c * sizeof *nv);
        if (!nv) { perror("realloc"); return 1; }
        *v = nv;
        *cap = c;
    }
    (*v)[*n].t = t;
    (*v)[*n].owner = owner;
    (*n)++;
    return 0;
}

/* The first prefix two of the `nall` targets share, as a `pcrec_arena_run`
 * body: the clash with the earliest first target, and of that target's the
 * earliest (`at` holds each prefix's first). `ci` is `nall` for none. */
typedef struct {
    Arena             a;
    const OwnedTarget *all;
    size_t            nall, ci, cj, probes;
} ClashJob;
static void clash_body(void *ud)
{
    ClashJob *c = ud;
    PcrecNames at = { 0 };
    for (size_t j = 0; j < c->nall; j++) {
        const char *px = c->all[j].t->prefix;
        const size_t i = pcrec_names_get(&at, px, strlen(px), &c->probes);
        if (i == SIZE_MAX)
            pcrec_names_add(&c->a, &at, px, strlen(px), j);
        else if (i < c->ci && strcmp(c->all[i].owner, c->all[j].owner)) { c->ci = i; c->cj = j; }
    }
}

/* [REL-1.10] POSITIONAL FILE OPERANDS (D118): compile 1..N `.rxt` sources,
 * each exactly as the retired `--source FILE` compiled one. Every file is
 * parsed and resolved on its own, but the output-naming rule, a `--target`
 * search and a prefix collision are properties of the WHOLE invocation, so
 * every file's targets land in one flat list before any of them are
 * applied.
 *
 * D88 HOLDS BY CONSTRUCTION HERE and is worth naming at the site: each
 * target is a SEPARATE `pcrec_compile()` call writing its own translation
 * unit, so there is no code path that could produce a multi-artifact TU
 * even if someone wanted one. */
static int compile_sources(const CliState *cli, const int *fencs, int nfencs)
{
    /* [INLINE-C] stage 3 `--list-callouts` runs this same resolution and
     * these same per-target inputs, and lists instead of writing. */
    const bool listing = cli->list_callouts != NULL;
    /* [ENG-TDFA] U4b (fixcap_design.md section 12) `--emit-facts FILE`
     * runs it too, for exactly one target, under `fencs` (none: the
     * target's own encoding), and prints the record instead of writing. */
    const bool facts = cli->emit_facts != NULL;
    char *ftext = NULL;
    StrBuf lrows = { 0 };
    RxtSource **srcs = calloc(cli->nfiles, sizeof *srcs);
    if (!srcs) { perror("calloc"); return 1; }

    OwnedTarget *all = NULL;
    size_t nall = 0, allcap = 0;
    int rc = 0;

    for (size_t fi = 0; fi < cli->nfiles && rc == 0; fi++) {
        /* [REL-1.10] D118 item 1: never a fallback to "treat it as a
         * pattern" — an operand that is not an existing file is refused BY
         * NAME, naming `--pattern`, before pcrec reads a byte of it. */
        struct stat sb;
        const int there = path_stat(cli->files[fi], &sb);
        if (there <= 0) {
            if (!there)
                cli_err("%s: not an existing file; a literal pattern "
                        "is given with --pattern", cli->files[fi]);
            rc = 1;
            break;
        }
        pcrec_error err = { 0 };
        srcs[fi] = pcrec_rxt_source_parse(cli->files[fi], &err, NULL);
        if (!srcs[fi]) { cli_err("%s", err.msg); rc = 1; break; }

        RxtTarget *ts = NULL;
        size_t nt = 0;
        if (pcrec_rxt_source_resolve(srcs[fi], cli->libdirs, cli->nlibdirs,
                                     &ts, &nt, &err) != 0) {
            cli_err("%s", err.msg);
            rc = 1;
            break;
        }
        for (size_t i = 0; i < nt; i++)
            if (owned_push(&all, &nall, &allcap, &ts[i], cli->files[fi]) != 0) {
                rc = 1;
                break;
            }
    }

    /* `--target NAME` selects by PREFIX, searched across every input file —
     * a target's prefix is what a caller names, not which file it lives
     * in. */
    if (rc == 0 && cli->target) {
        size_t w = 0;
        for (size_t i = 0; i < nall; i++)
            if (!strcmp(all[i].t->prefix, cli->target)) all[w++] = all[i];
        if (w == 0) {
            fputs("pcrec: no target named '", stderr);
            pcrec_message_text(stderr, cli->target);
            fprintf(stderr, "' among %zu input file%s", cli->nfiles,
                    cli->nfiles == 1 ? "" : "s");
            if (!nall) fputs(" (none of them declares a target at all)", stderr);
            else {
                fputs(" (declared: ", stderr);
                for (size_t i = 0; i < nall; i++) {
                    fprintf(stderr, "%s%s (", i ? ", " : "", all[i].t->prefix);
                    pcrec_message_text(stderr, all[i].owner);
                    fputc(')', stderr);
                }
                fputc(')', stderr);
            }
            fputc('\n', stderr);
            rc = 1;
        }
        nall = w;
    }

    /* A prefix collision ACROSS FILES (D118 item 1: "a prefix collision
     * across inputs is an error naming both files"). Each file's own
     * `pcrec_rxt_source_resolve` already refuses a duplicate prefix within
     * itself, so any collision left standing here spans two distinct
     * files. */
    if (rc == 0 && nall > 1) {
        ClashJob c = { .all = all, .nall = nall, .ci = nall };
        const bool ran = pcrec_arena_run(&c.a, clash_body, &c);
        pcrec_arena_free(&c.a);
        pcrec_walk_trace("clash", (int)nall, (long long)c.probes);
        if (!ran) {
            cli_err("out of memory comparing the input files' target prefixes");
            rc = 1;
        } else if (c.ci < nall) {
            cli_err("target prefix '%s' is declared in both %s and %s",
                    all[c.ci].t->prefix, all[c.ci].owner, all[c.cj].owner);
            rc = 1;
        }
    }

    /* A LIBRARY SHIPS NOTHING BY ITSELF (format_design §6.1). Every input
     * file resolving to zero targets between them is not an error — it is
     * what a set of pure-library files means — but it is surprising enough
     * at a build step that it says so, on stderr, at exit 0, where a
     * script that meant it is unaffected. */
    if (rc == 0 && facts && nall != 1) {
        if (!nall)
            fprintf(stderr, "pcrec: --emit-facts lists one target, and %zu "
                    "input file%s declare%s none\n", cli->nfiles,
                    cli->nfiles == 1 ? "" : "s", cli->nfiles == 1 ? "s" : "");
        else {
            fprintf(stderr, "pcrec: %zu targets across %zu input file%s (",
                    nall, cli->nfiles, cli->nfiles == 1 ? "" : "s");
            for (size_t i = 0; i < nall; i++)
                fprintf(stderr, "%s%s", i ? ", " : "", all[i].t->prefix);
            fputs("); --emit-facts lists one target, so name it with "
                  "`--target <prefix>`\n", stderr);
        }
        rc = 1;
    }
    if (rc == 0 && nall == 0)
        fprintf(stderr, "pcrec: %zu input file%s declared no target, so "
                "this build builds nothing (each is a library of "
                "definitions; add a `target <prefix> = <definition>` line "
                "to build from one)\n",
                cli->nfiles, cli->nfiles == 1 ? "" : "s");

    /* THE OUTPUT NAMING RULE (w1_impl §1.5, D118 item 1). Three forms, and
     * which one applies is decided by the SHAPE of `-o`'s value, not by a
     * flag:
     *   `-o -`          self-contained C on stdout; exactly one target
     *   `-o <dir>`      <dir>/<prefix>.c + .h, one pair per target
     *   `-o out.c`      one pair; exactly one target
     * A directory is an existing directory. Anything else is a file name,
     * which is what makes `-o out.c` on a fresh checkout behave the same
     * whether or not `out.c` exists yet. */
    const bool writes = !listing && !facts;
    int to_stdout = rc == 0 && writes && !strcmp(cli->outpath, "-");
    int to_dir    = 0;
    if (rc == 0 && writes && !to_stdout) {
        struct stat sb;
        const int there = path_stat(cli->outpath, &sb);
        if (there < 0) rc = 1;
        to_dir = there > 0 && S_ISDIR(sb.st_mode);
    }

    if (rc == 0 && nall > 1 && !to_dir && writes) {
        fprintf(stderr, "pcrec: %zu targets across %zu input file%s (",
                nall, cli->nfiles, cli->nfiles == 1 ? "" : "s");
        for (size_t i = 0; i < nall; i++)
            fprintf(stderr, "%s%s", i ? ", " : "", all[i].t->prefix);
        fputs(") and `-o ", stderr);
        pcrec_message_text(stderr, cli->outpath);
        fprintf(stderr,
                "` names %s. Either build one target "
                "(`--target <prefix>`) or name an existing DIRECTORY with "
                "`-o`, which writes <dir>/<prefix>.c and .h per target\n",
                to_stdout ? "stdout" : "a single file");
        rc = 1;
    }

    /* EVERY TARGET COMPILES BEFORE ANY FILE IS WRITTEN (cli.md §1.1.1¶4;
     * review 2026-10-27-r1-ic2 F7): a refused target, a code segment without
     * the grant among them, leaves no earlier target's files behind. The
     * outputs and their paths are held until the last compile succeeds. */
    pcrec_output *outs = rc == 0 && nall ? calloc(nall, sizeof *outs) : NULL;
    char **cpaths = rc == 0 && nall ? calloc(nall, sizeof *cpaths) : NULL;
    char **hpaths = rc == 0 && nall ? calloc(nall, sizeof *hpaths) : NULL;
    if (rc == 0 && nall && (!outs || !cpaths || !hpaths)) { perror("calloc"); rc = 1; }
    size_t ncompiled = 0;
    for (size_t i = 0; rc == 0 && i < nall; i++) {
        const OwnedTarget *ot = &all[i];
        pcrec_options topt;
        if (apply_target(cli, ot->t, ot->owner, &topt) != 0) { rc = 1; break; }

        char *cpath = NULL, *hpath = NULL;
        if (!to_stdout && writes) {
            size_t n;
            if (to_dir) {
                n = strlen(cli->outpath) + 1 + strlen(ot->t->prefix) + 3;
                cpath = malloc(n);
                hpath = malloc(n);
                if (!cpath || !hpath) { perror("malloc"); free(cpath); free(hpath); rc = 1; break; }
                snprintf(cpath, n, "%s/%s.c", cli->outpath, ot->t->prefix);
                snprintf(hpath, n, "%s/%s.h", cli->outpath, ot->t->prefix);
            } else {
                size_t len = strlen(cli->outpath);
                cpath = malloc(len + 1);
                hpath = malloc(len + 3);
                if (!cpath || !hpath) { perror("malloc"); free(cpath); free(hpath); rc = 1; break; }
                memcpy(cpath, cli->outpath, len + 1);
                memcpy(hpath, cli->outpath, len + 1);
                if (len > 2 && !strcmp(hpath + len - 2, ".c"))
                    strcpy(hpath + len - 2, ".h");
                else strcat(hpath, ".h");
            }
            topt.header_name = base_name(hpath);
        }

        pcrec_output out;
        pcrec_error cerr;
        /* [DD-13b.W1.3] the COMPOSING entry: same pipeline, plus the
         * file's definition closure. `t->defs` is never NULL (an empty set
         * for a file with no named block), so there is one call here and no
         * branch on whether this source composes. */
        /* [INLINE-C] 1b the block's `callout N ATTRS` lines, read by the
         * same shape reader as `--callout` into the compile's declarations
         * (src/opt/callout.c applies them). One line per row of `decl`. */
        PcrecCalloutDecl decl[256];
        int ndecl = 0;
        char *cbuf = ot->t->callouts ? strdup(ot->t->callouts) : NULL;
        if (ot->t->callouts && !cbuf) { perror("strdup"); free(cpath); free(hpath); rc = 1; break; }
        for (char *ln = cbuf; ln && *ln; ) {
            char *nl = strchr(ln, '\n');
            if (nl) *nl = 0;
            if (ndecl == 256 || cli_callout_decl(ln, ' ', &decl[ndecl]) != 0) {
                if (ndecl == 256)
                    cli_err("%s:%zu: target '%s': more than 256 callout lines",
                            ot->owner, ot->t->block_line, ot->t->prefix);
                ndecl = -1;
                break;
            }
            ndecl++;
            ln = nl ? nl + 1 : NULL;
        }
        if (ndecl < 0) { free(cbuf); free(cpath); free(hpath); rc = 1; break; }
        /* [INLINE-C] stage 2 the source position a code segment's `#line`
         * names (the FILE as written), and the entry file's `code-header`
         * lines (inline_c.md §3.3-§3.4). */
        /* Sized from the file's own rows, so no line past a fixed bound is
         * dropped (review 2026-10-27-r1-ic2 F11). */
        PcrecCodeHeader *hdrs = NULL;
        int nh = 0;
        const RxtSource *osrc = ot->t->defs->file;
        if (osrc && osrc->nrows &&
            !(hdrs = malloc(osrc->nrows * sizeof *hdrs))) {
            perror("malloc"); free(cbuf); free(cpath); free(hpath); rc = 1; break;
        }
        for (size_t ri = 0; osrc && ri < osrc->nrows; ri++)
            if (osrc->rows[ri].kind == RXT_DECL_CODE_HEADER)
                hdrs[nh++] = (PcrecCodeHeader){ osrc->rows[ri].name,
                                                osrc->rows[ri].value,
                                                osrc->rows[ri].line, NULL };
        const PcrecEmitIn tin = { .bound = PCREC_PB_UNSTATED,
                                  .callout_decls = decl,
                                  .ncallout_decls = ndecl,
                                  .code_file = ot->owner,
                                  .code_line = ot->t->block_line,
                                  .code_col = ot->t->pattern_col,
                                  .code_esc = ot->t->pattern_esc != NULL,
                                  .code_headers = hdrs,
                                  .ncode_headers = nh
#ifdef PCREC_HARNESS
                                  /* the lever reaches a file's compile as it
                                   * reaches `--pattern`'s (span_arms §3.7) */
                                  , .harness = &cli->harness
#endif
                                  };
        const PcrecEmitIn *cin = (ndecl || nh || topt.allow_code
#ifdef PCREC_HARNESS
                                  || harness_any(&cli->harness)
#endif
                                  ) ? &tin : NULL;
        int crc;
        if (facts) {
            ftext = pcrec_emit_facts(ot->t->pattern, &topt, ot->t->defs, cin,
                                     fencs, nfencs, &cerr);
            crc = ftext ? 0 : 1;
            free(cbuf);
            free(hdrs);
            if (crc == 0) continue;
        } else if (listing) {
            char *rows = pcrec_list_callouts(ot->t->pattern, &topt,
                                             ot->t->defs, &tin, ot->t->prefix,
                                             &cerr);
            crc = rows ? 0 : 1;
            if (rows) pcrec_sb_puts(&lrows, rows);
            free(rows);
            free(cbuf);
            free(hdrs);
            if (crc == 0) continue;
        } else
            crc = pcrec_compile_defs(ot->t->pattern, &topt, ot->t->defs, cin,
                                     &out, &cerr);
        if (writes) {
            free(cbuf);
            free(hdrs);
        }
        if (crc != 0) {
            /* THE FILE AND THE LINE COME FIRST, THEN pcrec's OWN OFFSET.
             * A `.rxt` author's coordinates are file:line; the pattern
             * offset is still printed, because it is the only thing that
             * locates a failure INSIDE a pattern. */
            cli_err("%s:%zu: target '%s': %s (pattern offset "
                            "%zu)",
                    ot->owner, ot->t->block_line, ot->t->prefix, cerr.msg, cerr.pos);
            free(cpath); free(hpath);
            rc = 1;
            break;
        }
        outs[i] = out;
        cpaths[i] = cpath;
        hpaths[i] = hpath;
        ncompiled = i + 1;
    }
    if (rc == 0 && lrows.oom)
        rc = cli_err("%s", PCREC_LISTING_NOMEM);
    if (rc == 0 && listing) {
        fputs(pcrec_list_callouts_header(), stdout);
        if (lrows.p) fputs(lrows.p, stdout);
    }
    pcrec_sb_free(&lrows);
    if (rc == 0 && ftext) fputs(ftext, stdout);
    free(ftext);
    for (size_t i = 0; rc == 0 && i < ncompiled; i++) {
        if (to_stdout) {
            fputs(outs[i].c_src, stdout);
        } else if (write_file(cpaths[i], outs[i].c_src) != 0 ||
                   write_file(hpaths[i], outs[i].h_src) != 0) {
            rc = 1;
        }
    }
    for (size_t i = 0; i < ncompiled; i++) {
        pcrec_output_free(&outs[i]);
        free(cpaths[i]);
        free(hpaths[i]);
    }
    free(outs);
    free(cpaths);
    free(hpaths);

    free(all);
    for (size_t fi = 0; fi < cli->nfiles; fi++)
        if (srcs[fi]) pcrec_rxt_source_free(srcs[fi]);
    free(srcs);
    return rc;
}

/* 1, diagnosed, when a `--pattern`-only declaration was given beside a file
 * operand (the compile and `--emit-facts` share the rule). */
static int cli_file_owns_decls(const CliState *st)
{
    if (st->ncallouts) {
        /* [INLINE-C] 1b a declaration belongs to ONE pattern: a file's
         * blocks declare their own (`callout N ATTRS`). */
        cli_err("--callout applies to --pattern; a .rxt block declares "
                "its own numbered callouts with 'callout N ATTRS'");
        return 1;
    }
    if (st->ncode_headers) {
        /* [INLINE-C] stage 2 the same rule for the code's headers: a
         * file names its own (`code-header LANG HEADER`). */
        cli_err("--code-header applies to --pattern; a .rxt file names "
                "its own headers with 'code-header LANG HEADER'");
        return 1;
    }
    return 0;
}

static int cli_dispatch(CliState st);

/* Reads FILE whole into a malloc'd buffer, its length in *len. NULL (with a
 * diagnostic) on failure. */
static char *read_whole_file(const char *path, size_t *len)
{
    FILE *f = fopen(path, "rb");
    if (!f) { path_err(path, strerror(errno)); return NULL; }
    size_t cap = 4096, n = 0;
    char *buf = malloc(cap);
    while (buf) {
        n += fread(buf + n, 1, cap - n, f);
        if (n < cap) break;
        char *nb = realloc(buf, cap * 2);
        if (!nb) { free(buf); buf = NULL; break; }
        buf = nb;
        cap *= 2;
    }
    if (!buf) perror("malloc");
    else if (ferror(f)) { path_err(path, strerror(errno)); free(buf); buf = NULL; }
    fclose(f);
    *len = n;
    return buf;
}

/* [M4-SUBST] THE SUBST COMPILE MODE (docs/spec/subst_api.md §5): `--subst
 * TEMPLATE` or `--subst-file FILE` with `-o`, writing the `.c` and its `.h`
 * (`-o -`: one self-contained `.c` on stdout). Exclusive with `--pattern`,
 * a file operand and every query. `unadmitted` is the first option token
 * MODE_ADMITS does not admit for it, or NULL. Returns 0, or 1 on any
 * refusal. */
static int cli_subst(const CliState *st, const char *unadmitted)
{
    if (st->pattern || st->nfiles || cli_modes_active(st) || st->emit_support) {
        cli_err("--subst/--subst-file compiles a template, so it takes no "
                "--pattern, file operand, query or --emit-support");
        return 1;
    }
    if (!st->outpath) {
        cli_err("--subst/--subst-file needs -o");
        return 1;
    }
    /* Every rx option is REFUSED rather than ignored (§5¶1), by its
     * presence, so a default value and an option added later are refused
     * too. `--features` names the template's own modules: `subst-extended`
     * (§2¶7) is the one there is. */
    if (unadmitted) {
        cli_err("--subst/--subst-file takes only -p, -e, -o and --features subst-extended: "
                "'%s' is an option for a pattern compile", unadmitted);
        return 1;
    }
    if (st->features && strcmp(st->features, "subst-extended") != 0) {
        cli_err("--features with --subst/--subst-file takes only the template module "
                "'subst-extended', not '%s'", st->features);
        return 1;
    }
    size_t len = 0;
    char *owned = NULL;
    const char *tmpl = st->subst;
    if (st->subst_file) {
        if (!(owned = read_whole_file(st->subst_file, &len))) return 1;
        tmpl = owned;
    } else
        len = strlen(tmpl);

    int to_stdout = !strcmp(st->outpath, "-");
    char *hpath = NULL;
    PcrecSubstOptions so = { st->opt.prefix, NULL, st->opt.encoding, st->features != NULL };
    if (!to_stdout) {
        size_t ol = strlen(st->outpath);
        if (!(hpath = malloc(ol + 3))) { perror("malloc"); free(owned); return 1; }
        strcpy(hpath, st->outpath);
        if (ol > 2 && !strcmp(hpath + ol - 2, ".c")) strcpy(hpath + ol - 2, ".h");
        else strcat(hpath, ".h");
        so.header_name = base_name(hpath);
    }
    pcrec_output out;
    pcrec_error err;
    int rc = 0;
    if (pcrec_subst_compile(tmpl, len, &so, &out, &err) != 0) {
        cli_err("%s (template offset %zu)", err.msg, err.pos);
        rc = 1;
    } else {
        if (to_stdout) {
            fputs(out.c_src, stdout);
        } else if (write_file(st->outpath, out.c_src) != 0 ||
                   write_file(hpath, out.h_src) != 0)
            rc = 1;
        pcrec_output_free(&out);
    }
    free(hpath);
    free(owned);
    return rc;
}

/* [M4-SUBST] THE SUPPORT-UNIT MODE (docs/spec/subst_api.md §10¶2, cli.md
 * §1.20): `--emit-support` writes the support unit to stdout, or to `-o
 * FILE`. It takes NOTHING else: `unadmitted`, the first option token
 * MODE_ADMITS does not admit for it, must be NULL (any value, any option
 * added later), and there is no file operand. Returns 0, or 1 on a refusal
 * or a write error. */
static int cli_emit_support(const CliState *st, const char *unadmitted)
{
    if (unadmitted || st->nfiles) {
        cli_err("--emit-support takes no pattern, template, query or other option "
                "(only -o FILE)%s%s%s", unadmitted ? ": '" : "", unadmitted ? unadmitted : "",
                unadmitted ? "' was given" : "");
        return 1;
    }
    char *text = pcrec_emit_support();
    if (!text) return cli_print_listing(NULL);
    int rc = 0;
    if (!st->outpath || !strcmp(st->outpath, "-")) {
        fputs(text, stdout);
    } else if (write_file(st->outpath, text) != 0)
        rc = 1;
    free(text);
    return rc;
}

/* `--pattern-esc`'s decoding, as a `pcrec_arena_run` body over `main`'s arena. */
typedef struct {
    const char *text;
    Arena      *a;
    const char *out;
    char        msg[192];
    int         rc;
} EscJob;
static void esc_body(void *ud)
{
    EscJob *j = ud;
    j->rc = pcrec_rxt_decode_escaped(j->text, j->a, &j->out, j->msg, sizeof j->msg);
}

/* Refuses the conflicts every mode shares, decodes `--pattern-esc` once
 * (K98) into `main`'s arena, then `cli_dispatch` dispatches: a
 * syntax/registry query (`--list-*`, `--explain`, `--probe-ask`, `--count-groups`
 * — no pattern, no `-o`, each returning before anything else runs), a
 * `.rxt` compile from one or more FILE OPERANDS (`compile_sources`, D118 —
 * one or more targets, pooled across every file given), or an ordinary
 * single-pattern compile to `-o` from `--pattern`. `--target`/`--lib-path`
 * are refused above every query since they apply to a file operand alone.
 * `st` is a BY-VALUE copy of `main`'s parsed state: nothing here (or in
 * `cli_dispatch`) frees `st.libdirs`, `st.callouts`, `st.files` or `esc`;
 * every exit returns to `main`, which owns them. Returns 0 on success, 1 on
 * any refusal or compile failure. */
static int cli_run(CliState st, CliUnadmitted *unadmitted, Arena *esc)
{
    /* [REL-1.4] same shape as the `want_help` check just below: prints and
     * exits 0, one line, stdout. */
    if (st.want_version) { printf("pcrec %s\n", PCREC_VERSION); return 0; }
    if (st.want_help) { usage(stdout); return 0; }
    if (st.subst || st.subst_file) {
        return cli_subst(&st, unadmitted->subst);
    }
    if (st.emit_support) {
        return cli_emit_support(&st, unadmitted->support);
    }

    /* [DD-13b.W1.2][REL-1.10] `--target`/`--lib-path` APPLY TO A FILE
     * OPERAND ALONE, and this is refused HERE — above every query — for two
     * reasons that happen to coincide. A query returns from `main` on its
     * own, so a conflict tested lower down is one the query already won
     * silently; and `--lib-path` is the only FLAG in this CLI that
     * ALLOCATES, so refusing it here keeps `-I`/`--lib-path` off every mode
     * but a compile. `st.nfiles` being nonzero here is what a file operand
     * means, so this same test covers it. */
    if (!st.nfiles && st.target) {
        cli_err("--target applies to a file operand only");
        return 1;
    }
    /* [FINDINGS] B2 THE `-I` LIFT [r2 M-S7]: `-I` is also the ANALYSIS
     * search path (design §4.1's S2), so it is legal wherever a bundle is
     * RESOLVED — a file operand, a plain `--pattern` compile, and
     * `--list-analysis` — and still refused everywhere else. `--analysis`
     * has the same reach, except that `--list-analysis NAME` names its
     * bundle itself (only the FILE view has targets to fill). The array is
     * NULL-terminated (`libdir_push`), so it IS `analysis_dirs`. */
    {
        const unsigned m0 = cli_modes_active(&st);
        const int la_file = st.list_analysis &&
            pcrec_ks_classify(pcrec_ks_analysis.list_classify,
                              st.list_analysis) == KS_REQ_FILE;
        const int resolves = st.nfiles || st.list_analysis ||
                             (st.list_measurements && *st.list_measurements) ||
                             (st.pattern && m0 == 0);
        if ((st.libdirs && !resolves) ||
            (st.opt.analysis && !(st.nfiles || la_file ||
                                  (st.pattern && m0 == 0)))) {
            cli_err("%s applies to a compile (a file operand or --pattern) "
                    "or to --list-analysis%s only",
                    st.libdirs && !resolves ? "--lib-path/-I" : "--analysis",
                    st.libdirs && !resolves ? "" : " FILE");
            return 1;
        }
        st.opt.analysis_dirs = st.libdirs;
        /* [MEASURE-SET] M0: `-I` is the measures kind's S2 too (§3.2), and
         * `--measures` reaches exactly a compile (a set's own listing names
         * its set; the per-target view is M1's). */
        st.opt.measures_dirs = st.libdirs;
        if (st.opt.measures && !(st.nfiles || (st.pattern && m0 == 0))) {
            cli_err("--measures applies to a compile (a file operand or "
                    "--pattern) only");
            return 1;
        }
    }

    /* [KNOW-SRC] K3: `--view` selects a view of ONE bundle, so it applies to
     * `--list-analysis NAME` and to nothing else (a FILE has targets, not an
     * item; every other mode has no item at all). */
    if (st.list_view &&
        !(st.list_analysis &&
          pcrec_ks_classify(pcrec_ks_analysis.list_classify,
                            st.list_analysis) == KS_REQ_NAME) &&
        !(st.list_measurements && *st.list_measurements)) {
        cli_err("--view applies to --list-analysis NAME or "
                "--list-measurements=X only");
        return 1;
    }

    /* [REL-1.10] D118 item 2: `--pattern` and a FILE OPERAND never combine
     * — each names a different, exclusive way to give pcrec a pattern. */
    if (st.pattern && st.nfiles) {
        cli_err("--pattern does not combine with a file operand "
                "(got %zu file%s and --pattern)",
                st.nfiles, st.nfiles == 1 ? "" : "s");
        return 1;
    }

    /* [DD-13b.W23.3] `--pattern-esc`: THE --pattern VALUE IS THE `.rxt`
     * FORMAT'S QUOTED-ESCAPE FORM, decoded by the format's OWN decoder.
     *
     * WHO DECODES: PCREC, ONCE (format_design §2.19). A `pattern-esc` block
     * exists so a multi-line or high-byte pattern is expressible without
     * multi-line SYNTAX, which keeps every reader's line-oriented loop
     * intact — and that only pays if the DECODING has one home. `run.sh`
     * passes the still-encoded text through with this flag rather than
     * approximating it with `printf %b`, which would be a SECOND escape
     * vocabulary drifting from this one by construction;
     * `verify_rxt.py` decodes with the table it already has for subjects,
     * which is the same table.
     *
     * [K98] HERE, ABOVE EVERY MODE, so every mode that reads `--pattern`
     * (the compile, `--emit-ir`, `--emit-facts`, `--count-groups`) reads the
     * DECODED value. It used to sit just above the compile, below the
     * queries' early returns, and those queries described the raw escaped
     * text with rc 0. With no `--pattern` the flag has nothing to decode.
     *
     * The arena is `main`'s and is freed after `cli_run` returns, on
     * every path, so the decoded bytes outlive every mode (`pcrec_compile`
     * copies what it needs into its own arena). */
    if (st.pattern_esc && st.pattern) {
        EscJob j = { .text = st.pattern, .a = esc };
        if (!pcrec_arena_run(esc, esc_body, &j)) {
            j.rc = -1;
            snprintf(j.msg, sizeof j.msg, "out of memory");
        }
        if (j.rc != 0) {
            cli_err("--pattern-esc: %s", j.msg);
            return 1;
        }
        st.pattern = j.out;
    }
    {
        const int rc = cli_dispatch(st);
        return rc;
    }
}

/* [INLINE-C] stage 3 `--include-block FRAGMENT:LINE ENTRY` (cli.md
 * §1.23; inline_c.md §5.2): reads ENTRY (the one file operand) once,
 * finds FRAGMENT among the files its `include` closure read, and makes the
 * `pattern` block at LINE of it this run's pattern, from that same read, as
 * if given with `--pattern`. The block's code is judged against the lines
 * that reach FRAGMENT from ENTRY (every pin verified here), never as local
 * code. The operand slot is emptied: ENTRY is where the pattern came from,
 * not a file to compile. `*keep` holds the parse until the run ends. */
static int cli_include_block(CliState *st, RxtSource **keep)
{
    const char *v = st->include_block;
    const char *colon = strrchr(v, ':');
    char *endp = NULL;
    const unsigned long line = colon ? strtoul(colon + 1, &endp, 10) : 0;
    if (!colon || colon == v || !colon[1] || *endp || line == 0) {
        cli_err("--include-block wants FRAGMENT:LINE, a fragment file and the "
                "line of one of its `pattern` blocks (got '%s')", v);
        return 1;
    }
    if (st->nfiles != 1 || st->pattern || st->pattern_esc) {
        cli_err("--include-block takes exactly one file operand, the entry "
                "file that includes the fragment, and no --pattern or "
                "--pattern-esc");
        return 1;
    }
    pcrec_error err = { 0 };
    RxtSource *src = pcrec_rxt_source_parse(st->files[0], &err, NULL);
    if (!src) { cli_err("%s", err.msg); return 1; }
    *keep = src;
    RxtReach *g = pcrec_rxt_reach_fragments(src, &err);
    if (!g) { cli_err("%s", err.msg); return 1; }

    char *frag = strndup(v, (size_t)(colon - v));
    char *real = frag ? realpath(frag, NULL) : NULL;
    const KsThere there = pcrec_ks_there(real != NULL);   /* `strndup`'s too */
    const RxtSource *f = real ? pcrec_rxt_frag_by_real(g, real) : NULL;
    if (!f) {
        if (there.is == KS_NOT_KNOWN)
            cli_err("--include-block: %s finding the file of %s",
                    pcrec_ks_why(there.why), v);
        else
            cli_err("--include-block: %s is not a file %s's include lines reach",
                    frag, st->files[0]);
        free(frag); free(real);
        return 1;
    }
    free(frag);
    free(real);
    const RxtRow *r = NULL;
    for (size_t i = 0; i < f->nrows && !r; i++)
        if (f->rows[i].kind == RXT_DECL_PATTERN && f->rows[i].line == line)
            r = &f->rows[i];
    if (!r) {
        cli_err("--include-block: %s:%lu is not a `pattern` line", f->path,
                line);
        return 1;
    }
    st->pattern = r->value;
    st->block_file = f->path;
    st->block_line = r->line;
    st->block_col = r->col;
    st->block_esc = r->esc != NULL;
    st->block_origin = f->real;
    st->block_reach = g;
    st->nfiles = 0;
    return 0;
}

/* Parses the command line via `cli_parse`, runs it (`cli_run`), and is the
 * ONE cleanup path: this CLI's heap allocations (`st.libdirs`, `st.callouts`,
 * `st.files`, the `--pattern-esc` arena) are released here once, and what was
 * written to stdout is asked for (`output_done`), after
 * every exit -- parse refusal, `--help`, `--version`, a mode's refusal, a
 * compile -- and nowhere else. */
int main(int argc, char **argv)
{
    CliState st;
    CliUnadmitted unadmitted = { NULL, NULL };
    Arena esc = { 0 };
    RxtSource *block_src = NULL;
    int rc;
    memset(&st, 0, sizeof st);
    pcrec_default_options(&st.opt);
    if (cli_parse(argc - 1, argv + 1, &st, "command line", &unadmitted) != 0)
        rc = 1;
    /* `--subst` and `--emit-support` refuse the option by its presence
     * (MODE_ADMITS) in `cli_run`; resolving the block first would answer
     * with its own operand diagnostic instead of the mode's. */
    else if (st.include_block && !st.subst && !st.subst_file && !st.emit_support
             && cli_include_block(&st, &block_src) != 0)
        rc = 1;
    else
        rc = cli_run(st, &unadmitted, &esc);
    rc = output_done(rc);
    pcrec_arena_free(&esc);
    pcrec_rxt_source_free(block_src);
    free(st.libdirs);
    free(st.callouts);
    for (int i = 0; i < st.ncode_headers; i++) {
        free((char *)st.code_headers[i].lang);
        free((char *)st.code_headers[i].header);
    }
    free(st.code_headers);
    free(st.files);
    return rc;
}

/* The modes, after `main` has parsed the command line, refused the
 * conflicts every mode shares and decoded `--pattern-esc`: a query (each
 * returning before anything else runs), a file-operand compile, or the
 * single-pattern compile. `st` is `main`'s state BY VALUE; the pattern it
 * carries is already decoded and lives until this returns. Returns 0 on
 * success, 1 on any refusal or compile failure. */
static int cli_dispatch(CliState st)
{
    /* Read-only aliases for the modes below, so the query dispatch reads
     * exactly as it did before the parser was factored out. `opt` is a COPY
     * the compile path may still adjust (`header_name`). */
    pcrec_options opt        = st.opt;
    const char *outpath      = st.outpath;
    const char *pattern      = st.pattern;
    const int list_syntax    = st.list_syntax;
    const int list_definitions = st.list_definitions;
    const int list_verbs     = st.list_verbs;
    const int list_families  = st.list_families;
    const int list_axes      = st.list_axes;
    const int list_limits    = st.list_limits;
    const int list_cpu_targets = st.list_cpu_targets;
    const int list_schema    = st.list_schema;
    const int count_groups   = st.count_groups;
    const int emit_ir        = st.emit_ir;
    const char *emit_facts   = st.emit_facts;
    const char *explain      = st.explain;
    const char *flavour      = st.flavour;
    const char *probe_want   = st.probe_want;
    const char *probe_construct = st.probe_construct;
    const char *features     = st.features;
    const char *list_source  = st.list_source;
    /* [REVW.4] wave 4: every mutual-exclusion test below reads THIS, against
     * a named membership from the table beside `CliState`. Nothing between
     * `cli_parse` and here writes a mode field, so one computation serves
     * all six sites. */
    const unsigned modes     = cli_modes_active(&st);

    /* --count-groups is the one query that TAKES a pattern — it runs the real
     * parser and the compile's checks after it (`pcrec_count_groups`,
     * compile_driver's DESCRIBE STOP; nothing emitted) and prints the running
     * capture count's end-of-parse value (§18.1; the channel
     * tests/spec_mod0/check02 compares against libpcre2). A pattern pcrec refuses is refused here
     * with pcrec_compile's exact diagnostic — leftmost refusal, so a count is
     * never reported for a pattern whose constructs pcrec does not know. */
    /* --features installs the enabled set BEFORE anything consults the gate
     * (slice 9). It composes with every mode — a compile, --probe-ask,
     * --count-groups — because it is configuration, not a query; an unknown
     * module name is refused BY NAME rather than silently enabling nothing
     * (the --flavour rule). Modules with a producer (classes, modifiers)
     * change VERDICTS by design — that is the point of a gate; modules
     * without one still change only the probe channel's answered_at
     * (check07 holds that verdict-equivalence half for the rest).
     *
     * D37 (docs/dev/decisions.md): an explicit --features ALWAYS wins; a
     * bare invocation resolves through pcrec_default_features instead of
     * skipping this call — that constant is the one bare-default mapping
     * point — "std1" since [STD1b], advancing only at announced version
     * boundaries (--features none is the verbatim old bare behaviour;
     * --features stdN pins a set forever). Either way the set gets
     * INSTALLED (never left at whatever a previous call left it), which is
     * also what gives the artifact stamp (src/gen) something honest to
     * report for a bare invocation. */
    /* [REL-1.11] This still installs the process-global (unchanged: same
     * resolution, same error text, same timing) for the query surfaces
     * below that read it (`--probe-ask`/`--count-groups`/`--list-source`/
     * `--explain` all dispatch further down in this same function).
     * `opt.features` is the ONE thing that now decides what an actual
     * compile's gate sees — `pcrec_compile()` no longer reads this
     * global at all (D19) — and it is fed the SAME resolved `fspec`, so a
     * bare `pcrec 'PATTERN'` invocation is unaffected: `opt.features`
     * carries `pcrec_default_features` ("std1") exactly as before, just
     * via the field a library caller can also set instead of this global. */
    {
        char ferr[256];
        const char *fspec = features ? features : pcrec_default_features;
        if (pcrec_enabled_set_spec(fspec, ferr, sizeof ferr) != 0) {
            cli_err("--features: %s", ferr);
            return 1;
        }
        opt.features = fspec;
    }
    /* [INLINE-C] stage 2 the invoker's code grant (cli.md §1.22), checked
     * here so a bad language is the option's error, not a compile's. */
    if (st.allow_code) {
        unsigned gm;
        char gerr[160];
        if (pcrec_code_grant_resolve(st.allow_code, &gm, gerr, sizeof gerr)) {
            cli_err("%s", gerr);
            return 1;
        }
    }
    /* The entry class decides the grant (F27): a mode that writes C takes
     * the invoker's, a describe mode opens every language. */
    opt.allow_code = cli_mode_class(modes) == CEC_DESCRIBE
                   ? pcrec_code_describe_grant() : st.allow_code;
    /* A `--pattern`'s code segments name the command line in `#line`
     * (inline_c.md §3.4); its column is the pattern's own. An
     * `--include-block` pattern names its fragment, and is judged against
     * the lines that reach it (stage 3, §5.2). */
    const PcrecEmitIn pin = { .bound = PCREC_PB_UNSTATED,
                              .callout_decls = st.callouts,
                              .ncallout_decls = st.ncallouts,
                              .code_file = st.block_file ? st.block_file
                                                         : "<command line>",
                              .code_line = st.block_file ? st.block_line : 1,
                              .code_col = st.block_file ? st.block_col : 1,
                              .code_esc = st.block_file ? st.block_esc != 0
                                                        : st.pattern_esc != 0,
                              .code_headers = st.code_headers,
                              .ncode_headers = st.ncode_headers,
                              .code_reach = st.block_reach,
#ifdef PCREC_HARNESS
                              /* the lever reaches the listing modes too, so
                               * `--emit-facts` shows a restored arm's
                               * `harness:` token (span_arms §3.7) */
                              .harness = &st.harness,
#endif
                              .code_origin = st.block_origin };

    /* [INLINE-C] stage 3 `--list-callouts FILE` (cli.md §2.15): the
     * reviewer's view, one row per site of each target. It composes with
     * no other mode, so it is answered first. */
    if (st.list_callouts) {
        if (modes & CLI_MODES_VS_LIST_CALLOUTS) {
            cli_err("--list-callouts is a separate query; use one "
                    "(it reads the .rxt file named by its own value)");
            return 1;
        }
        if (pattern || outpath || st.include_block) {
            cli_err("--list-callouts takes no pattern and no -o (it reads "
                    "the file named by its own value)");
            return 1;
        }
        CliState lc = st;
        lc.files = &st.list_callouts;
        lc.nfiles = 1;
        lc.allow_code = opt.allow_code;
        return compile_sources(&lc, NULL, 0);
    }

    /* [DD-13b.W1.2][REL-1.10] A FILE OPERAND VERSUS EVERY QUERY, CHECKED
     * HERE AND NOT AT THE COMPILE PATH. Each query mode below returns from
     * `main` on its own, so a conflict tested down beside the compile is a
     * conflict the query already won SILENTLY — `f.rxt --count-groups
     * --pattern a` would have counted the pattern's groups and ignored the
     * file. The test is one place, above all of them, and it names both
     * surfaces — and, per D118 addendum item (i), this is also where "a
     * positional operand in a query mode is an error" is enforced. */
    /* [ENG-TDFA] U4b: `--emit-facts` is the one query that reads a file
     * operand (it compiles one of its targets); its own block below
     * refuses the rest. */
    if (st.nfiles &&
        ((modes & CLI_MODES_VS_FILES & ~CMB(EMIT_FACTS)) || flavour)) {
        cli_err("a file operand COMPILES a .rxt file; it does not "
                        "compose with a query surface (--list-source READS "
                        "one)");
        return 1;
    }

    /* [DD-13b.W1.1] `--list-source` — the `.rxt` SOURCE dump (w1_impl
     * §1.8, docs/spec/rxt_format.md). A QUERY in --list-syntax's shape:
     * it reads a file, takes no pattern and no -o, and writes a TSV under
     * docs/spec/table_contract.md.
     *
     * IT IS THE SEAM. tests/harness/run.sh calls this once for a
     * head-bearing file and starts its own per-line loop at the `line`
     * column of the first `pattern` row, so the head is a byte range the
     * harness never parses and the head grammar has exactly ONE
     * implementation. That makes the `line` column load-bearing, which is
     * why it has a sabotage row of its own.
     *
     * A file with a head and NO pattern blocks is LEGAL and prints its
     * head rows with no `pattern` row among them — distinct, in exit
     * status and in stderr, from a call that FAILED. run.sh depends on
     * being able to tell those two apart. */
    if (list_source) {
        if (modes & CLI_MODES_VS_LIST_SOURCE) {
            cli_err("--list-source is a separate query; use one "
                            "(--list-source READS a .rxt file; a file "
                            "operand COMPILES one)");
            return 1;
        }
        if (pattern || outpath) {
            cli_err("--list-source takes no pattern and no -o "
                            "(it reads the file named by its own value)");
            return 1;
        }
        if (flavour && !(modes & CLI_MODES_FLAVOUR_APPLIES)) {
            cli_err("--flavour applies to --list-syntax, "
                            "--list-definitions and --explain only");
            return 1;
        }
        /* [DD-13b.W1.1 r46sem finding 24, FIXED] initialized at the call
         * site rather than left to `pcrec_rxt_source_parse`'s own
         * zeroing, which runs BEFORE the `calloc` that can fail — a
         * `calloc` failure returns NULL with `err->msg` already zeroed to
         * "" by that point, so this line prints a bare "pcrec: " with no
         * diagnostic text on out-of-memory. Zeroing here too costs
         * nothing and keeps this call site correct independent of
         * whichever side of its own `calloc` check the callee's own
         * zeroing sits on. */
        pcrec_error serr = { 0 };
        RxtSource *src = pcrec_rxt_source_parse(list_source, &serr, NULL);
        if (!src) {
            cli_err("%s", serr.msg);
            return 1;
        }
        char *text = pcrec_rxt_source_tsv(src);
        int lrc = cli_print_listing(text);
        pcrec_rxt_source_free(src);
        return lrc;
    }

    /* --probe-ask drives ONE doorway call and reports the cursor — the
     * check06 channel (§18.2's cursor rule). The doorway REFUSING the
     * construct is a normal, reportable outcome here (exit 0, outcome
     * column says so): probing is not compiling. Only a channel that could
     * not run at all exits nonzero, so the check can tell "measured a
     * refusal" from "measured nothing". */
    if (probe_want) {
        if (modes & CLI_MODES_VS_PATTERN_QUERY) {
            cli_err("--probe-ask is a separate query; use one");
            return 1;
        }
        if (outpath) {
            cli_err("--probe-ask takes no -o");
            return 1;
        }
        if (flavour && !(modes & CLI_MODES_FLAVOUR_APPLIES)) {
            cli_err("--flavour applies to --list-syntax and "
                            "--explain only");
            return 1;
        }
        /* [REL-1.10] CONSTRUCT is `--probe-ask`'s own second argument now
         * (D118 addendum item i), always set together with WANT at parse
         * time — no separate "needs a construct" check is reachable. */
        /* Two NULLs with different causes (R20/MOD07-1): a port that RAISED
         * fills perr, and gets the compile path's own error shape rather
         * than the usage sentence below — the operator's command line is
         * fine, their pattern is not. */
        pcrec_error perr;
        char *line = pcrec_probe_ask(probe_want, probe_construct, &perr);
        if (!line && perr.msg[0]) {
            cli_err("--probe-ask: %s (pattern offset %zu)",
                    perr.msg, perr.pos);
            return 1;
        }
        if (!line) {
            /* [REVW.4] wave 4: the WANT vocabulary is `src/dump/
             * syntax_dump.c`'s own table — the same one `pcrec_probe_ask`
             * parses against — rendered with its last comma replaced by
             * "or" so the sentence reads as it always has. */
            char wants[128];
            pcrec_probe_want_names(wants, sizeof wants);
            char *lastc = strrchr(wants, ',');
            cli_err("--probe-ask: WANT must be %.*s%s%s, and the construct "
                            "must reach a doorway (start with '\\', '(?', "
                            "'(*' or '[' — except '(?:', which the base "
                            "grammar answers before any doorway is "
                            "consulted)",
                    lastc ? (int)(lastc - wants) : (int)strlen(wants), wants,
                    lastc ? " or" : "", lastc ? lastc + 1 : "");
            return 1;
        }
        fputs(line, stdout);
        free(line);
        return 0;
    }

    /* [M4.5c] DD-8's listing. Shaped like --count-groups: it runs the REAL
     * pipeline (nothing less could honestly describe the emitted program) and
     * prints, taking no -o and writing no C. A pattern pcrec refuses is
     * refused here with pcrec_compile's exact diagnostic. */
    if (emit_ir) {
        if (modes & CLI_MODES_VS_PATTERN_QUERY) {
            cli_err("--emit-ir is a separate query; use one");
            return 1;
        }
        if (outpath) {
            cli_err("--emit-ir takes no -o (it prints the "
                            "listing, not C)");
            return 1;
        }
        if (!pattern) {
            cli_err("--emit-ir needs a pattern");
            return 1;
        }
        {
            pcrec_error err;
            char *text = pcrec_emit_ir(pattern, &opt, &pin, &err);
            if (!text) {
                cli_err("%s (pattern offset %zu)",
                        err.msg, err.pos);
                return 1;
            }
            fputs(text, stdout);
            free(text);
            return 0;
        }
    }

    /* [PATFACTS] the pattern-facts record's listing (docs/spec/
     * facts_listing.md). Shaped like --emit-ir: it runs the REAL pipeline —
     * one ordinary compile per listed encoding — and prints, taking no -o
     * and writing no C. A pattern pcrec refuses is refused here with
     * pcrec_compile's exact diagnostic. */
    if (emit_facts) {
        int encs[8], nenc = 0;
        if (modes & CLI_MODES_VS_EMIT_FACTS) {
            cli_err("--emit-facts is a separate query; use one");
            return 1;
        }
        if (flavour && !(modes & CLI_MODES_FLAVOUR_APPLIES)) {
            cli_err("--flavour applies to --list-syntax and "
                            "--explain only");
            return 1;
        }
        if (outpath) {
            cli_err("--emit-facts takes no -o (it prints the "
                            "listing, not C)");
            return 1;
        }
        if (!pattern && !st.nfiles) {
            cli_err("--emit-facts needs a pattern");
            return 1;
        }
        for (const char *p = emit_facts; *emit_facts; ) {
            const char *q = strchr(p, ',');
            size_t n = q ? (size_t)(q - p) : strlen(p);
            char name[64];
            pcrec_options t = opt;
            if (n == 0 || n >= sizeof name) {
                cli_err("--emit-facts=: an empty or overlong encoding "
                                "name in '%s'", emit_facts);
                return 1;
            }
            if (nenc == (int)(sizeof encs / sizeof encs[0])) {
                cli_err("--emit-facts=: at most %d encodings",
                        (int)(sizeof encs / sizeof encs[0]));
                return 1;
            }
            memcpy(name, p, n);
            name[n] = 0;
            if (set_encoding(&t, name) != 0) return 1;
            encs[nenc++] = t.encoding;
            if (!q) break;
            p = q + 1;
        }
        if (st.nfiles) {
            if (cli_file_owns_decls(&st)) return 1;
            CliState lf = st;
            lf.allow_code = opt.allow_code;
            return compile_sources(&lf, encs, nenc);
        }
        {
            pcrec_error err;
            char *text = pcrec_emit_facts(pattern, &opt, NULL, &pin, encs,
                                          nenc, &err);
            if (!text) {
                cli_err("%s (pattern offset %zu)",
                        err.msg, err.pos);
                return 1;
            }
            fputs(text, stdout);
            free(text);
            return 0;
        }
    }

    if (count_groups) {
        if (modes & CLI_MODES_VS_COUNT_GROUPS) {
            cli_err("--count-groups is a separate query; use one");
            return 1;
        }
        if (outpath) {
            cli_err("--count-groups takes no -o");
            return 1;
        }
        if (flavour && !(modes & CLI_MODES_FLAVOUR_APPLIES)) {
            cli_err("--flavour applies to --list-syntax and "
                            "--explain only");
            return 1;
        }
        if (!pattern) {
            cli_err("--count-groups needs a pattern");
            return 1;
        }
        /* [INLINE-C] 1b the group count reads no attribute, so a numbered
         * callout's declaration has nothing to apply to here: refused rather
         * than silently dropped (cli.md §1.21). */
        if (st.ncallouts) {
            cli_err("--callout applies to a compile, --emit-ir and "
                    "--emit-facts; --count-groups reads no callout attribute");
            return 1;
        }
        pcrec_error err;
        /* [VLOOKBEHIND] stage 2: the resolved gate is HANDED OVER (the
         * route drives the compile's front half, which reads only
         * `opt.features`, never the global installed above). */
        int n = pcrec_count_groups(pattern, opt.features, &err);
        if (n < 0) {
            cli_err("%s (pattern offset %zu)", err.msg, err.pos);
            return 1;
        }
        printf("%d\n", n);
        return 0;
    }

    /* [FINDINGS] B2 THE ANALYSIS LISTINGS (docs/spec/findings.md §8): two
     * members of the registry-query relation — no pattern, no -o, one query
     * at a time — dispatched here, ahead of that block, because they are the
     * two whose `-I` list this function must free. `--list-analysis`'s
     * value is a bundle NAME when it matches the name grammar (no `/`, no
     * `.`), and a `.rxt` FILE otherwise: the per-target view [r2 M-S8]. */
    if (st.list_analyses || st.list_analysis) {
        char *v = NULL;
        pcrec_error lerr = { 0 };
        if (cli_modes_count(modes & CLI_MODES_REGISTRY_QUERY) > 1 ||
            (modes & ~CLI_MODES_REGISTRY_QUERY)) {
            cli_err("%s is a separate query; use one",
                    st.list_analyses ? "--list-analyses" : "--list-analysis");
            return 1;
        }
        if (pattern || outpath || flavour) {
            cli_err("%s takes no pattern, no -o and no --flavour",
                    st.list_analyses ? "--list-analyses" : "--list-analysis");
            return 1;
        }
        if (st.list_analyses)
            v = pcrec_find_list_names();
        else if (st.list_view)
            v = pcrec_find_list_view(st.list_analysis, st.libdirs,
                                     st.list_view, &lerr);
        else if (pcrec_ks_classify(pcrec_ks_analysis.list_classify,
                                   st.list_analysis) == KS_REQ_NAME)
            v = pcrec_find_list_name(st.list_analysis, st.libdirs, &lerr);
        else
            v = pcrec_find_list_file(st.list_analysis, st.libdirs,
                                     st.opt.analysis, &lerr);
        if (!v && lerr.msg[0]) {
            cli_err("%s", lerr.msg);
            return 1;
        }
        return cli_print_listing(v);
    }

    /* [MEASURE-SET] M0 THE MEASUREMENT-SET LISTINGS (docs/spec/measures.md
     * §6): the analysis listings' shape and position. */
    if (st.list_measurements) {
        char *v;
        pcrec_error lerr = { 0 };
        if (cli_modes_count(modes & CLI_MODES_REGISTRY_QUERY) > 1 ||
            (modes & ~CLI_MODES_REGISTRY_QUERY)) {
            cli_err("--list-measurements is a separate query; use one");
            return 1;
        }
        if (pattern || outpath || flavour) {
            cli_err("--list-measurements takes no pattern, no -o and no --flavour");
            return 1;
        }
        v = pcrec_meas_list(*st.list_measurements ? st.list_measurements : NULL,
                            st.libdirs, st.list_view, &lerr);
        if (!v) {
            cli_err("%s", lerr.msg);
            return 1;
        }
        fputs(v, stdout);
        free(v);
        return 0;
    }

    /* Syntax queries answer from the registry and compile nothing, so they take
     * neither a pattern nor -o. They are checked before the pattern/-o
     * requirement and reject a mixed invocation rather than silently ignoring
     * half of it. */
    if (modes & CLI_MODES_REGISTRY_QUERY) {
        /* THE SECOND RELATION (see the mode table): at most one of these
         * eight co-equal flags, which is a different question from "is some
         * OTHER mode active" and keeps its own shape by ruling. */
        if (cli_modes_count(modes & CLI_MODES_REGISTRY_QUERY) > 1) {
            cli_err("--list-syntax, --list-definitions, --list-verbs, "
                            "--list-families, --list-axes, --list-limits, --list-cpu-targets, "
                            "--list-schema, "
                            "--list-analyses, --list-analysis "
                            "and --explain are separate queries; use one");
            return 1;
        }
        if (pattern || outpath) {
            /* Exactly one is set here — the count relation above returned
             * otherwise — so the FIRST active mode in table order IS it, and
             * the table's order is the hand ladder's order. */
            cli_err("%s takes no pattern and no -o",
                    cli_mode_name(modes & CLI_MODES_REGISTRY_QUERY));
            return 1;
        }
        /* --list-verbs has no flavour axis: the verb tables record what libpcre2
         * accepts, and there is exactly one PCRE2. When SR-7 adds a flavour that
         * genuinely differs here, this is where it grows one.
         *
         * [M6.6.2 wave F] --list-families has none EITHER, and for a reason of
         * its own rather than by inheritance: a family is a grouping OF rows,
         * so filtering its members by flavour would print families whose
         * membership silently depends on the filter -- and `built`, which this
         * view ANDs over the members, would then mean something different per
         * invocation. When SR-7 lands, the honest shape is a flavour filter
         * applied to the members with the family line stating it.
         *
         * [CHK-2] --list-axes has none either, and for --list-verbs'/
         * --list-families' reason rather than a new one: it reports what THIS
         * BUILD of pcrec (one flavour's worth of machinery, always) thinks its
         * own axes are, never a claim about a flavour's syntax.
         *
         * [DD-11.2] --list-definitions DOES take --flavour, and joins
         * --list-syntax/--explain below rather than this exclusion list —
         * r43 K6's ruling, reversing the first design pass's "no": it walks
         * the SAME RegRows --list-syntax does, and an unfiltered dump would
         * print a definition for a construct --list-syntax --flavour=X says
         * does not exist under that flavour.
         *
         * [LIM-1] --list-limits joins --list-axes' reason exactly: it
         * reports what THIS BUILD's own limits.def says, never a claim
         * about a flavour's syntax — a numeric limit has no flavour axis
         * at all. */
        if (flavour && !(modes & CLI_MODES_FLAVOUR_APPLIES)) {
            cli_err("--flavour applies to --list-syntax, "
                            "--list-definitions and --explain only");
            return 1;
        }
        if (list_verbs)
            return cli_print_listing(pcrec_syntax_verbs());
        if (list_families)
            return cli_print_listing(pcrec_syntax_families());
        if (list_axes)
            return cli_print_listing(pcrec_axes_tsv());
        if (list_cpu_targets)
            return cli_print_listing(pcrec_cpu_targets_tsv());
        if (list_limits)
            return cli_print_listing(pcrec_limits_tsv());
        /* [DD-13b.W23.1] --list-schema joins --list-axes'/--list-limits'
         * no-flavour reason rather than a new one: it reports what THIS
         * BUILD's own `rxt_schema.def` says about the `.rxt` FORMAT, which
         * has no flavour axis at all — a flavour is a PATTERN-syntax
         * dialect (SR-7), and the file format that carries a pattern is
         * the same file format whichever dialect the pattern is in. */
        if (list_schema)
            return cli_print_listing(pcrec_rxt_schema_tsv());
        unsigned fl = 0;
        if (flavour && !(fl = pcrec_flavour_by_name(flavour))) {
            /* [REVW.4] wave 4: the name comes from the same table
             * `pcrec_flavour_by_name` just failed against, so the refusal
             * cannot name a vocabulary the lookup does not have. The
             * SENTENCE still says "only", because there is still exactly
             * one row; SR-7's second flavour is the D80 event that rewords
             * it, and it will be unable to land without noticing. */
            char flavs[128];
            pcrec_flavour_names(flavs, sizeof flavs);
            cli_err("unknown flavour '%s' (only '%s' exists; "
                            "more arrive with SR-7)", flavour, flavs);
            return 1;
        }
        if (list_definitions)
            return cli_print_listing(pcrec_definitions_tsv(fl));
        int ndissent = 0;
        pcrec_error eerr = { .msg = { 0 }, .pos = 0 };
        char *text = list_syntax ? pcrec_syntax_tsv(fl)
                                 : pcrec_syntax_explain(explain, fl, &ndissent,
                                                        &eerr);
        /* A DOORWAY THAT RAISED (R20/MOD07-1), not a query nothing matches:
         * an enabled module port parsed the query text for real and that
         * parse failed. Same shape a compile error gets, so an operator who
         * has seen one recognises the other. */
        if (!text && eerr.msg[0]) {
            cli_err("--explain: %s (pattern offset %zu)",
                    eerr.msg, eerr.pos);
            return 1;
        }
        if (!text && list_syntax) return cli_print_listing(NULL);
        if (!text) {
            /* --explain only: nothing matched */
            cli_err("no construct matches '%s' — it is either "
                            "base syntax or not a construct pcrec knows",
                    explain);
            return 1;
        }
        fputs(text, stdout);
        free(text);
        /* EXIT 3 IS A DISSENT (MOD-0.7): --explain prints the registry's
         * declared attribution beside the live doorway's answer and compares
         * them per row. A disagreement is a DEFECT SURFACED, not a bad
         * question, and a script must be able to tell the two apart — exit 1
         * already means "your query could not be answered", and every other
         * misuse of this CLI is exit 1 too. The full answer still goes to
         * stdout; the failing rows carry `agree  DISSENT: <clause>: …`. */
        if (ndissent > 0) {
            /* the VERB agrees too (R20/MOD07-9): "1 row DISAGREES", "2 rows
             * DISAGREE". The old form pluralized only the noun. */
            cli_err("--explain: %d row%s DISAGREE%s with the live "
                            "doorway (see the 'agree' lines) — this is a pcrec "
                            "defect, not a bad query",
                    ndissent, ndissent == 1 ? "" : "s",
                    ndissent == 1 ? "S" : "");
            return 3;
        }
        return 0;
    }
    if (flavour && !(modes & CLI_MODES_FLAVOUR_APPLIES)) {
        cli_err("--flavour applies to --list-syntax and "
                        "--explain only");
        return 1;
    }

    /* [DD-13b.W1.2][REL-1.10] ONE OR MORE FILE OPERANDS — COMPILE FROM
     * `.rxt` SOURCE(S) (D118, the retired `--source FILE`'s own mechanism).
     *
     * It is a COMPILE MODE, not a query: it takes `-o` and honours every
     * compile flag. The one thing it refuses beside a query is `--pattern`
     * (checked above, before any query could return), because a source
     * file IS the pattern (or several) and accepting both would leave
     * "which one did I build" answerable two ways. `--target` and
     * `--lib-path` are meaningful only with it. */
    if (st.nfiles) {
        /* the query conflict, and the --pattern-combining conflict, were
         * both refused above before any query could return or any file was
         * read; what is left is this mode's own one requirement. */
        if (cli_file_owns_decls(&st)) return 1;
        if (!outpath) {
            cli_err("compiling from a file needs -o: a FILE for "
                            "one target total, an existing DIRECTORY for "
                            "several (which writes <dir>/<prefix>.c and .h "
                            "per target), or '-' for one target on stdout");
            return 1;
        }
        {
            int rc = compile_sources(&st, NULL, 0);
            return rc;
        }
    }
    if (!pattern || !outpath) {
        cli_err("--pattern and -o are required (a positional "
                        "operand is a FILE now, never a pattern — see "
                        "--pattern)");
        usage(stderr);
        return 1;
    }

    int to_stdout = !strcmp(outpath, "-");
    char *hpath = NULL;
    if (!to_stdout) {
        size_t len = strlen(outpath);
        hpath = malloc(len + 3);
        if (!hpath) { perror("malloc"); return 1; }
        strcpy(hpath, outpath);
        if (len > 2 && !strcmp(hpath + len - 2, ".c")) strcpy(hpath + len - 2, ".h");
        else strcat(hpath, ".h");
        opt.header_name = base_name(hpath);
    }

    pcrec_output out;
    pcrec_error err;
#ifdef PCREC_HARNESS
    const PcrecHarnessOptions *hopt = &st.harness;
#else
    const PcrecHarnessOptions *hopt = NULL;
#endif
    /* [INLINE-C] 1b declarations, and stage 2's code position and headers,
     * ride the driver's emission input; with none of them the compile is
     * the plain entry's, unchanged. */
    PcrecEmitIn cin = pin;
    cin.harness = hopt;
    if (st.ncallouts || st.allow_code || st.ncode_headers || st.block_origin
            ? pcrec_compile_in(pattern, &opt, &cin, &out, &err) != 0
#ifdef PCREC_HARNESS
            : pcrec_harness_compile(pattern, &opt, hopt, &out, &err) != 0) {
#else
            : pcrec_compile(pattern, &opt, &out, &err) != 0) {
#endif
        cli_err("%s (pattern offset %zu)", err.msg, err.pos);
        free(hpath);
        return 1;
    }

    int rc = 0;
    if (to_stdout) {
        fputs(out.c_src, stdout);
    } else {
        if (write_file(outpath, out.c_src) != 0 ||
            write_file(hpath, out.h_src) != 0)
            rc = 1;
    }
    pcrec_output_free(&out);
    free(hpath);
    return rc;
}
