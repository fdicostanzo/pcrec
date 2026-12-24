/* analyze.h -- pcrec-analyze, the [FINDINGS] exemplar analyzer, END STATE
 * (design.md §10.1's `analyze/` row; build step B6). A SEPARATE,
 * ZERO-DEPENDENCY binary -- it does not link libpcrec or read anything
 * under src/lib/cli, so it has its own tiny data model, its own bundle
 * reader/writer and its own SHA-256, rather than reaching into pcrec's
 * tree. Ported 1:1 from `scripts/pcrec_analyze.py` (the B3 prototype;
 * see docs/dev/lanes/findb6_report.md for the port's own findings) --
 * same CLI, same output BYTES, so a caller cannot tell them apart.
 */
#ifndef PCREC_ANALYZE_H
#define PCREC_ANALYZE_H

#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#define PCREC_ANALYZE_VERSION "0.1"

/* The allocator: every allocation of this binary (K250). Each returns a
 * usable pointer or ends the run, "out of memory", rc 2; `n * size` and a
 * doubled capacity that no size_t holds end it the same way. No command may
 * call one after it has begun to print. */
_Noreturn void out_of_memory(void);
void *xmalloc(size_t n, size_t size);
void *xcalloc(size_t n, size_t size);
void *xrealloc(void *p, size_t n, size_t size);
char *xstrdup(const char *s);
size_t xdouble(size_t cap);

/* design.md §2.2/§1 row 4: the closed kind set, in CANONICAL order (§5.2,
 * §8.1's "kinds in canonical order") -- both the render order AND the
 * order the "analyzer ... --scan ..." line lists whichever kinds are
 * present, regardless of the order the caller typed --scan in. */
typedef enum {
    KIND_FREQ = 0,
    KIND_CPFREQ = 1,
    KIND_BIGRAM = 2,
    KIND__COUNT = 3,
} Kind;

extern const Kind PCREC_ANALYZE_CANONICAL_KINDS[KIND__COUNT];
const char *pcrec_analyze_kind_name(Kind k);
int pcrec_analyze_kind_from_name(const char *name, Kind *out); /* 0 ok, -1 unknown */

/* A sparse code-point -> count map (design.md §10.3: "sparse code-point
 * map, <= 1,114,112 keys worst case"). Open addressing, linear probing;
 * PCREC_ANALYZE_CP_EMPTY (outside the whole Unicode range) marks a free
 * slot so U+0000 is a representable key. */
#define PCREC_ANALYZE_CP_EMPTY 0xFFFFFFFFu

typedef struct {
    uint32_t *keys;   /* cp, or PCREC_ANALYZE_CP_EMPTY */
    uint64_t *counts;
    size_t cap;        /* power of 2; 0 until first insert */
    size_t used;
} CpTable;

void cp_table_init(CpTable *t);
void cp_table_add(CpTable *t, uint32_t cp, uint64_t count);
void cp_table_free(CpTable *t);
typedef struct { uint32_t cp; uint64_t count; } CpRow;
/* Sorted ascending by cp; caller frees *out with free(). Returns row count. */
size_t cp_table_sorted(const CpTable *t, CpRow **out);

/* One kind's rows + declarations + provenance -- design.md §2.7's exhibit
 * shape. The SAME struct holds a block counted fresh from raw bytes
 * (cmd_scan) and a block parsed back out of bundle TEXT (cmd_merge,
 * cmd_check): the row storage is identical either way, only where it came
 * from differs. */
typedef struct {
    Kind kind;
    int present; /* this block exists in the bundle */

    uint64_t freq[256];         /* KIND_FREQ */
    uint64_t *bigram;           /* KIND_BIGRAM: 65536 counts, malloc'd on demand */
    CpTable cp;                 /* KIND_CPFREQ */

    char encoding[8];           /* "" | "ascii" | "utf8" | "bytes" */

    /* [KNOW-SRC] K3: the declarations the reader keeps for --dump-doc (the
     * writer re-derives them, never reads them; NULL unless set). Each
     * `serves` line's three parts, in file order. */
    char *question;
    char *reader;
    char *analyzer;
    struct { char *query, *when, *via; } *serves;
    size_t nserves;

    /* provenance (each NULL/absent unless set) */
    char *source;
    char *retrieved;
    char *url;
    char *ref;
    char *license;
    char *fidelity;
    char *adaptation;
    char *license_note;         /* [KNOW-SRC] K3 */
    char *attribution;          /* [KNOW-SRC] K3 */
    int have_bytes;
    long long bytes_val;
    int have_sha256;
    char sha256_val[65];
} KindBlock;

void kind_block_init(KindBlock *b, Kind kind);
void kind_block_add_freq(KindBlock *b, unsigned byte, uint64_t count);
void kind_block_add_bigram(KindBlock *b, unsigned a, unsigned bb, uint64_t count);
void kind_block_add_cp(KindBlock *b, uint32_t cp, uint64_t count);
void kind_block_merge_from(KindBlock *dst, const KindBlock *src); /* rows only */
int kind_block_rows_equal(const KindBlock *a, const KindBlock *b); /* recount vs parsed */

typedef struct {
    char *name; /* "analysis NAME" */
    const char *shard; /* "K/N" when these are one part's rows, or NULL */
    KindBlock blocks[KIND__COUNT];
    /* [KNOW-SRC] K3: the bundle's own lines, and its blocks' FILE order (the
     * order `pcrec`'s item digest folds them in, so a document compare must
     * keep it). */
    char *include;              /* `include <x>`'s x, or NULL */
    char *description;          /* NULL unless set */
    Kind order[KIND__COUNT];
    int norder;
} Bundle;

void bundle_init(Bundle *bd);

/* design.md §10.4: shard bounds and the three per-kind shard ranges
 * ([r2 A-1]'s k=1 exception on freq/cpfreq, [r2 A-2]'s cpfreq lead-byte
 * ownership seam). All return a (start,len) window into the CALLER's
 * buffer -- no copy. */
void shard_bounds(size_t size, long k, long n, size_t *start, size_t *end);
void freq_shard_range(size_t size, long k, long n, size_t *start, size_t *end);
void bigram_shard_range(size_t size, long k, long n, size_t *start, size_t *end);
void cpfreq_shard_range(const unsigned char *data, size_t size, long k, long n,
                         size_t *start, size_t *end);
int is_continuation_byte(unsigned char b);

/* design.md §10.2's observed-characteristic column. */
const char *classify_encoding(const unsigned char *data, size_t len);
/* The same column as a number, ordered ascii < utf8 < bytes, so that parts
 * combine by taking the larger one: -1 for a name this tool never writes. */
int encoding_class(const char *name);
const char *encoding_class_name(int cls);

/* The size of the input whose whole count `b`'s rows are: every byte (freq),
 * every code point (cpfreq) or every adjacent pair (bigram) counted once.
 * --merge compares it with the file's size, so a missing part, a part given
 * twice or a wrong cut is found from the counts themselves. A bigram block
 * with no pair reads 0 or 1; `size` settles which. */
uint64_t kind_block_input_size(const KindBlock *b, uint64_t size);

/* Strict UTF-8 (Unicode's well-formed byte sequences, CPython's own
 * "strict" rule -- overlong forms, surrogates and > U+10FFFF all refused).
 * Returns 1 and fills `out` (if non-NULL) on success, 0 on the first
 * invalid byte (position optionally returned in *bad_pos). */
int utf8_decode_strict(const unsigned char *data, size_t len, CpTable *out, size_t *bad_pos);

/* Key rendering (design.md §2.3): hex keys, per-kind arity. Each writes
 * into a caller buffer sized generously (>=8 bytes is always enough). */
void byte_key(unsigned b, char out[4]);
void pair_key(unsigned a, unsigned bb, char out[8]);
void cp_key(uint32_t cp, char out[16]);

/* design.md §10.2's table, [r2 M-B1]'s collision-free split: returns the
 * "when" list and "via" derivation for one kind's `serves` line. */
void derive_serves(Kind kind, const char *encoding, int has_freq, int has_cpfreq,
                    char when_out[16], char via_out[16]);

/* Renders the whole bundle to `out` (design.md §2.7's shape); byte-for-byte
 * what scripts/pcrec_analyze.py emits. */
void render_bundle(FILE *out, const char *name, const Bundle *bd);

/* Parses bundle TEXT into `bd`: this tool's own emitted subset of .rxt
 * (design.md §2.7) and, since [KNOW-SRC] K3, ONE whole `analysis` bundle as
 * an author writes it -- column-1 comments, blank and whitespace-only lines
 * around it, the bundle's `include`/`description`, every data-block line and
 * all eleven provenance fields, prose in its block-scalar form -- read from
 * `docs/spec/rxt_format.md` §1.4, §1.9 and §1.10, never from pcrec's reader.
 * `text` need not be NUL-terminated beyond `len`. Returns 0 on success; on
 * failure returns -1 and (if err_out non-NULL) a heap message the caller
 * frees. */
int parse_bundle(const char *text, size_t len, Bundle *bd, char **err_out);

/* [KNOW-SRC] K3: prints `bd` as the DOCUMENT, one `scope\tfield\tvalue` row
 * per field in document order, in the `#section decoded` shape `pcrec
 * --list-analysis NAME --view=decoded` prints (docs/spec/findings.md §8.5):
 * the R3/R5 comparison shape (docs/design/measure_sets.md §9.6). */
void dump_doc(FILE *out, const Bundle *bd);

/* Reads a whole file (or stdin when path is NULL or "-") into a malloc'd
 * buffer; *len is set. Returns 0 on success, -1 with errno set when the file
 * cannot be opened or a read of it fails, however much came before. Caller
 * frees *out. */
int read_whole_file(const char *path, unsigned char **out, size_t *len);

#endif
