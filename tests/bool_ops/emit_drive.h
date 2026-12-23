/* tests/bool_ops/emit_drive.h -- [CHECKERS] U7d: asks the artifacts emit_check.c wrote in front of it. Included, not
 * linked: the types are the artifacts' own.
 *
 *   PROGRAM ANSWERS   the answer file the artifacts were written from. Of every program and subject:
 *                       SEARCHED   <p>_search from 0
 *                       anchored   <p>_match at every start up to the match (all of them where there is none): it must
 *                                  fail before the match and give the match's length on it. A program with a `\G`
 *                                  is asked at 0 only: there `\G` is where the call starts. <p>_match_caps must say the same
 *                       FIND-ALL   <p>_next until it ends; <p>_next_n, 3 at a time, must give the same matches
 *                       later      <p>_search from the first match's start (that match) and from its end (the second of
 *                                  FIND-ALL, where the first is not empty); with no match, from the middle and the end
 *                                  (none). Not asked of a program with a `\G`
 *                       WHOLE      <w>_match at 0, of the artifact of `(?:P)\z`
 *                     `?` in an answer field: not asked. Prints one COUNT line, the routes taken in it; exit 1 on a wrong one.
 * Every artifact must be a DFA one: no other engine carries a filter. */
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    int refused;                /* 1: refused as it should be; 0 without `search`: refused and should not be */
    int (*search)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
    ptrdiff_t (*match)(const rx_ctx *);
    ptrdiff_t (*match_caps)(const rx_ctx *, ptrdiff_t (*)[2]);
    ptrdiff_t (*whole)(const rx_ctx *);
    int (*next)(rx_iter *, ptrdiff_t (*)[2]);
    size_t (*next_n)(rx_iter *, ptrdiff_t (*)[2], size_t);
    const struct rx_info *info, *whole_info;
    const char *engine, *sel, *scan, *retry, *form;     /* the artifact's own stamps */
} Program;
#define PROGRAM(p, P, w) { 0, p##_search, p##_match, p##_match_caps, w##_match, p##_next, p##_next_n, &p##_info, &w##_info, \
                           P##_ENGINE, P##_ENGINE_SEL, P##_DFA_SCAN, P##_ITER_RETRY, P##_DFA_MATCH }

enum { D_SUBJ = 256, D_LEN = 512, D_ANS = 1024 };

/* The routes a run must have taken, and whether `p` took route `r`. */
static const char *const routes[] = { "unanchored", "attempt", "rev-end", "cover", "landmark-walk", "compound", "empty",
                                      "retry", "size-retry", "search-filter" };
enum { NROUTE = sizeof routes / sizeof *routes };
static int takes(const Program *p, int r)
{
    if (r < 7) return !strcmp(p->scan, routes[r]);
    if (r == 7) return !strcmp(p->retry, "retry");
    if (r == 8) return !strcmp(p->sel, "size-cap-retry");
    return !strcmp(p->form, "search-filter");
}

/* Asks the search of `p` from `at`: it must give `a` to `b` (`a` < 0: no match). */
static void later(const Program *p, const unsigned char *s, size_t n, size_t at, ptrdiff_t a, ptrdiff_t b, char *odd, size_t oddcap)
{
    ptrdiff_t c[1][2] = { { -1, -1 } };
    const int rc = p->search(s, n, at, c);
    if (!odd[0] && (rc != (a >= 0) || (a >= 0 && (c[0][0] != a || c[0][1] != b))))
        snprintf(odd, oddcap, "searched from %zu gives rc %d, %td to %td, not %td to %td", at, rc, c[0][0], c[0][1], a, b);
}

/* Writes SEARCHED:FIND-ALL of `p` on `s` to `out`; notes an answer of another entry that disagrees with them in `odd`. */
static void ask(const Program *p, bool gst, const unsigned char *s, size_t n, char *out, size_t cap, char *odd, size_t oddcap)
{
    ptrdiff_t c[1][2] = { { -1, -1 } };
    const int rc = p->search(s, n, 0, c);
    size_t at = rc == 1 ? (size_t)snprintf(out, cap, "%td,%td:", c[0][0], c[0][1]) : (size_t)snprintf(out, cap, rc ? "rc %d:" : "-:", rc);
    odd[0] = 0;
    for (size_t i = 0; i <= (gst ? 0 : rc == 1 ? (size_t)c[0][0] : n); i++) {
        if (p->info->encoding && i < n && (s[i] & 0xC0) == 0x80) continue;    /* no character starts here */
        const rx_ctx ctx = { .subject = s, .len = n, .pos = i };
        const ptrdiff_t got = p->match(&ctx), want = rc == 1 && i == (size_t)c[0][0] ? c[0][1] - c[0][0] : -1;
        if (got != want && !odd[0]) snprintf(odd, oddcap, "matched at %zu gives %td, the search says %td", i, got, want);
        ptrdiff_t k[1][2] = { { -1, -1 } };
        const ptrdiff_t caps = p->match_caps(&ctx, k);
        if (!odd[0] && (caps != want || (want >= 0 && (k[0][0] != (ptrdiff_t)i || k[0][1] != (ptrdiff_t)i + want))))
            snprintf(odd, oddcap, "match_caps at %zu gives %td, %td to %td, not %td", i, caps, k[0][0], k[0][1], want);
    }
    rx_iter it = rx_iter_init(s, n), batch = rx_iter_init(s, n);
    const size_t head = at;
    ptrdiff_t first[2] = { -1, -1 }, second[2] = { -1, -1 }, b[3][2];
    size_t have = 0, nb = 0, seen = 0;
    int m;
    while ((m = p->next(&it, c)) == 1 && at + 48 < cap) {
        at += (size_t)snprintf(out + at, cap - at, "%s%td,%td", at == head ? "" : ";", c[0][0], c[0][1]);
        if (seen < 2) memcpy(seen ? second : first, c[0], sizeof first);
        if (nb == have) { have = p->next_n(&batch, b, 3); nb = 0; }
        if (!odd[0] && (nb == have || b[nb][0] != c[0][0] || b[nb][1] != c[0][1]))
            snprintf(odd, oddcap, "next_n: match %zu is not %td to %td", seen, c[0][0], c[0][1]);
        nb++;
        seen++;
    }
    if (m == 0 && !odd[0] && (nb != have || p->next_n(&batch, b, 3) != 0)) snprintf(odd, oddcap, "next_n gives more than %zu matches", seen);
    if (!gst && rc == 1 && seen) {
        later(p, s, n, (size_t)first[0], first[0], first[1], odd, oddcap);
        if (first[1] > first[0]) later(p, s, n, (size_t)first[1], second[0], second[1], odd, oddcap);
    } else if (!gst) {
        size_t mid = n / 2;
        while (p->info->encoding && mid < n && (s[mid] & 0xC0) == 0x80) mid++;    /* to a character's start */
        later(p, s, n, mid, -1, -1, odd, oddcap);
        later(p, s, n, n, -1, -1, odd, oddcap);
    }
    if (m < 0) snprintf(out + at, cap - at, "rc %d", m);
    else if (at == head) snprintf(out + at, cap - at, "-");
}

/* `got` against the answer `want`, a leading `?` for "not asked". */
static int field_ok(const char *want, size_t n, const char *got) { return (n == 1 && *want == '?') || (strlen(got) == n && !memcmp(want, got, n)); }

static int drive(const Program *ps, int np, int argc, char **argv)
{
    static char line[8192], pat[8192], got[D_ANS], odd[128];
    static unsigned char subj[D_SUBJ][D_LEN];
    static size_t len[D_SUBJ];
    long cases = 0, matches = 0, wrong = 0, refused = 0, route[NROUTE] = { 0 };
    int nsubj = 0, at = -1, i = -1;
    FILE *f = argc == 2 ? fopen(argv[1], "r") : NULL;
    if (!f) { fprintf(stderr, "usage: PROGRAM ANSWERS\n"); return 2; }
    bool listing = false;
    while (fgets(line, sizeof line, f)) {
        line[strcspn(line, "\n")] = 0;
        /* a `U` or `P` line ends the program before it */
        if (line[1] == '\t' && at >= 0 && at != nsubj) return fprintf(stderr, "%s: %d of %d answers\n", pat, at, nsubj), 2;
        if (line[0] == 'U' && line[1] == '\t') {
            if (!listing) nsubj = 0;                    /* a new list of subjects, for the programs after it */
            listing = true;
            at = -1;
            if (nsubj == D_SUBJ) return fprintf(stderr, "too many subjects\n"), 2;
            size_t n = 0;
            for (const char *t = line + 2; *t && n < D_LEN; t++) subj[nsubj][n++] = t[0] == '\\' && t[1] == 'n' ? (t++, '\n') : (unsigned char)*t;
            len[nsubj++] = n;
        } else if (line[0] == 'P' && line[1] == '\t') {
            listing = false;
            if (++i == np) return fprintf(stderr, "more programs than artifacts\n"), 2;
            snprintf(pat, sizeof pat, "%s", line + 2);
            at = 0;
            const Program *p = &ps[i];
            if (line[strlen(line) - 1] == 'R') { refused++; wrong += p->refused != 1; at = -1; continue; }
            if (!p->search) { wrong++; continue; }
            for (int r = 0; r < NROUTE; r++) route[r] += takes(p, r);
            if (strcmp(p->engine, "dfa") || p->whole_info->engine != PCREC_ENGINE_DFA) { wrong++; fprintf(stderr, "WRONG %s: engine %s\n", pat, p->engine); }
        } else {
            char *a = strchr(line, ':');
            if (i < 0 || at < 0 || at >= nsubj || !a || a != line + 1) return fprintf(stderr, "bad line: %s\n", line), 2;
            const Program *p = &ps[i];
            const int j = at++;
            cases++;
            matches += a[1] != '-' && a[1] != '?';
            if (!p->search) { wrong++; continue; }
            ask(p, strstr(pat, "\\G") != NULL, subj[j], len[j], got, sizeof got, odd, sizeof odd);
            const rx_ctx ctx = { .subject = subj[j], .len = len[j], .pos = 0 };
            const char whole[2] = { p->whole(&ctx) == (ptrdiff_t)len[j] ? '1' : '0', 0 };
            char *g2 = strchr(got, ':'), *a2 = strchr(a + 1, ':');
            if (!a2) return fprintf(stderr, "bad line: %s\n", line), 2;
            *g2 = 0;
            if (!field_ok(line, 1, whole) || !field_ok(a + 1, (size_t)(a2 - a - 1), got) || !field_ok(a2 + 1, strlen(a2 + 1), g2 + 1) || odd[0])
                if (wrong++ < 20) fprintf(stderr, "WRONG %s on \"%.*s\": got %s:%s:%s, want %s %s\n", pat, (int)len[j], (const char *)subj[j], whole, got, g2 + 1, line, odd);
        }
    }
    fclose(f);
    if (at >= 0 && at != nsubj) return fprintf(stderr, "%s: %d of %d answers\n", pat, at, nsubj), 2;
    if (i + 1 != np) return fprintf(stderr, "%d programs, %d artifacts\n", i + 1, np), 2;
    printf("COUNT programs=%d refused=%ld cases=%ld matches=%ld", np, refused, cases, matches);
    for (int r = 0; r < NROUTE; r++) printf(" %s=%ld", routes[r], route[r]);
    printf(" wrong=%ld\n", wrong);
    return wrong != 0;
}
