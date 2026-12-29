/* SPDX-License-Identifier: 0BSD */
/* Provenance: original pcrec-memory-functions text (R-55 unit LC-1b, lane lc1b, 2026-12-20).
 *
 * memfn/tests/g2/g2_pctx_card.c -- THE KIT CARD `pc` (docs/design/memfn/landctx_design.md rev 3.1, "The
 * per-regime evidence plan": the card row, THE CARD'S COLUMNS, THE CARD'S DRIVER LOOP). INFORMATION ONLY: no
 * verdict, no LOSE rule; it narrows nothing.
 *
 *     g2_pctx_card OUTDIR [SPACING [SUBJECT_BYTES]]
 *
 * For every cell of entry kind {member, run} x w {1, 2, 4, 8} x per-position bits {0 (all 256), low (a 2^7
 * cube), high (one member)} x hold rate {0, 25, 50, 75, 90, 100} %, writes OUTDIR/cell_<id>.c: ONE
 * self-contained program holding the kit's render of the SAME G2-stated synthetic site twice -- arm 1 with
 * the context checked (PC1), arm 2 under `--memfn=no-pres-ctx` (PC2, the text of a site stating none) -- each
 * in its own art and prefix, the cell's deterministic subject (one landmark hit every SPACING bytes, default
 * 16, the dense regime's; each hit's context made to HOLD at the cell's rate, by a fixed LCG; a 0-bit cell
 * holds wherever c >= w, by construction), and THE DRIVER LOOP: find-all, one call from lo = 0 and after each
 * returned candidate c one from c + 1, until NOMATCH. `cell_<id> ARM REPS` runs arm 1 or 2 REPS times over the
 * subject (arm 0 only builds the subject: the baseline; arm 3 makes REPS x calls returning at once, pos >= n,
 * the PER-CALL cell) and prints `calls=N hits=H accepted=A`. Also writes OUTDIR/cells.tsv (id kind w bits
 * hold). The runner (memfn/tests/run_pctx_card.sh) counts instructions:u per arm and derives the columns.
 * The reject count is G2's reference loop in count mode (g2_pctx_oracle_count), linked into every cell. */
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "memfn.h"

typedef struct { char *p; size_t n, cap; } buf;

static void bput(buf *b, const char *s, size_t n)
{
    if (b->n + n + 1 > b->cap) {
        b->cap = (b->n + n + 1) * 2;
        b->p = realloc(b->p, b->cap);
        if (!b->p) { perror("realloc"); exit(2); }
    }
    memcpy(b->p + b->n, s, n);
    b->n += n;
    b->p[b->n] = 0;
}
static void s_puts(void *u, const char *s) { bput(u, s, strlen(s)); }
static void s_vprintf(void *u, const char *f, va_list ap)
{
    char t[8192];
    int k = vsnprintf(t, sizeof t, f, ap);
    if (k < 0 || (size_t)k >= sizeof t) { fprintf(stderr, "g2_pctx_card: a kit line over 8 KB\n"); exit(2); }
    bput(u, t, (size_t)k);
}
static int s_cmt_open(void *u, int t) { (void)u; (void)t; return 0; }
static void s_cmt_close(void *u) { (void)u; }
static void s_cstr(void *u, const uint8_t *b, size_t n)
{
    for (size_t i = 0; i < n; i++) {
        char t[8];
        snprintf(t, sizeof t, "\\%03o", b[i]);
        s_puts(u, t);
    }
}
static void s_simd_open(void *u, int l) { (void)u; (void)l; }
static void s_simd_close(void *u) { (void)u; }
static mf_sink sink_of(buf *b)
{
    mf_sink s;
    memset(&s, 0, sizeof s);
    s.u = b;
    s.puts = s_puts;
    s.vprintf = s_vprintf;
    s.cmt_open = s_cmt_open;
    s.cmt_close = s_cmt_close;
    s.cstr = s_cstr;
    s.simd_open = s_simd_open;
    s.simd_close = s_simd_close;
    return s;
}
static void *a_alloc(void *u, size_t n) { (void)u; return calloc(1, n ? n : 1); }

static const char *g_fn;
static const char *fn_name(void *u, uint32_t r) { (void)u; (void)r; return g_fn; }

static void add(uint8_t *set, unsigned b) { set[b >> 3] |= (uint8_t)(1u << (b & 7)); }

/* the cell's facts */
enum { K_MEMBER, K_RUN };
enum { B_ZERO, B_LOW, B_HIGH };
static const unsigned WS[] = { 1, 2, 4, 8 };
static const unsigned HOLDS[] = { 0, 25, 50, 75, 90, 100 };
static const char *const KIND[] = { "member", "run" };
static const char *const BITS[] = { "0", "low", "high" };
#define LM_BYTE 'z'
static const char RUN[] = "zq";           /* the run landmark's own bytes (L 2) */

/* the context's per-position set: all 256 (0 bits), the 2^7 cube of the bytes with bit 7 clear (1 bit), or
   one member 'a' + d (8 bits). Never the landmark byte where a set is narrower than all 256. */
static void ctx_set(uint8_t set[32], int bits, unsigned d)
{
    memset(set, 0, 32);
    if (bits == B_ZERO) memset(set, 0xff, 32);
    else if (bits == B_LOW) for (unsigned b = 0; b < 128; b++) add(set, b);
    else add(set, 'a' + d);
}

static void base_site(mf_site *s)
{
    memset(s, 0, sizeof *s);
    s->abi = MF_SITE_ABI;
    s->ret_pred = MF_NO_PRED;
    s->span_hi = MF_SPAN_UNBOUNDED;
    s->cand_ppm_hi = MF_PPM_FULL;
    s->pred.plan_hint = MF_NO_PRED;
    s->pred.need = MF_REQUIRED;
    s->body = MF_BODY_ONESHOT;
    s->form = MF_FORM_STMT;
    s->op = MF_OP_ALL_PRESENT;
    s->handoff = MF_H_ASSIGN;
    s->empty = MF_EMPTY_MISS;
    s->use = MF_USE_POSITION;
    s->on_miss_leaves = 1;
    s->site_kind = MF_SK_VM_ATTEMPT;
    s->pres_proof = (mf_pres_proof){ .byte = -1, .stated = 1 };
}

static mf_pred g_ps[1], g_pr[1];
static mf_wspan g_rw;
static uint8_t g_rws[MF_MAX_BACK + 2][32];
static uint32_t g_rwt[MF_MAX_BACK + 2];
static mf_walt g_ra;

/* the site of a cell: the landmark stating `w` context positions with the cell's sets (`w` 0 = the
   no-context site the deny renders identically) */
static void site_of(mf_site *s, int kind, unsigned w, int bits)
{
    base_site(s);
    memset(g_ps, 0, sizeof g_ps);
    memset(g_pr, 0, sizeof g_pr);
    if (kind == K_MEMBER) {
        mf_pred *p = &g_ps[0];
        for (unsigned i = 0; i < w; i++) {
            mf_term *t = &p->term[i];
            t->kind = MF_T_SET;
            t->need = MF_OPTIONAL;
            t->offset = (int)i - (int)w;
            ctx_set(t->set, bits, w - i);
            t->ppm_hi = MF_PPM_FULL;
        }
        mf_term *t = &p->term[w];
        t->kind = MF_T_SET;
        t->need = MF_REQUIRED;
        add(t->set, LM_BYTE);
        t->ppm_hi = MF_PPM_FULL;
        p->nterm = (uint8_t)(w + 1);
        p->need = MF_REQUIRED;
        p->plan_hint = MF_NO_PRED;
        p->span_class = MF_SPAN_PRESENCE;
        p->member_order = 1;
        g_pr[0].nterm = 1;
        g_pr[0].need = MF_REQUIRED;
        g_pr[0].term[0].kind = MF_T_SET;
        g_pr[0].term[0].need = MF_REQUIRED;
        add(g_pr[0].term[0].set, LM_BYTE);
        g_pr[0].term[0].ppm_hi = MF_PPM_FULL;
    } else {
        memset(&g_rw, 0, sizeof g_rw);
        memset(g_rws, 0, sizeof g_rws);
        unsigned L = (unsigned)strlen(RUN);
        for (unsigned i = 0; i < w; i++) ctx_set(g_rws[i], bits, w - i);
        for (unsigned j = 0; j < L; j++) add(g_rws[w + j], (unsigned char)RUN[j]);
        g_rw.start = -(int)w;
        g_rw.len = (uint16_t)(w + L);
        g_rw.set = (const uint8_t (*)[32])g_rws;
        g_rw.table_ref = g_rwt;
        g_rw.verify = MF_VERIFY_NO;
        g_rw.core = MF_CORE_STATED;
        g_rw.core_lo = 0;
        g_rw.core_len = (uint16_t)(w + L);
        g_ra = (mf_walt){ MF_ENTRY_NONE, 1, &g_rw };
        g_ps[0].nalt = 1;
        g_ps[0].alts = &g_ra;
        g_ps[0].wfloor = MF_WFLOOR_SUBJECT;
        g_ps[0].need = MF_REQUIRED;
        g_ps[0].plan_hint = MF_NO_PRED;
        g_ps[0].span_class = MF_SPAN_PRESENCE;
        g_pr[0].fn_ref = 1;
    }
    s->npspan = 1;
    s->pspans = g_ps;
    s->npred = 1;
    s->preds = g_pr;
    s->ret_pred = 0;
}

/* one arm's render: the definition and helpers at file scope, the use inside `static size_t NAME(subject,
   subject_length, search_from)`, answering subject_length on NOMATCH */
static int render(buf *file, const mf_site *s, const char *prefix, const char *name)
{
    mf_arena a = { NULL, a_alloc };
    mf_art *art = mf_art_begin(&a, prefix, 0, NULL, NULL);
    /* the scalar layer: the portable target (the card is the scalar bar's, D210) */
    if (!art || mf_art_target(art, mf_target_parse("generic", 7, NULL, 0))) return -1;
    char fn[64];
    snprintf(fn, sizeof fn, "%s_fn", prefix);
    g_fn = fn;
    mf_hooks h;
    memset(&h, 0, sizeof h);
    h.fn_name = fn_name;
    h.start = "search_from";
    buf def = { 0 }, use = { 0 }, hl = { 0 };
    mf_sink sd = sink_of(&def), su = sink_of(&use), sh = sink_of(&hl);
    uint32_t hd;
    if (mf_define(art, s, &h, &sd, &hd)) { fprintf(stderr, "%s: define: %s\n", name, mf_art_error(art)); return -1; }
    mf_hooks u;
    memset(&u, 0, sizeof u);
    u.s = "subject";
    u.n = "subject_length";
    u.lo = "search_from";
    u.indent = "    ";
    u.on_miss = "return subject_length;";
    u.fn_name = fn_name;
    u.result = "handoff_position";
    u.result_decl = "size_t ";
    u.miss = MF_MISS_N;
    mf_result res;
    if (mf_use(art, hd, &u, &su, &res)) { fprintf(stderr, "%s: use: %s\n", name, mf_art_error(art)); return -1; }
    if (mf_flush_helpers(art, &sh) || mf_art_end(art, NULL)) {
        fprintf(stderr, "%s: helpers/end: %s\n", name, mf_art_error(art));
        return -1;
    }
    if (hl.p) s_puts(file, hl.p);
    if (def.p) s_puts(file, def.p);
    char t[256];
    snprintf(t, sizeof t, "\n__attribute__((noinline)) static size_t %s(const unsigned char *subject, "
             "size_t subject_length, size_t search_from)\n{\n", name);
    s_puts(file, t);
    if (use.p) s_puts(file, use.p);
    s_puts(file, "    return handoff_position;\n}\n\n");
    free(def.p);
    free(use.p);
    free(hl.p);
    return 0;
}

int main(int argc, char **argv)
{
    if (argc < 2) { fprintf(stderr, "usage: g2_pctx_card OUTDIR [SPACING [SUBJECT_BYTES]]\n"); return 2; }
    /* stdout LINE-BUFFERED: against the MF_TRACE kit, stderr's MFTRACE lines
       (the REACH block at exit included) are otherwise spliced into a
       half-flushed stdout line of the same log (lane r62fix; g2_win_gen.c's
       main says how) */
    setvbuf(stdout, NULL, _IOLBF, 0);
    const char *dir = argv[1];
    unsigned spacing = argc > 2 ? (unsigned)atoi(argv[2]) : 16;
    unsigned nbytes = argc > 3 ? (unsigned)atoi(argv[3]) : 65536;
    if (spacing < MF_MAX_BACK + 4) { fprintf(stderr, "g2_pctx_card: SPACING under %d\n", MF_MAX_BACK + 4); return 2; }
    char path[1024];
    snprintf(path, sizeof path, "%s/cells.tsv", dir);
    FILE *ct = fopen(path, "w");
    if (!ct) { perror(path); return 2; }
    fprintf(ct, "id\tkind\tw\tbits\thold\n");
    unsigned id = 0, bad = 0;
    for (int kind = 0; kind < 2; kind++)
        for (unsigned wi = 0; wi < 4; wi++)
            for (int bits = 0; bits < 3; bits++)
                for (unsigned hi = 0; hi < 6; hi++, id++) {
                    unsigned w = WS[wi], hold = HOLDS[hi];
                    fprintf(ct, "%u\t%s\t%u\t%s\t%u\n", id, KIND[kind], w, BITS[bits], hold);
                    buf f = { 0 };
                    s_puts(&f, "/* generated by g2_pctx_card: one kit-card cell (landctx_design.md rev 3.1) */\n"
                               "#include <stddef.h>\n#include <stdint.h>\n#include <stdio.h>\n#include <stdlib.h>\n"
                               "#include <string.h>\n#include \"g2_pctx_oracle.h\"\n\n");
                    mf_site s;
                    site_of(&s, kind, w, bits);
                    if (render(&f, &s, "pc1", "arm_pc1")) { bad++; free(f.p); continue; }
                    site_of(&s, kind, w, bits);
                    s.opts = "no-pres-ctx";
                    if (render(&f, &s, "pc2", "arm_pc2")) { bad++; free(f.p); continue; }
                    /* the cell's facts for the reference loop and the subject builder */
                    uint8_t sets[MF_MAX_BACK][32];
                    for (unsigned i = 0; i < w; i++) ctx_set(sets[i], bits, w - i);
                    char t[512];
                    snprintf(t, sizeof t, "#define CELL_W %u\n#define CELL_RUN %d\n#define CELL_HOLD %u\n"
                             "#define CELL_SPACING %u\n#define CELL_N %u\n#define LM_BYTE %d\n"
                             "static const char cell_run[] = \"%s\";\nstatic const uint8_t cell_ctx[%u][32] = {\n",
                             w, kind == K_RUN, hold, spacing, nbytes, LM_BYTE, RUN, w);
                    s_puts(&f, t);
                    for (unsigned i = 0; i < w; i++) {
                        s_puts(&f, "    {");
                        for (unsigned k = 0; k < 32; k++) {
                            snprintf(t, sizeof t, "%s%u", k ? "," : "", sets[i][k]);
                            s_puts(&f, t);
                        }
                        s_puts(&f, "},\n");
                    }
                    s_puts(&f, "};\n");
                    /* the subject: background bytes from a pool no set narrower than 256 holds and no landmark
                       byte ('#'..'/'); a hit every SPACING bytes; its context drawn IN the sets (hold) or with
                       one position (the first, d = w) OUT of it; an all-256 position cannot fail */
                    s_puts(&f,
"static uint64_t rng = 0x6c63316263617264ull ^ CELL_ID;\n"
"static unsigned rnd(unsigned n) { rng = rng * 6364136223846793005ull + 1442695040888963407ull; return (unsigned)((rng >> 33) % n); }\n"
"static int in_set(const uint8_t *s, unsigned b) { return (s[b >> 3] >> (b & 7)) & 1; }\n"
"static unsigned hold_rate = CELL_HOLD;\n"
"static unsigned char *subject_of(size_t n)\n{\n"
"    unsigned char *s = malloc(n);\n"
"    for (size_t i = 0; i < n; i++) s[i] = (unsigned char)(0xb0 + rnd(16));\n"
"    for (size_t c = CELL_SPACING; c + 4 < n; c += CELL_SPACING) {\n"
"        s[c] = LM_BYTE;\n"
"        if (CELL_RUN) s[c + 1] = (unsigned char)cell_run[1];\n"
"        int hold = rnd(100) < hold_rate;\n"
"        for (unsigned d = 1; d <= CELL_W; d++) {\n"
"            const uint8_t *set = cell_ctx[CELL_W - d];\n"
"            unsigned b;\n"
"            do b = rnd(256); while (b == LM_BYTE || !in_set(set, b));\n"
"            if (!hold && d == CELL_W) {   /* a byte outside the set, where one exists (all 256: none, it holds) */\n"
"                unsigned o = rnd(256);\n"
"                for (unsigned k = 0; k < 256; k++) { unsigned x = (o + k) & 255; if (x != LM_BYTE && !in_set(set, x)) { b = x; break; } }\n"
"            }\n"
"            s[c - d] = (unsigned char)b;\n"
"        }\n"
"    }\n"
"    return s;\n"
"}\n"
"__attribute__((noinline)) static size_t arm_call0(const unsigned char *subject, size_t subject_length, size_t pos)\n"
"{ (void)subject; return pos >= subject_length ? subject_length : pos; }\n"
"int main(int argc, char **argv)\n{\n"
"    int arm = argc > 1 ? atoi(argv[1]) : 1; long reps = argc > 2 ? atol(argv[2]) : 1;\n"
"    size_t n = CELL_N; unsigned char *s = subject_of(n);\n"
"    size_t (*f)(const unsigned char *, size_t, size_t) = arm == 1 ? arm_pc1 : arm == 2 ? arm_pc2 : arm_call0;\n"
"    unsigned long long calls = 0, acc = 0;\n"
"    if (arm == 1 || arm == 2) for (long r = 0; r < reps; r++) {\n"
"        size_t lo = 0;\n"
"        for (;;) { size_t c = f(s, n, lo); calls++; if (c >= n) break; acc++; lo = c + 1; }\n"
"    } else if (arm == 3) for (long r = 0; r < reps; r++) calls += f(s, n, n) == n;\n"
"    g2_pctx_in in; memset(&in, 0, sizeof in);\n"
"    uint8_t rs[2][32]; memset(rs, 0, sizeof rs);\n"
"    for (int j = 0; j < 2; j++) rs[j][((unsigned char)cell_run[j]) >> 3] |= (uint8_t)(1u << (cell_run[j] & 7));\n"
"    in.w = CELL_W; in.ctx = cell_ctx; in.run = CELL_RUN; in.lm_byte = LM_BYTE;\n"
"    in.run_len = 2; in.run_set = (const uint8_t (*)[32])rs; in.ver_lo = 0; in.ver_len = 2;\n"
"    in.lo = 0; in.cfloor = 0;\n"
"    size_t rej = g2_pctx_oracle_count(s, n, &in);\n"
"    size_t hits = 0; for (size_t c = 0; c < n; c++) if (s[c] == LM_BYTE && (!CELL_RUN || (c + 1 < n && s[c + 1] == (unsigned char)cell_run[1]))) hits++;\n"
"    printf(\"arm=%d reps=%ld calls=%llu accepted=%llu hits=%zu rejected=%zu\\n\", arm, reps, calls, acc, hits, rej);\n"
"    free(s);\n"
"    /* the arms' answers against the reference loop: PC1 accepts exactly the hits whose context holds, PC2 every hit */\n"
"    if ((arm == 1 && acc != (unsigned long long)(hits - rej) * reps) || (arm == 2 && acc != (unsigned long long)hits * reps)) {\n"
"        printf(\"FAIL: arm %d accepted %llu, the reference loop wants %llu\\n\", arm, acc, (unsigned long long)(arm == 1 ? hits - rej : hits) * reps);\n"
"        return 1;\n"
"    }\n"
"    return 0;\n"
"}\n");
                    snprintf(path, sizeof path, "%s/cell_%u.c", dir, id);
                    FILE *o = fopen(path, "w");
                    if (!o) { perror(path); return 2; }
                    fprintf(o, "#define CELL_ID %uull\n", id);
                    fputs(f.p, o);
                    fclose(o);
                    free(f.p);
                }
    fclose(ct);
    printf("g2_pctx_card: %u cells, %u refused\n", id, bad);
    return bad != 0;
}
