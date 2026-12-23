/* main.c -- pcrec-analyze CLI (design.md §10.2's four command forms).
 * Ported 1:1 from scripts/pcrec_analyze.py's argparse wiring + main();
 * see analyze.h's header comment and docs/dev/lanes/findb6_report.md.
 */
#include "analyze.h"
#include "../shared/ks_name.h"
#include "../shared/sha256.h"

#include <errno.h>
#include <stdlib.h>
#include <string.h>

/* What a scan counts when `--scan` is not given: exactly what pcrec reads
 * from it (K230). `bigram` is named or it is not written. */
#define DEFAULT_SCAN "freq"

static void usage(FILE *f)
{
    fputs("usage: pcrec-analyze --name NAME --retrieved DATE [options] [FILE | -]\n"
          "       pcrec-analyze --merge --name NAME [--bytes N] [--sha256 H] PART.rxt...\n"
          "       pcrec-analyze --check BUNDLE.rxt [FILE | -]\n"
          "       pcrec-analyze --digest-only [FILE | -]\n"
          "       pcrec-analyze --dump-doc [FILE | -]\n"
          "  Counts the bytes of a sample text (FILE, or stdin) and prints an\n"
          "  analysis bundle that `pcrec --analysis NAME` reads.\n"
          "  --name NAME       the analysis's name: a lowercase letter, then lowercase\n"
          "                    letters, digits, '_' or '-'; save the output as NAME.rxt\n"
          "  --retrieved DATE  when the sample was taken (there is no clock here)\n"
          "  --scan LIST       what to count, comma-separated: freq (bytes),\n"
          "                    cpfreq (UTF-8 code points), bigram (byte pairs).\n"
          "                    Default: " DEFAULT_SCAN ". pcrec does NOT read bigram\n"
          "                    yet and refuses a bundle that holds one\n"
          "  --source X, --url U, --ref R, --license L\n"
          "  --fidelity verbatim|adapted|synthesized, --adaptation TEXT\n"
          "                    provenance written into the bundle, one line each;\n"
          "                    adapted and synthesized need --adaptation\n"
          "  --shard K/N       count part K of N of FILE (join with --merge)\n"
          "  --merge           join the parts of ONE file: all its shards, or one scan\n"
          "                    kind per part. Its size and digest come from the parts;\n"
          "                    --bytes and --sha256 check them against yours\n"
          "  -h, --help        this help\n"
          "  pcrec also refuses an analysis that counted nothing (an empty input, or\n"
          "  an empty shard on its own) and one over its size limits (more than 1 MiB,\n"
          "  reachable with cpfreq over tens of thousands of different characters).\n"
          "Example:\n"
          "  mkdir -p d\n"
          "  pcrec-analyze --name mytext --retrieved 2026-12-23 sample.txt > d/mytext.rxt\n"
          "  pcrec -I d --analysis mytext -o m.c --pattern 'NULL\\)'\n",
          f);
}

typedef struct {
    const char *name, *retrieved, *scan, *source, *url, *ref, *license;
    const char *fidelity, *adaptation, *shard, *file;
} ScanArgs;

/* ---------------------------------------------------------------------
 * What the compiler would refuse is refused HERE (K230): a bundle this tool
 * writes with rc 0 loads in pcrec, or usage() names the exception. The name
 * rule is the compiler's own (shared/ks_name.h); the provenance rules are
 * docs/spec/rxt_format.md §1.9's, held to the compiler's by the table in
 * tests/findings/run_findings_tests.sh §16. Both write a message and return
 * 1 when the value is refused.
 * --------------------------------------------------------------------- */

static int name_refused(const char *name)
{
    if (pcrec_ks_name_ok(name, strlen(name))) return 0;
    fprintf(stderr,
            "pcrec-analyze: --name '%s': an analysis name is a lowercase letter, then "
            "lowercase letters, digits, '_' or '-'\n", name);
    return 1;
}

/* The provenance fields a caller or a part supplies, in one order. */
enum { F_SOURCE, F_RETRIEVED, F_URL, F_REF, F_LICENSE, F_FIDELITY, F_ADAPTATION, NFIELDS };
static const char *const FIELD_NAMES[NFIELDS] = {
    "source", "retrieved", "url", "ref", "license", "fidelity", "adaptation",
};

/* Is `v`, without the blanks around it (which the compiler's reader drops),
 * exactly `want`? */
static int trimmed_is(const char *v, const char *want)
{
    size_t n;
    v += strspn(v, " \t");
    n = strlen(v);
    while (n && (v[n - 1] == ' ' || v[n - 1] == '\t')) n--;
    return n == strlen(want) && !strncmp(v, want, n);
}

static int fields_refused(const char *const v[NFIELDS])
{
    for (int f = 0; f < NFIELDS; f++) {
        if (!v[f]) continue;
        if (trimmed_is(v[f], "")) {
            fprintf(stderr, "pcrec-analyze: '%s' needs a value\n", FIELD_NAMES[f]);
            return 1;
        }
        if (strpbrk(v[f], "\r\n")) {
            fprintf(stderr, "pcrec-analyze: '%s' must be one line\n", FIELD_NAMES[f]);
            return 1;
        }
    }
    if (!v[F_RETRIEVED]) {
        fprintf(stderr, "pcrec-analyze: 'retrieved' is missing\n");
        return 1;
    }
    if (v[F_FIDELITY] && !trimmed_is(v[F_FIDELITY], "verbatim")) {
        if (!trimmed_is(v[F_FIDELITY], "adapted") && !trimmed_is(v[F_FIDELITY], "synthesized")) {
            fprintf(stderr,
                    "pcrec-analyze: --fidelity: invalid choice '%s' "
                    "(choose from verbatim, adapted, synthesized)\n", v[F_FIDELITY]);
            return 1;
        }
        if (!v[F_ADAPTATION]) {
            fprintf(stderr, "pcrec-analyze: --fidelity %s needs --adaptation\n", v[F_FIDELITY]);
            return 1;
        }
    }
    if (v[F_ADAPTATION] && trimmed_is(v[F_ADAPTATION], "|")) {
        fprintf(stderr, "pcrec-analyze: 'adaptation' may not be a lone '|'\n");
        return 1;
    }
    if (v[F_SOURCE] && trimmed_is(v[F_SOURCE], "authored") && (v[F_URL] || v[F_REF])) {
        fprintf(stderr, "pcrec-analyze: 'source authored' takes no url and no ref\n");
        return 1;
    }
    return 0;
}

/* The end of every form that prints: a write that failed (a full disk) left a
 * cut file, which is never rc 0. */
static int output_done(void)
{
    if (fflush(stdout) == 0 && !ferror(stdout)) return 0;
    fprintf(stderr, "pcrec-analyze: writing the output failed: %s\n", strerror(errno));
    return 2;
}

static int cannot_read(const char *path)
{
    fprintf(stderr, "pcrec-analyze: %s: %s\n", path ? path : "-", strerror(errno));
    return 2;
}

/* ---------------------------------------------------------------------
 * Command: scan (the default form)
 * --------------------------------------------------------------------- */

static int cmd_scan(const ScanArgs *a)
{
    const char *const fields[NFIELDS] = {
        [F_SOURCE] = a->source, [F_RETRIEVED] = a->retrieved, [F_URL] = a->url,
        [F_REF] = a->ref, [F_LICENSE] = a->license, [F_FIDELITY] = a->fidelity,
        [F_ADAPTATION] = a->adaptation,
    };
    if (name_refused(a->name) || fields_refused(fields)) return 2;

    const char *scan_arg = a->scan ? a->scan : DEFAULT_SCAN;
    int req_freq = 0, req_cpfreq = 0, req_bigram = 0;

    {
        char buf[512];
        strncpy(buf, scan_arg, sizeof(buf) - 1);
        buf[sizeof(buf) - 1] = '\0';
        char *p = buf;
        while (*p) {
            while (*p == ',') p++;
            if (!*p) break;
            char *s = p;
            while (*p && *p != ',') p++;
            char save = *p;
            *p = '\0';
            char *tok = s;
            while (*tok == ' ') tok++;
            char *end = tok + strlen(tok);
            while (end > tok && end[-1] == ' ') *--end = '\0';
            if (*tok) {
                Kind k;
                if (pcrec_analyze_kind_from_name(tok, &k) != 0) {
                    fprintf(stderr, "pcrec-analyze: unknown --scan kind '%s'\n", tok);
                    return 2;
                }
                if (k == KIND_FREQ) req_freq = 1;
                else if (k == KIND_CPFREQ) req_cpfreq = 1;
                else req_bigram = 1;
            }
            *p = save;
        }
    }

    long shard_k = 0, shard_n = 0;
    int has_shard = 0;
    char shard_text[48];
    if (a->shard) {
        int used = 0;
        if (sscanf(a->shard, "%ld/%ld%n", &shard_k, &shard_n, &used) != 2 || a->shard[used] ||
            shard_n < 1 || shard_k < 1 || shard_k > shard_n) {
            fprintf(stderr, "pcrec-analyze: shard '%s' is not K/N with 1 <= K <= N\n", a->shard);
            return 2;
        }
        has_shard = 1;
        snprintf(shard_text, sizeof(shard_text), "%ld/%ld", shard_k, shard_n);
    }

    int is_stdin = (a->file == NULL || !strcmp(a->file, "-"));
    if (has_shard && is_stdin) {
        fprintf(stderr, "pcrec-analyze: --shard cannot be used with stdin (design.md §10.4)\n");
        return 2;
    }

    unsigned char *data;
    size_t data_len;
    if (read_whole_file(a->file, &data, &data_len) != 0) return cannot_read(a->file);

    /* `bytes` and `sha256` name the exemplar FILE, in a part too: a part
     * says which file it is a part of, --merge joins only parts that agree,
     * and a part on its own is a bundle the compiler reads. */
    size_t fs, fe, bs, be, cs, ce;
    char sha_hex[65];
    pcrec_sha256_hex(data, data_len, sha_hex);
    if (has_shard) {
        freq_shard_range(data_len, shard_k, shard_n, &fs, &fe);
        bigram_shard_range(data_len, shard_k, shard_n, &bs, &be);
        cpfreq_shard_range(data, data_len, shard_k, shard_n, &cs, &ce);
    } else {
        fs = bs = cs = 0;
        fe = be = ce = data_len;
    }

    /* design.md §10.2: classification always reads the code-point-aligned
     * window, so a sharded cut that splits a UTF-8 sequence never reads
     * "bytes" for what is really the middle of valid UTF-8. */
    const char *encoding = classify_encoding(data + cs, ce - cs);

    CpTable cp_scanned;
    cp_table_init(&cp_scanned);
    if (req_cpfreq) {
        size_t bad_pos = 0;
        if (!utf8_decode_strict(data + cs, ce - cs, &cp_scanned, &bad_pos)) {
            fprintf(stderr,
                    "pcrec-analyze: --scan cpfreq requires valid UTF-8 input (R26); "
                    "decode failed at byte offset %zu\n",
                    cs + bad_pos);
            return 2;
        }
    }

    Bundle bd;
    bundle_init(&bd);
    if (has_shard) bd.shard = shard_text;

    if (req_freq) {
        KindBlock *b = &bd.blocks[KIND_FREQ];
        b->present = 1;
        for (size_t i = fs; i < fe; i++) kind_block_add_freq(b, data[i], 1);
        strncpy(b->encoding, encoding, sizeof(b->encoding) - 1);
    }
    if (req_cpfreq) {
        KindBlock *b = &bd.blocks[KIND_CPFREQ];
        b->present = 1;
        b->cp = cp_scanned; /* ownership transfer */
        strncpy(b->encoding, encoding, sizeof(b->encoding) - 1);
    } else {
        cp_table_free(&cp_scanned);
    }
    if (req_bigram) {
        KindBlock *b = &bd.blocks[KIND_BIGRAM];
        b->present = 1;
        for (size_t i = bs; i + 1 < be; i++) kind_block_add_bigram(b, data[i], data[i + 1], 1);
        strncpy(b->encoding, encoding, sizeof(b->encoding) - 1);
    }

    for (int i = 0; i < KIND__COUNT; i++) {
        KindBlock *b = &bd.blocks[i];
        if (!b->present) continue;
        b->source = strdup(a->source ? a->source : "exemplar");
        if (a->retrieved) b->retrieved = strdup(a->retrieved);
        if (a->url) b->url = strdup(a->url);
        if (a->ref) b->ref = strdup(a->ref);
        if (a->license) b->license = strdup(a->license);
        if (a->fidelity) b->fidelity = strdup(a->fidelity);
        if (a->adaptation) b->adaptation = strdup(a->adaptation);
        b->have_bytes = 1;
        b->bytes_val = (long long)data_len;
        b->have_sha256 = 1;
        memcpy(b->sha256_val, sha_hex, sizeof(sha_hex));
    }

    render_bundle(stdout, a->name, &bd);
    return output_done();
}

/* ---------------------------------------------------------------------
 * Command: --digest-only
 * --------------------------------------------------------------------- */

static int cmd_digest_only(const char *file)
{
    unsigned char *data;
    size_t len;
    if (read_whole_file(file, &data, &len) != 0) return cannot_read(file);
    char hex[65];
    pcrec_sha256_hex(data, len, hex);
    printf("bytes %zu\n", len);
    printf("sha256 %s\n", hex);
    return output_done();
}

/* ---------------------------------------------------------------------
 * Command: --merge
 * --------------------------------------------------------------------- */

/* What the parts of one kind have said so far. */
typedef struct {
    char *field[NFIELDS];
    int encoding; /* encoding_class: the larger of the parts' */
} MergeAcc;

/* Joins the parts of ONE exemplar file: its shards, one part per scan kind,
 * or both. Every part names the file by size and digest, so parts of
 * different files are refused, and each kind's joined rows must count the
 * whole file exactly once. `--bytes`/`--sha256` are the caller's own digest
 * of the file, compared with the parts'. */
static int cmd_merge(const char *name, char **parts, int nparts, const char *bytes_opt,
                      const char *sha256_opt)
{
    if (name_refused(name)) return 2;
    if (nparts == 0) {
        fprintf(stderr, "pcrec-analyze: --merge needs at least one PART.rxt\n");
        return 2;
    }

    Bundle merged;
    bundle_init(&merged);
    MergeAcc acc[KIND__COUNT];
    memset(acc, 0, sizeof(acc));
    int have_file = 0;
    long long file_bytes = 0;
    char file_sha256[65] = "";

    for (int pi = 0; pi < nparts; pi++) {
        unsigned char *text;
        size_t tlen;
        if (read_whole_file(parts[pi], &text, &tlen) != 0) return cannot_read(parts[pi]);
        Bundle part;
        char *err = NULL;
        if (parse_bundle((const char *)text, tlen, &part, &err) != 0) {
            fprintf(stderr, "pcrec-analyze: %s: %s\n", parts[pi], err ? err : "parse error");
            return 2;
        }
        for (int k = 0; k < KIND__COUNT; k++) {
            KindBlock *pk = &part.blocks[k];
            if (!pk->present) continue;

            if (!pk->have_bytes || !pk->have_sha256) {
                fprintf(stderr,
                        "pcrec-analyze: --merge: %s: its '%s' block does not name its file "
                        "(no 'bytes' or no 'sha256'); count the part again\n",
                        parts[pi], pcrec_analyze_kind_name((Kind)k));
                return 2;
            }
            if (!have_file) {
                have_file = 1;
                file_bytes = pk->bytes_val;
                memcpy(file_sha256, pk->sha256_val, sizeof(file_sha256));
            } else if (file_bytes != pk->bytes_val || strcmp(file_sha256, pk->sha256_val) != 0) {
                fprintf(stderr,
                        "pcrec-analyze: --merge: %s: not a part of the same file as the parts "
                        "before it ('bytes' or 'sha256' differs)\n", parts[pi]);
                return 2;
            }

            int enc = encoding_class(pk->encoding);
            if (enc < 0) {
                fprintf(stderr, "pcrec-analyze: --merge: %s: encoding '%s' is not ascii, utf8 or bytes\n",
                        parts[pi], pk->encoding);
                return 2;
            }
            if (enc > acc[k].encoding) acc[k].encoding = enc;

            kind_block_merge_from(&merged.blocks[k], pk);

            const char *const vals[NFIELDS] = {
                [F_SOURCE] = pk->source, [F_RETRIEVED] = pk->retrieved, [F_URL] = pk->url,
                [F_REF] = pk->ref, [F_LICENSE] = pk->license, [F_FIDELITY] = pk->fidelity,
                [F_ADAPTATION] = pk->adaptation,
            };
            for (int f = 0; f < NFIELDS; f++) {
                if (!vals[f]) continue;
                if (!acc[k].field[f]) acc[k].field[f] = strdup(vals[f]);
                else if (strcmp(acc[k].field[f], vals[f]) != 0) {
                    fprintf(stderr,
                            "pcrec-analyze: --merge: parts disagree on provenance '%s' for kind '%s'\n",
                            FIELD_NAMES[f], pcrec_analyze_kind_name((Kind)k));
                    return 2;
                }
            }
        }
    }

    if (bytes_opt) {
        char *end;
        long long want = strtoll(bytes_opt, &end, 10);
        if (end == bytes_opt || *end || !have_file || want != file_bytes) {
            fprintf(stderr, "pcrec-analyze: --merge: the parts are of a file of %lld bytes, not --bytes %s\n",
                    file_bytes, bytes_opt);
            return 2;
        }
    }
    if (sha256_opt && strcmp(sha256_opt, file_sha256) != 0) {
        fprintf(stderr, "pcrec-analyze: --merge: the parts are of a file with sha256 %s, not --sha256 %s\n",
                file_sha256, sha256_opt);
        return 2;
    }

    for (int k = 0; k < KIND__COUNT; k++) {
        KindBlock *b = &merged.blocks[k];
        if (!b->present) continue;
        if (fields_refused((const char *const *)acc[k].field)) return 2;
        uint64_t counted = kind_block_input_size(b, (uint64_t)file_bytes);
        if (counted != (uint64_t)file_bytes) {
            fprintf(stderr,
                    "pcrec-analyze: --merge: the parts' '%s' rows count %llu bytes of a file of %lld "
                    "(a part is missing, or given twice)\n",
                    pcrec_analyze_kind_name((Kind)k), (unsigned long long)counted, file_bytes);
            return 2;
        }
        b->source = acc[k].field[F_SOURCE];
        b->retrieved = acc[k].field[F_RETRIEVED];
        b->url = acc[k].field[F_URL];
        b->ref = acc[k].field[F_REF];
        b->license = acc[k].field[F_LICENSE];
        b->fidelity = acc[k].field[F_FIDELITY];
        b->adaptation = acc[k].field[F_ADAPTATION];
        snprintf(b->encoding, sizeof(b->encoding), "%s", encoding_class_name(acc[k].encoding));
        b->have_bytes = 1;
        b->bytes_val = file_bytes;
        b->have_sha256 = 1;
        memcpy(b->sha256_val, file_sha256, sizeof(file_sha256));
    }

    render_bundle(stdout, name, &merged);
    return output_done();
}

/* ---------------------------------------------------------------------
 * Command: --check
 * --------------------------------------------------------------------- */

static int cmd_check(const char *bundle_path, const char *file)
{
    FILE *probe = fopen(bundle_path, "rb");
    if (!probe) {
        fprintf(stderr, "pcrec-analyze: --check: %s not found\n", bundle_path);
        return 2;
    }
    fclose(probe);

    unsigned char *btext;
    size_t blen;
    if (read_whole_file(bundle_path, &btext, &blen) != 0) {
        fprintf(stderr, "pcrec-analyze: --check: cannot read %s\n", bundle_path);
        return 2;
    }
    Bundle bd;
    char *err = NULL;
    if (parse_bundle((const char *)btext, blen, &bd, &err) != 0) {
        fprintf(stderr, "pcrec-analyze: --check: %s\n", err ? err : "parse error");
        return 2;
    }

    /* [r2 A-5]'s analyzer-level analogue: a NAMED, missing FILE fails
     * CLOSED, loudly. Stdin ("-"/omitted) is always available. */
    if (file != NULL && strcmp(file, "-") != 0) {
        FILE *sf = fopen(file, "rb");
        if (!sf) {
            fprintf(stderr,
                    "pcrec-analyze: --check: source '%s' not found -- cannot recount "
                    "(manifest-only sources fail CLOSED, never skip)\n",
                    file);
            return 2;
        }
        fclose(sf);
    }

    unsigned char *data;
    size_t data_len;
    if (read_whole_file(file, &data, &data_len) != 0) {
        fprintf(stderr, "pcrec-analyze: --check: %s\n", strerror(errno));
        return 2;
    }

    int nmismatch = 0;
    for (int i = 0; i < KIND__COUNT; i++) {
        KindBlock *pk = &bd.blocks[i];
        if (!pk->present) continue;
        KindBlock recount;
        kind_block_init(&recount, (Kind)i);
        int rows_ok;

        if (i == KIND_FREQ) {
            for (size_t j = 0; j < data_len; j++) kind_block_add_freq(&recount, data[j], 1);
            rows_ok = kind_block_rows_equal(&recount, pk);
        } else if (i == KIND_BIGRAM) {
            for (size_t j = 0; j + 1 < data_len; j++) kind_block_add_bigram(&recount, data[j], data[j + 1], 1);
            rows_ok = kind_block_rows_equal(&recount, pk);
        } else {
            if (!utf8_decode_strict(data, data_len, &recount.cp, NULL)) {
                fprintf(stderr, "pcrec-analyze: --check FAILED: cpfreq: source no longer decodes as UTF-8\n");
                nmismatch++;
                rows_ok = 1; /* already reported; do not double-report the rows-mismatch */
            } else {
                rows_ok = kind_block_rows_equal(&recount, pk);
            }
        }
        if (!rows_ok) {
            fprintf(stderr, "pcrec-analyze: --check FAILED: %s: recount does not match the bundle's rows\n",
                    pcrec_analyze_kind_name((Kind)i));
            nmismatch++;
        }
        if (pk->have_bytes && pk->bytes_val != (long long)data_len) {
            fprintf(stderr, "pcrec-analyze: --check FAILED: %s: provenance bytes %lld != source length %zu (drift)\n",
                    pcrec_analyze_kind_name((Kind)i), pk->bytes_val, data_len);
            nmismatch++;
        }
        if (pk->have_sha256) {
            char hex[65];
            pcrec_sha256_hex(data, data_len, hex);
            if (strcmp(hex, pk->sha256_val) != 0) {
                fprintf(stderr, "pcrec-analyze: --check FAILED: %s: provenance sha256 %s != recomputed %s (drift)\n",
                        pcrec_analyze_kind_name((Kind)i), pk->sha256_val, hex);
                nmismatch++;
            }
        }
    }

    if (nmismatch > 0) return 1;
    printf("pcrec-analyze: --check OK: '%s' reproduces its rows from %s\n", bd.name, file ? file : "-");
    return 0;
}

/* ---------------------------------------------------------------------
 * argv wiring
 * --------------------------------------------------------------------- */

/* ---------------------------------------------------------------------
 * Command: dump-doc ([KNOW-SRC] K3, docs/design/measure_sets.md §9.6)
 * --------------------------------------------------------------------- */

/* Prints the one bundle in `file` as its DOCUMENT (dump_doc): R3's and R5's
 * independent side for pcrec's analysis kind. */
static int cmd_dump_doc(const char *file)
{
    unsigned char *text;
    size_t len;
    Bundle bd;
    char *err = NULL;
    if (read_whole_file(file, &text, &len) != 0) return cannot_read(file);
    if (parse_bundle((const char *)text, len, &bd, &err) != 0) {
        fprintf(stderr, "pcrec-analyze: %s: %s\n", file ? file : "-", err);
        free(err);
        free(text);
        return 2;
    }
    dump_doc(stdout, &bd);
    free(text);
    return output_done();
}

int main(int argc, char **argv)
{
    int opt_merge = 0, opt_digest_only = 0, opt_dump_doc = 0;
    const char *opt_check = NULL;
    const char *opt_name = NULL, *opt_retrieved = NULL, *opt_scan = NULL;
    const char *opt_source = NULL, *opt_url = NULL, *opt_ref = NULL, *opt_license = NULL;
    const char *opt_fidelity = NULL, *opt_adaptation = NULL, *opt_shard = NULL;
    const char *opt_bytes = NULL;
    const char *opt_sha256 = NULL;
    /* The options that take one value and need no look at it here. */
    const struct { const char *opt; const char **to; } valued[] = {
        { "--check", &opt_check }, { "--name", &opt_name }, { "--retrieved", &opt_retrieved },
        { "--scan", &opt_scan }, { "--source", &opt_source }, { "--url", &opt_url },
        { "--ref", &opt_ref }, { "--license", &opt_license }, { "--fidelity", &opt_fidelity },
        { "--adaptation", &opt_adaptation }, { "--shard", &opt_shard },
        { "--bytes", &opt_bytes }, { "--sha256", &opt_sha256 },
    };

    char **pos = malloc(sizeof(char *) * (size_t)(argc + 1));
    int npos = 0;

    for (int i = 1; i < argc; i++) {
        const char *a = argv[i];
        size_t o = 0;
        while (o < sizeof valued / sizeof valued[0] && strcmp(a, valued[o].opt)) o++;
        if (o < sizeof valued / sizeof valued[0]) {
            if (i + 1 >= argc) {
                fprintf(stderr, "pcrec-analyze: missing value for %s\n", a);
                return 2;
            }
            *valued[o].to = argv[++i];
        } else if (!strcmp(a, "-h") || !strcmp(a, "--help")) {
            usage(stdout);
            return output_done();
        } else if (!strcmp(a, "--merge")) opt_merge = 1;
        else if (!strcmp(a, "--digest-only")) opt_digest_only = 1;
        else if (!strcmp(a, "--dump-doc")) opt_dump_doc = 1;
        else if (a[0] == '-' && a[1]) { /* a lone "-" is stdin */
            fprintf(stderr, "pcrec-analyze: unknown option '%s'\n", a);
            usage(stderr);
            return 2;
        } else {
            pos[npos++] = argv[i];
        }
    }

    if (opt_merge) {
        if (!opt_name) { fprintf(stderr, "pcrec-analyze: --merge requires --name\n"); return 2; }
        return cmd_merge(opt_name, pos, npos, opt_bytes, opt_sha256);
    }

    if (npos > 1) {
        fprintf(stderr, "pcrec-analyze: unexpected extra arguments:");
        for (int i = 1; i < npos; i++) fprintf(stderr, " %s", pos[i]);
        fprintf(stderr, "\n");
        return 2;
    }
    const char *file = npos ? pos[0] : NULL;

    if (opt_digest_only) return cmd_digest_only(file);
    if (opt_dump_doc) return cmd_dump_doc(file);
    if (opt_check) return cmd_check(opt_check, file);

    if (!opt_name || !opt_retrieved) {
        fprintf(stderr, "pcrec-analyze: the scan form requires --name and --retrieved\n");
        usage(stderr);
        return 2;
    }

    ScanArgs sa = {
        .name = opt_name, .retrieved = opt_retrieved, .scan = opt_scan,
        .source = opt_source, .url = opt_url, .ref = opt_ref, .license = opt_license,
        .fidelity = opt_fidelity, .adaptation = opt_adaptation, .shard = opt_shard,
        .file = file,
    };
    return cmd_scan(&sa);
}
