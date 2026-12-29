#!/usr/bin/env python3
"""tests/lookaround/k277_run_sweep.py [K277] -- opt-in answer sweep: counted
runs beside pending lookarounds, on every short text, against libpcre2.

    python3 -I tests/lookaround/k277_run_sweep.py [--bin PCREC] [-n 50000]
            [--seed 1] [--jobs 6] [--show 20] [--len 9]

It knows nothing of the scan edge or the record rule it was written for. A
pattern is two or three items out of: a lookaround of one to five characters
(ahead or behind, either sign; required, optional in five spellings, or beside
another branch), and a counted run of a letter, a class or a two-letter group;
with an end (`$`, `\\z`, `\\Z`, `\\b`, a letter, a lookaround) and at times a
loop round it all. One in eight is compiled for utf8. Each pattern is compiled by
default, with -fno-rev-end (the other reverse walk) and with --engine=vm; a
switch that gives the default's C is not run twice. TEXTS: every text over `ab`
to --len letters (9), every text over `ab` and newline to 6, and the runs
a^i b a^j to 16; each searched from positions 0, 1, 3 and 5. libpcre2 is asked
without its auto-possession, which loses matches (docs/dev/upstream_issues.md
U30: `b?(?:ab)?+(?:(?<=.)|b?)b` on `b`), and with the JIT; where
it disagrees with pcrec the interpreter decides, and the pattern is listed (JIT).

It exits 1 on a wrong answer or a give-up, and on a population that proves
nothing: fewer than half of the patterns on the DFA, or none of them with a run
collapsed in a reverse walk that keeps the least start (REACH)."""
import argparse
import collections
import concurrent.futures
import os
import random
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tests', 'lib'))
import pcrec_tmproot  # noqa: E402,F401  roots tempfile + TMPDIR (scripts/tmpdir.sh)

BATCH = 25
FORMS = [('default', ()), ('no-rev-end', ('-fno-rev-end',)), ('vm', ('--engine=vm',))]
UNIT = ['a', 'a', 'a', 'a', 'b', '[ab]', r'\w', '[^b]', '.', '(?:ab)', '(?:a|ba)']
CH = ['a', 'a', 'a', 'a', 'b', '[ab]', '.', r'\w']
SHAPE = ['%s', '%s', '(?:%s|)', '(?:%s|)', '(?:|%s)', '(?:%s)?', '(?:%s|b)', '(?:%s|b?)', '(?:%sa|)']
ENDS = ['', '$', '$', '$', r'\z', r'\Z', r'\b', r'\B', 'b', '(?=b|$)', '(?!a)', 'a?$', '(?<=aa)', '(?<=ab)$']
WRAP = ['%s'] * 8 + ['(?:%s){1,3}', '(?:%s|b)', '(?:%s)+', '^%s', r'\b%s', 'b?%s']


def look(r):
    body = ''.join(r.choice(CH) for _ in range(r.randint(1, 5)))
    return r.choice(['(?<=%s)'] * 5 + ['(?<!%s)', '(?<!%s)', '(?=%s)', '(?=%s)', '(?!%s)']) % body


def run(r):
    lo = r.randint(0, 4)
    hi = r.choice(['%d,%d' % (lo, lo + r.randint(1, 5))] * 5 + ['%d' % (lo + 1), '%d,' % lo])
    return r.choice(UNIT) + '{%s}' % hi + r.choice(['', '', '', '', '?', '+'])


def gen(r):
    items = [r.choice(SHAPE) % look(r), run(r)]
    if r.random() < .35:
        items.append(run(r) if r.random() < .6 else r.choice(SHAPE) % look(r))
    if r.random() < .3:
        r.shuffle(items)
    return r.choice(WRAP) % ''.join(items) + r.choice(ENDS), r.random() < .125


JUDGE = r'''
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stddef.h>
#include <string.h>
typedef int Fn(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
typedef struct { int id, utf; const char *pat; Fn *f[3]; } Row;
%s
static Row rows[] = { %s };
static pcre2_code *re; static pcre2_match_data *md; static long bad[3], gave[3], asked, limit, jit; static Row *row;
static void show(const unsigned char *s, size_t n) { for (size_t i = 0; i < n; i++) if (s[i] == '\n') fputs("\\n", stdout); else putchar(s[i]); }
static void ask(const unsigned char *s, size_t n)
{
    static const size_t from[] = { 0, 1, 3, 5 };
    for (int k = 0; k < 4 && from[k] <= n; k++) {
        int rc = pcre2_match(re, s, n, from[k], 0, md, NULL);
        if (rc < 0 && rc != PCRE2_ERROR_NOMATCH) { limit++; continue; }
        size_t *ov = pcre2_get_ovector_pointer(md);
        size_t jo[2] = { ov[0], ov[1] };
        asked++;
        for (int f = 0; f < 3; f++) if (row->f[f]) {
            ptrdiff_t c[4][2] = {{ -1, -1 }};
            int g = row->f[f](s, n, from[k], c);
            if (g < 0) { gave[f]++; continue; }
            if ((g == 1) == (rc > 0) && (rc < 0 || ((size_t)c[0][0] == ov[0] && (size_t)c[0][1] == ov[1]))) continue;
            /* the JIT is fast and at times wrong: the interpreter has the last word */
            int ir = pcre2_match(re, s, n, from[k], PCRE2_NO_JIT, md, NULL);
            jit += (ir > 0) != (rc > 0) || (ir > 0 && (ov[0] != jo[0] || ov[1] != jo[1]));
            rc = ir;
            if ((g == 1) == (rc > 0) && (rc < 0 || ((size_t)c[0][0] == ov[0] && (size_t)c[0][1] == ov[1]))) continue;
            if (!bad[f]++) { printf("WRONG\t%%d\t%%d\t", row->id, f); show(s, n);
                printf("\tfrom %%zu: %%s %%td..%%td, libpcre2 %%s %%zd..%%zd\n", from[k], g ? "match" : "none", c[0][0], c[0][1],
                       rc > 0 ? "match" : "none", rc > 0 ? (ptrdiff_t)ov[0] : -1, rc > 0 ? (ptrdiff_t)ov[1] : -1); }
        }
    }
}
static void all(const char *al, int k, int max)
{
    unsigned char s[32];
    for (int n = 0; n <= max; n++) {
        int d[32] = {0};
        for (;;) {
            for (int i = 0; i < n; i++) s[i] = (unsigned char)al[d[i]];
            ask(s, (size_t)n);
            int i = 0;
            while (i < n && ++d[i] == k) d[i++] = 0;
            if (i == n) break;
        }
    }
}
int main(void)
{
    for (size_t i = 0; i < sizeof rows / sizeof *rows; i++) {
        int e; size_t o; row = &rows[i];
        memset(bad, 0, sizeof bad); memset(gave, 0, sizeof gave); asked = limit = jit = 0;
        re = pcre2_compile((PCRE2_SPTR)row->pat, PCRE2_ZERO_TERMINATED, PCRE2_NO_AUTO_POSSESS | (row->utf ? PCRE2_UTF | PCRE2_UCP : 0), &e, &o, NULL);
        if (!re) { printf("ORACLE\t%%d\tcompile %%d\n", row->id, e); continue; }
        pcre2_jit_compile(re, PCRE2_JIT_COMPLETE);
        md = pcre2_match_data_create_from_pattern(re, NULL);
        all("ab", 2, %d); all("ab\n", 3, 6);
        unsigned char s[40];
        for (int a = 0; a <= 16; a++) for (int b = 0; a + b <= 15; b++) { memset(s, 'a', sizeof s); s[a] = 'b'; ask(s, (size_t)(a + 1 + b)); }
        for (int a = 0; a <= 16; a++) { memset(s, 'a', sizeof s); ask(s, (size_t)a); }
        printf("ROW\t%%d\t%%ld\t%%ld\t%%ld\t%%ld\t%%ld\t%%ld\t%%ld\t%%ld\t%%ld\n", row->id, asked, bad[0], bad[1], bad[2], gave[0], gave[1], gave[2], limit, jit);
        fflush(stdout); pcre2_match_data_free(md); pcre2_code_free(re);
    }
    return 0;
}
'''


def batch(job):
    binary, start, pats, maxlen = job
    out = collections.Counter()
    lines, refused, decl, rows, files = [], [], [], [], []
    with tempfile.TemporaryDirectory(prefix='k277.') as d:
        for i, (p, utf) in enumerate(pats, start):
            fns, seen = [], {}
            for f, (_, sw) in enumerate(FORMS):
                name = 'p%d_%d' % (i, f)
                r = subprocess.run([binary, '--features', 'all', '-p', 'rx', '-o', '-', '--pattern', p,
                                    *(['-e', 'utf8'] if utf else []), *sw], capture_output=True, text=True, timeout=120)
                if r.returncode:
                    if not f:
                        refused.append('%s: %s' % (p, r.stderr.strip()[:160]))
                        out['internal'] += 'internal error' in r.stderr
                        break
                    fns.append('0')
                    continue
                if not f:
                    out['dfa'] += '#define RX_ENGINE "dfa"' in r.stdout
                    # a run collapsed where the start is the least of several
                    out['reach'] += bool(re.search(r'scan_run_length == \d+UL\) \{\n(?:(?!\n    \}).)*?'
                                                   r'rewind_position \+ \d+ < match_start_position', r.stdout, re.S))
                if r.stdout in seen:
                    fns.append('0')
                    continue
                seen[r.stdout] = 1
                path = os.path.join(d, name + '.c')
                with open(path, 'w') as h:
                    h.write('#define rx_search %s_search\n' % name + r.stdout)
                files.append(path)
                decl.append('Fn %s_search;' % name)
                fns.append(name + '_search')
            else:
                rows.append('{ %d, %d, "%s", { %s } }' % (i, utf, p.replace('\\', '\\\\').replace('?', '\\?'), ', '.join(fns)))
        if not rows:
            return out, lines, refused
        for path in files:   # every other external name is the artifact's own
            subprocess.run(['gcc', '-w', '-O0', '-c', '-o', path[:-2] + '.o', path], check=True)
            keep = os.path.basename(path)[:-2] + '_search'
            subprocess.run(['objcopy', '--keep-global-symbol=' + keep, path[:-2] + '.o'], check=True)
        with open(os.path.join(d, 'judge.c'), 'w') as h:
            h.write(JUDGE % ('\n'.join(decl), ',\n'.join(rows), maxlen))
        exe = os.path.join(d, 'judge')
        subprocess.run(['gcc', '-w', '-O1', '-o', exe, os.path.join(d, 'judge.c'), *[p[:-2] + '.o' for p in files],
                        '-lpcre2-8'], check=True)
        r = subprocess.run([exe], capture_output=True, text=True, timeout=1800)
        if r.returncode:
            lines.append('JUDGE DIED rc=%d at batch %d' % (r.returncode, start))
            out['died'] += 1
        for ln in r.stdout.splitlines():
            t = ln.split('\t')
            i = int(t[1])
            p, utf = pats[i - start]
            if t[0] == 'ROW':
                v = [int(x) for x in t[2:]]
                out['ran'] += 1
                out['asked'] += v[0]
                out['limit'] += v[7]
                out['jit'] += bool(v[8])
                if v[8]:
                    lines.append('JIT %s%s' % ('(utf8) ' if utf else '', p))
                out['wrong'] += any(v[1:4])
                out['gaveup'] += any(v[4:7])
                for f, (n, _) in enumerate(FORMS):
                    out['wrong ' + n] += bool(v[1 + f])
                if any(v[4:7]):
                    lines.append('GIVE-UP %s' % p)
            elif t[0] == 'WRONG':
                lines.append('WRONG %s %s%s on "%s" %s' % (FORMS[int(t[2])][0], '(utf8) ' if utf else '', p, t[3], t[4]))
            else:
                out['oracle'] += 1
                lines.append('ORACLE %s %s' % (p, t[2]))
    return out, lines, refused


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bin', default=os.path.join(ROOT, 'build', 'pcrec'))
    ap.add_argument('-n', type=int, default=50000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--show', type=int, default=20)
    ap.add_argument('--len', type=int, default=9)
    a = ap.parse_args()
    r, pats = random.Random(a.seed), {}
    while len(pats) < a.n:
        pats.setdefault(gen(r))
    pats = list(pats)
    jobs = [(a.bin, i, pats[i:i + BATCH], a.len) for i in range(0, len(pats), BATCH)]
    tot, shown, refused = collections.Counter(), 0, []
    with concurrent.futures.ProcessPoolExecutor(a.jobs) as ex:
        for k, (o, lines, ref) in enumerate(ex.map(batch, jobs), 1):
            tot += o
            refused += ref
            for ln in lines:
                shown += 1
                if shown <= a.show:
                    print(ln)
            if k % 100 == 0:
                print('.. %d of %d, wrong %d' % (k * BATCH, len(pats), tot['wrong']), flush=True)
    for ln in refused[:5]:
        print('refused', ln)
    print('k277 sweep: patterns %d ran %d refused %d (internal %d) refused by libpcre2 %d asked %d (libpcre2 gave up on %d more; its JIT wrong on %d patterns) on-dfa %d reach %d'
          % (len(pats), tot['ran'], len(refused), tot['internal'], tot['oracle'], tot['asked'], tot['limit'], tot['jit'], tot['dfa'], tot['reach']))
    ok = not (tot['wrong'] or tot['gaveup'] or tot['died'] or tot['internal'] or tot['oracle'])
    if 2 * tot['dfa'] < tot['ran'] or not tot['reach'] or not tot['ran']:
        ok = False
        print('k277 sweep: the population does not reach the machines it is for')
    print('k277 sweep COMPLETE: wrong %d (%s) give-ups %d %s'
          % (tot['wrong'], ', '.join('%s %d' % (n, tot['wrong ' + n]) for n, _ in FORMS), tot['gaveup'], 'OK' if ok else 'RED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
