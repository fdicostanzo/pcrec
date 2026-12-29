/* tests/captures/finish_replay.c -- [ENG-TDFA] walks a match with the finish pcrec LISTED (`--harness=finish-listing`,
 * src/opt/mark_finish.c, which states the format) and compares every group with libpcre2's. The listing is its only
 * account of the finish; of pcrec it links and includes nothing. Built as a shared library by finish_check.py.
 *
 * THREE WALKS a match, each its own reading of the listing:
 *   W_ORIGIN  the threads' origins alone: every (view, thread, mark) keeps its value from step to step;
 *   W_REG     the registers: each step runs its operations, the reading at E gives the groups;
 *   W_FAST    the registers as a finish will run them: a loop's writes once at its exit, and the early end.
 * An origin walk that is right and a register walk that is wrong is a fault of the slot analysis; both wrong, of the
 * construction. A listing without registers is walked by the first alone.
 *
 * Each match of a find-all is asked, and after an empty one libpcre2's own retry there (not empty, anchored), with the
 * finish's retry starts. A subject of at most EVERY bytes is searched from every position, not only from match ends. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { W_ORIGIN, W_REG, W_FAST, W_N };
/* what `check` counts; the names are finish_check.py's COUNTS */
enum { C_MATCH, C_RETRY, C_BAD, C_BAD_REG, C_BAD_FAST, C_BAD_RETRY, C_GAVE_UP, C_SET, C_LOOP, C_SHIFT, C_COPY, C_VIEW,
       C_NL, C_EARLY, C_CTX, C_CYCLE, C_NLLIST, C_COPYK, C_MISS, C_N };

typedef struct { int d, k, s; long v; } Op;    /* k: 0 register s + v, 1 v, 2 position + v, 3 S + v */
typedef struct { int kind, a; long k; int b; long l; } Group;
typedef struct { int n; int *v; } Row;         /* a line's numbers after its key */

typedef struct {
    int K, na, has_nl, nl, ng, nm, ns, cls[256], *atom;
    Group *grp;
    int start[2][64], srec[2][64];
    Row *rec, *chain, *state, *step;           /* step: by state * (K + 1) + cell */
    /* registers */
    int have_regs, rn, nreg;
    int rstart[2][64], rsop[2][64];
    Op *op; int nop, *ooff, nlist;
    unsigned char *shift, *copy, *cycle, *copyk;
    Row *reading, *rstate, *rstep, *loop;
} Fin;

static int *ints(char *p, int *n)
{
    int cap = 8, *v = malloc((size_t)cap * sizeof *v);
    *n = 0;
    for (;;) {
        char *e;
        long x = strtol(p, &e, 10);
        if (e == p) return v;
        if (*n == cap) v = realloc(v, (size_t)(cap *= 2) * sizeof *v);
        v[(*n)++] = (int)x;
        p = e;
    }
}

/* Reads the listing `text` (its begin and end lines cut off; it is written over). 0, or the number of the line it
 * cannot use. */
static int parse(Fin *f, char *text)
{
    int line = 0, opcap = 0, listcap = 0;
    memset(f, 0, sizeof *f);
    memset(f->start, -1, sizeof f->start);
    memset(f->rstart, -1, sizeof f->rstart);
    for (char *p = text, *e; *p; p = e) {
        e = strchr(p, '\n');
        if (e) *e++ = 0; else e = p + strlen(p);
        line++;
        char *q = strchr(p, ' ');
        if (!q) return line;
        *q++ = 0;
        int n, *v = ints(q, &n);
#define KEY(s) (!strcmp(p, s))
#define KEEP(tab, at) ((tab)[at] = (Row){ n - 1, v + 1 })
        if (KEY("shape") && n == 7) {
            f->K = v[0]; f->na = v[1]; f->has_nl = v[2]; f->nl = v[3]; f->ng = v[4]; f->nm = v[5]; f->ns = v[6];
            f->grp = calloc((size_t)f->ng + 1, sizeof *f->grp);
            f->state = calloc((size_t)f->ns + 1, sizeof(Row));
            f->step = calloc((size_t)(f->ns + 1) * (size_t)(f->K + 1), sizeof(Row));
        } else if (KEY("class") && n == 256) memcpy(f->cls, v, sizeof f->cls);
        else if (KEY("atom") && n == f->K) f->atom = v;
        else if (KEY("group")) f->grp[v[0]] = (Group){ v[1], n > 2 ? v[2] : 0, n > 3 ? v[3] : 0, n > 4 ? v[4] : 0, n > 5 ? v[5] : 0 };
        else if (KEY("start")) { f->start[v[0]][v[1]] = v[2]; f->srec[v[0]][v[1]] = v[3]; }
        else if (KEY("chain") || KEY("record")) {
            Row **t = KEY("chain") ? &f->chain : &f->rec;
            *t = realloc(*t, (size_t)(v[0] + 1) * sizeof(Row));      /* in order, from 1 */
            KEEP(*t, v[0]);
        } else if (KEY("state")) KEEP(f->state, v[0]);
        else if (KEY("step")) f->step[v[0] * (f->K + 1) + v[1]] = (Row){ n - 2, v + 2 };
        else if (KEY("registers")) {
            f->have_regs = 1; f->rn = v[0]; f->nreg = v[1];
            f->rstate = calloc((size_t)f->rn + 1, sizeof(Row));
            f->loop = calloc((size_t)f->rn + 1, sizeof(Row));
            f->rstep = calloc((size_t)(f->rn + 1) * (size_t)(f->K + 1), sizeof(Row));
        } else if (KEY("rstart")) { f->rstart[v[0]][v[1]] = v[2]; f->rsop[v[0]][v[1]] = v[3]; }
        else if (KEY("ops")) {                                       /* in order, from 0 */
            if (v[0] + 2 > listcap) {
                listcap = 2 * (v[0] + 2);
                f->ooff = realloc(f->ooff, (size_t)listcap * sizeof(int));
                f->shift = realloc(f->shift, (size_t)listcap);
                f->copy = realloc(f->copy, (size_t)listcap);
                f->cycle = realloc(f->cycle, (size_t)listcap);
                f->copyk = realloc(f->copyk, (size_t)listcap);
            }
            f->ooff[v[0]] = f->nop;
            f->shift[v[0]] = f->copy[v[0]] = f->cycle[v[0]] = f->copyk[v[0]] = 0;
            for (int i = 1; i + 3 < n; i += 4) {
                for (int j = 1; j + 3 < n; j += 4) f->shift[v[0]] |= v[i + 1] == 0 && v[j] == v[i + 2];
                if (f->nop == opcap) f->op = realloc(f->op, (size_t)(opcap = opcap ? 2 * opcap : 64) * sizeof(Op));
                f->op[f->nop++] = (Op){ v[i], v[i + 1], v[i + 2], v[i + 3] };
                f->copy[v[0]] |= v[i + 1] == 0;
                f->copyk[v[0]] |= v[i + 1] == 0 && v[i + 3];
                f->cycle[v[0]] |= v[i] == f->nreg;    /* the spare register */
            }
            f->ooff[v[0] + 1] = f->nop;
            f->nlist = v[0] + 1;
        } else if (KEY("reading")) {
            f->reading = realloc(f->reading, (size_t)(v[0] + 1) * sizeof(Row));
            KEEP(f->reading, v[0]);
        } else if (KEY("rstate")) KEEP(f->rstate, v[0]);
        else if (KEY("loop")) KEEP(f->loop, v[0]);
        else if (KEY("rstep")) f->rstep[v[0] * (f->K + 1) + v[1]] = (Row){ n - 2, v + 2 };
        else return line;
    }
    return f->grp && f->atom ? 0 : line + 1;
}

/* Which cell the byte at `p` is: its class, or the one for the text's last newline. */
static int cell(const Fin *f, const unsigned char *b, size_t n, size_t p)
{
    return f->has_nl && p + 1 == n && b[p] == '\n' ? f->K : f->cls[b[p]];
}

/* The view at E. */
static int view_at(const Fin *f, const unsigned char *b, size_t n, size_t e)
{
    if (e == n) return f->na + 1;
    return cell(f, b, n, e) == f->K ? f->na : f->atom[f->cls[b[e]]];
}

/* The groups from the marks' values (`m`: -1 unset) and the fixed ones. */
static void groups(const Fin *f, const long *m, size_t S, size_t E, long *o)
{
    o[0] = (long)S; o[1] = (long)E;
    for (int g = 1; g <= f->ng; g++) {
        const Group *r = &f->grp[g];
        long a = -1, z = -1;
        if (r->kind == 1) {
            a = r->a == 1 ? (long)S + r->k : (long)E - r->k;
            z = r->b == 1 ? (long)S + r->l : (long)E - r->l;
        } else if (r->kind == 2) { a = m[2 * r->a]; z = m[2 * r->a + 1]; }
        if (a < 0 || z < 0) a = z = -1;
        o[2 * g] = a; o[2 * g + 1] = z;
    }
}

/* The values of a new state from its record: `old` holds the source view's threads, `pl` the `npl` entries the byte
 * moved. 0, or 4 if the record names another. */
static int enter(const Fin *f, const Row *rec, const long *old, const int *pl, int npl, long p, long *new)
{
    int k = 0;
    for (int i = 1; i + 1 < rec->n; i += 2, k++) {
        int from = rec->v[i], ch = rec->v[i + 1];
        long *t = new + (size_t)k * (size_t)f->nm;
        if (from < 0) { for (int j = 0; j < f->nm; j++) t[j] = -9; continue; }
        if (old && from >= npl) return 4;       /* a place the byte did not move */
        if (old) memcpy(t, old + (size_t)pl[from] * (size_t)f->nm, (size_t)f->nm * sizeof(long));
        else for (int j = 0; j < f->nm; j++) t[j] = -1;
        for (; ch > 0; ch = f->chain[ch].v[0]) t[f->chain[ch].v[1]] = p;
    }
    return 0;
}

/* The first thread of view `w` in state `s`'s values: each view's entries, then its accept. */
static int view_off(const Fin *f, int s, int w)
{
    int k = 0;
    for (int i = 0; i < w; i++) k += f->state[s].v[1 + 2 * i] + 1;
    return k;
}

static int walk_origin(const Fin *f, int fam, const unsigned char *b, size_t n, size_t S, size_t E, long *o, long *cnt)
{
    static __thread long *cur, *nxt; static __thread size_t cap;
    int k0 = S ? 1 + f->atom[f->cls[b[S - 1]]] : 0, s = f->start[fam][k0];
    if (s < 0) return 1;
    size_t need = 0;
    for (int i = 0; i < f->ns; i++) if (f->state[i].v) { size_t t = (size_t)view_off(f, i, f->na + 2); if (t > need) need = t; }
    need = (need + 1) * (size_t)(f->nm + 1);
    if (need > cap) { cap = need; cur = realloc(cur, cap * sizeof *cur); nxt = realloc(nxt, cap * sizeof *nxt); }
    enter(f, &f->rec[f->srec[fam][k0]], NULL, NULL, 0, (long)S, cur);
    for (size_t p = S; p < E; p++) {
        int c = cell(f, b, n, p);
        const Row *t = &f->step[s * (f->K + 1) + c];
        if (!t->v) return 2;
        if (c == f->K) cnt[C_NL]++;
        int w = c == f->K ? f->na : f->atom[c];
        if (enter(f, &f->rec[t->v[1]], cur + (size_t)view_off(f, s, w) * (size_t)f->nm, t->v + 2, t->n - 2, (long)p + 1, nxt))
            return 4;
        long *x = cur; cur = nxt; nxt = x;
        s = t->v[0];
    }
    int w = view_at(f, b, n, E);
    if (!f->state[s].v[1 + 2 * w + 1]) return 3;
    groups(f, cur + (size_t)(view_off(f, s, w) + f->state[s].v[1 + 2 * w]) * (size_t)f->nm, S, E, o);
    return 0;
}

#define NR 4096
/* What a register holds before anything is written to it: no legal value of one, so not a negative number, which
 * would read as "unset" and hide a finish that forgets to write that (r416 F3). */
#define UNWRITTEN 1000000
static void apply(const Fin *f, int list, long *r, size_t p, size_t S)
{
    for (int i = f->ooff[list]; i < f->ooff[list + 1]; i++) {
        const Op *q = &f->op[i];
        r[q->d] = q->v + (q->k == 0 ? r[q->s] : q->k == 1 ? 0 : q->k == 2 ? (long)p : (long)S);
    }
}

static int walk_regs(const Fin *f, int fam, int fast, const unsigned char *b, size_t n, size_t S, size_t E, long *o, long *cnt)
{
    static __thread long r[NR];
    int k0 = S ? 1 + f->atom[f->cls[b[S - 1]]] : 0, s = f->rstart[fam][k0], rd = -1;
    if (s < 0) return 1;
    for (int i = 0; i <= f->nreg; i++) r[i] = UNWRITTEN;
    apply(f, f->rsop[fam][k0], r, S, S);
    for (size_t p = S;;) {
        const int *st = f->rstate[s].v;                 /* the settled reading, the loop's list, the readings */
        if (fast && st[0] >= 0) { rd = st[0]; cnt[C_EARLY] += p < E; break; }
        if (fast && st[1] >= 0) {
            size_t q = p;
            for (; p < E; p++) {
                int c = cell(f, b, n, p), in = 0;
                for (int i = 0; i < f->loop[s].n; i++) in |= f->loop[s].v[i] == c;
                if (!in) break;
            }
            if (p > q) { apply(f, st[1], r, p, S); cnt[C_LOOP] += f->ooff[st[1] + 1] > f->ooff[st[1]]; }
        }
        if (p == E) break;
        const int c = cell(f, b, n, p);
        const Row *t = &f->rstep[s * (f->K + 1) + c];
        if (!t->v) return 2;
        p++;
        apply(f, t->v[1], r, p, S);
        cnt[C_COPY] += f->copy[t->v[1]]; cnt[C_CYCLE] += f->cycle[t->v[1]]; cnt[C_COPYK] += f->copyk[t->v[1]];
        cnt[C_NLLIST] += c == f->K && f->ooff[t->v[1] + 1] > f->ooff[t->v[1]]; cnt[C_SHIFT] += t->v[0] == s && f->shift[t->v[1]];
        s = t->v[0];
    }
    if (rd < 0) {
        int c = E == n ? f->K + 1 : cell(f, b, n, E), differ = 0;
        rd = f->rstate[s].v[2 + c];
        for (int i = 0; i < f->K + 2; i++) differ |= f->rstate[s].v[2 + i] >= 0 && f->rstate[s].v[2 + i] != rd;
        cnt[C_VIEW] += differ;
    }
    if (rd < 0) return 3;
    long m[NR];
    for (int i = 0; i < f->nm; i++) {
        const int *v = f->reading[rd].v + 3 * i;        /* 0 unset | 1 k: E - k | 2 k: S + k | 3 register, k */
        m[i] = v[0] == 0 ? -1 : v[0] == 1 ? (long)E - v[2] : v[0] == 2 ? (long)S + v[2] : r[v[1]] + v[2];
    }
    groups(f, m, S, E, o);
    return 0;
}

/* Asks the finish of `listing` for every match of `pat` in the `ns` subjects (back to back in `buf`); `pat` is the pattern
 * the finish is of, or one with the same matches and groups that libpcre2 finds sooner. `w` is the first
 * wrong match: subject, S, E, 1 for a retry, the walk, its return; `wg` libpcre2's groups and, from 1000, the walk's.
 * 0, or: a compile error of libpcre2's; -1000 - line of a listing it cannot read; -999 a group count that differs. */
int check(const char *pat, size_t pl, unsigned opt, char *listing, const unsigned char *buf, const uint32_t *len, int ns,
          size_t every, uint32_t limit, long *cnt, long *w, long *wg)
{
    Fin f;
    int e = parse(&f, listing);                         /* never freed: a process asks a few thousand */
    PCRE2_SIZE eo;
    w[0] = -1;
    if (e) return -1000 - e;
    pcre2_code *pc = pcre2_compile((PCRE2_SPTR)pat, pl, opt, &e, &eo, 0);
    if (!pc) return e;
    pcre2_jit_compile(pc, PCRE2_JIT_COMPLETE);
    uint32_t cc;
    pcre2_pattern_info(pc, PCRE2_INFO_CAPTURECOUNT, &cc);
    if ((int)cc != f.ng || f.ng > 400 || f.nreg + 1 > NR) { pcre2_code_free(pc); return -999; }
    pcre2_match_context *mc = pcre2_match_context_create(0);
    pcre2_set_match_limit(mc, limit);
    pcre2_match_data *md = pcre2_match_data_create(cc + 1, 0);
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
    const int utf = !!(opt & PCRE2_UTF);
    long t[1000], o[1000];
    for (int i = 0; i < ns; i++) {
        size_t n = len[i], last = (size_t)-1;
        unsigned char *b = malloc(n + 1);
        memcpy(b, buf, n); buf += n;
        for (size_t p = 0; p <= n;) {
            int r = pcre2_match(pc, b, n, p, 0, md, mc);
            if (r < -1) { cnt[C_GAVE_UP]++; break; }
            if (r < 0) break;
            size_t S = ov[0], E = ov[1];
            for (int retry = 0; retry < 2 && S != last; retry++) {
                if (retry) {
                    if (S != E) break;
                    r = pcre2_match(pc, b, n, S, PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED, md, mc);
                    if (r < 1) break;
                }
                cnt[retry ? C_RETRY : C_MATCH]++;
                cnt[C_CTX] += ov[0] > 0 && f.na > 1;
                for (int g = 0; g <= f.ng; g++) {
                    int unset = g >= r || ov[2 * g] == PCRE2_UNSET;
                    t[2 * g] = unset ? -1 : (long)ov[2 * g];
                    t[2 * g + 1] = unset ? -1 : (long)ov[2 * g + 1];
                    cnt[C_SET] += g && !unset;
                }
                for (int k = 0; k < (f.have_regs ? W_N : W_REG); k++) {
                    long none[C_N] = {0};
                    for (int g = 0; g < 2 * f.ng + 2; g++) o[g] = -7;
                    int rc = k == W_ORIGIN ? walk_origin(&f, retry, b, n, ov[0], ov[1], o, cnt)
                                           : walk_regs(&f, retry, k == W_FAST, b, n, ov[0], ov[1], o, k == W_FAST ? cnt : none);
                    if (!rc && !memcmp(o, t, sizeof(long) * (size_t)(2 * f.ng + 2))) continue;
                    cnt[C_MISS] += rc != 0;             /* the walk died, or E does not accept */
                    cnt[retry ? C_BAD_RETRY : C_BAD + k]++;
                    if (w[0] >= 0) continue;
                    w[0] = i; w[1] = (long)ov[0]; w[2] = (long)ov[1]; w[3] = retry; w[4] = k; w[5] = rc;
                    memcpy(wg, t, sizeof(long) * (size_t)(2 * f.ng + 2));
                    memcpy(wg + 1000, o, sizeof(long) * (size_t)(2 * f.ng + 2));
                }
            }
            last = S;
            if (n <= every) p++;                        /* one position on: the next start sees another byte before it */
            else p = E + (E == S);
            while (utf && p < n && (b[p] & 0xc0) == 0x80) p++;
        }
        free(b);
    }
    pcre2_match_data_free(md); pcre2_match_context_free(mc); pcre2_code_free(pc);
    return 0;
}
