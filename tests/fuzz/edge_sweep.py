#!/usr/bin/env python3
"""edge_sweep.py -- the DFA scan loop's dead state, against libpcre2 (K224).

Opt-in, run by hand:  python3 tests/fuzz/edge_sweep.py [--patterns 20000]
[--seed 1] [--jobs 3] [--pcrec build/pcrec]. Exit 0 iff no wrong answer, no
read at the dead state and no sanitizer report.

WHAT IT ASKS. A bounded run whose fall-through is dead is the one place the
scan loop learns "dead" from something other than a table step. So the
patterns are bounded repeats beside end anchors, word boundaries, lookarounds
and classes, and the subjects are BUILT FROM THE PATTERN's own repeats, each
filled to its bound, one short of it and past it: random subjects over a wide
alphabet almost never do that.

HOW IT SEES THE BUG. Each artifact is compiled at -O0 under
ASan+UBSan, and its state accessors (`_step`, `_accepts`, `_accepts_class`,
`_row`) are given one more line first: a report when the state is the dead
value. A sanitizer alone is not enough (the dead cell indexes 64 KB past a
table, which can be another object's valid memory), and an answer alone is
not (the stray cell usually leads to "no match", often the right answer). The
same rewrite marks the edge block's dead exit, so the run counts how many
patterns hold a dead-ending edge and how many subjects fill one, per machine.

Every entry is compared: `_search` from every start, `_match` at every
position, and the find-all iterator (which reaches the retry machine)."""
import argparse
import collections
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../lib'))
import pcrec_tmproot  # noqa: F401,E402  (roots tempfile under scripts/tmpdir.sh)

ROOT = os.path.dirname(os.path.dirname(HERE))
SAN = ['-O0', '-std=gnu11', '-w', '-fsanitize=address,undefined',
       '-fno-sanitize-recover=undefined']
BATCH = 40      # patterns per binary

# ---- patterns: (text, a member, a non-member) atoms and their repeats -------

ATOMS = [('a', 'a', 'b'), ('b', 'b', 'a'), ('[^a]', 'b', 'a'), ('[^b]', 'a', 'b'),
         ('[ab]', 'ab', '1'), ('[a-c]', 'abc', ' '), (r'\d', '1', 'a'),
         (r'\D', 'a ', '1'), (r'\w', 'a1', ' '), (r'\W', ' ', 'a'),
         (r'\s', ' \n', 'a'), (r'\S', 'a1', ' '), ('.', 'a1 ', '\n'), (r'\n', '\n', 'a')]
ATOMS8 = ATOMS + [('é', 'é', 'a'), ('[^é]', 'a€', 'é'), ('[à-ü]', 'éà', 'a'),
                  (r'\p{L}', 'aéλ', '1'), (r'\P{L}', '1€', 'é'), ('[aé]', 'aé', 'b')]
QUANTS = [(0, 1), (0, 2), (0, 2), (0, 3), (1, 2), (1, 2), (1, 3), (2, 2), (2, 3),
          (3, 3), (2, 4), (0, 5), (1, 5), (0, None), (1, None)]
ENDS = ['$', '$', '$', r'\z', r'\z', r'\Z', '(?m:$)', '(?m:$)', r'\b', r'\B', '', '', 'LA', 'LA']
FLAGS = [([], 30), (['--engine=dfa'], 20), (['-fno-rev-end'], 12),
         (['-fno-rev-end', '--harness=no-start-width', '--harness=no-start-landing'], 8),
         (['--harness=no-premul-table'], 12),
         (['--harness=no-premul-table', '-fno-rev-end'], 8)]


def quant(lo, hi):
    if hi is None:
        return '*' if lo == 0 else '+'
    if (lo, hi) == (0, 1):
        return '?'
    return '{%d}' % lo if lo == hi else '{%d,%d}' % (lo, hi)


class Gen:
    """One random pattern: its text and the pieces its subjects are built from."""

    def __init__(self, rnd, atoms):
        self.r, self.atoms = rnd, atoms
        self.reps = []              # (members, non-member, lo, hi)
        self.text = self.top()

    def atom(self):
        return self.r.choice(self.atoms)

    def rep(self):
        r, (t, mem, non) = self.r, self.atom()
        if r.random() < 0.35:
            self.reps.append((mem, non, 1, 1))
            return t
        lo, hi = r.choice(QUANTS)
        self.reps.append((mem, non, lo, hi))
        if hi is not None and r.random() < 0.3:     # spelled out: aa?, aaa?
            return t * lo + (t + '?' if hi > lo else '') if hi - lo <= 1 else t + quant(lo, hi)
        lazy = '?' if r.random() < 0.1 and hi != lo else ''
        return t + quant(lo, hi) + lazy

    def look(self, ahead):
        t, mem, non = self.atom()
        q = self.r.choice(['', '', '{2}', '{1,2}'])
        if not ahead and '{1,' in q:
            q = ''
        op = self.r.choice(['=', '!']) if ahead else self.r.choice(['<=', '<!'])
        return '(?%s%s%s)' % (op, t, q)

    def seq(self, n):
        out = []
        for _ in range(n):
            x = self.r.random()
            if x < 0.10:
                out.append(self.r.choice([r'\b', r'\B']))
            elif x < 0.16:
                out.append(self.look(self.r.random() < 0.5))
            out.append(self.rep())
        return ''.join(out)

    def top(self):
        r = self.r
        body = self.seq(r.randint(1, 3))
        x = r.random()
        if x < 0.18:
            body = '(?:%s)%s' % (body, r.choice(['+', '*', '?', '{2}', '{1,2}']))
        elif x < 0.30:
            body = '(?:%s|%s)' % (body, self.seq(r.randint(1, 2)))
        if x > 0.8:
            body += self.seq(1)
        end = r.choice(ENDS)
        return body + (self.look(True) if end == 'LA' else end)

    def subjects(self, n):
        r, out = self.r, set()
        fills = [k for k in self.reps if k[3] not in (None, 1)] or self.reps
        for _ in range(n * 3):
            if len(out) >= n:
                break
            x = r.random()
            if x < 0.6:                 # the whole pattern, runs filled or passed
                s = ''
                for mem, non, lo, hi in self.reps:
                    top = 4 if hi is None else hi
                    k = r.choice([lo, top, top, top + 1, max(lo, top - 1)])
                    s += ''.join(r.choice(mem) for _ in range(k))
            else:                       # one run alone, filled, passed or doubled
                mem, non, lo, hi = r.choice(fills)
                top = 4 if hi is None else hi
                k = r.choice([top, top + 1, top + 2, 2 * top, 2 * top + 1])
                c = r.choice(mem)
                s = ''.join(c if x < 0.8 else r.choice(mem) for _ in range(k))
            if r.random() < 0.4:
                s = r.choice([a[1] for a in self.atoms] + [' ', 'b'])[0] + s
            if r.random() < 0.3:
                s += r.choice(['a', 'b', '1', ' ', '\n', self.reps[-1][1]])
            if r.random() < 0.25:
                s += '\n'
            out.add(s[:16])
        return sorted(out)


# ---- the artifact, instrumented ---------------------------------------------

ACC = re.compile(r'(static inline \S+ rx\d+_(\w+?)_(?:step|accepts|accepts_class|row)'
                 r'\([^)]*\brx\d+_\w+_state s\b[^)]*\)\s*\{ )')
FULL = re.compile(r'(if \(scan_run_length == \d+UL\) \{\n)((?:[^\n]*\n){0,3}?)(\s*)'
                  r'(break;   // dead: no match can continue|(\w+)_state = (?:65535|-1);)')


def instrument(text):
    """-> (text, machines with a dead-ending edge)"""
    dead = {m: ('65535' if '== 65535' in x else '-1')
            for m, x in re.findall(r'rx\d+_(\w+?)_is_dead\(\S+ s\) \{ return ([^;]*);', text)}
    text = ACC.sub(lambda g: '%sif ((int)s == %s) es_dead("%s"); ' %
                   (g[1], dead[g[2]], g[2]), text)
    edges = []

    def full(g):
        # the machine whose edge this is: the nearest `if (<m>_state == N` above
        m = re.findall(r'if \((\w+)_state == -?\d+ && ', text[:g.start()])[-1]
        edges.append(m)
        return '%s%s%ses_full("%s"); %s' % (g[1], g[2], g[3], m, g[4])
    return FULL.sub(full, text), edges


GLUE = '''
struct es_pat { const char *pat; int utf; int (*s)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
 ptrdiff_t (*m)(const rx_ctx *); int (*n)(rx_iter *, ptrdiff_t (*)[2]); int nc; const char *const *subj; const int *slen; int ns; int id; };
'''

DRIVER = r'''
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <setjmp.h>
#include <stdio.h>
#include <string.h>
extern const struct es_pat *const es_all[];
extern const int es_nall;
static jmp_buf es_jb;
static int es_filled; static const char *es_m[8]; static int es_nm;
static const char *es_deadm;
void es_dead(const char *m) { es_deadm = m; longjmp(es_jb, 1); }
void es_full(const char *m) { es_filled = 1; for (int i = 0; i < es_nm; i++) if (!strcmp(es_m[i], m)) return; if (es_nm < 8) es_m[es_nm++] = m; }
static const struct es_pat *P; static const unsigned char *S; static size_t N; static int si;
static void bad(const char *k, size_t at, long a, long b, long c, long d)
{ printf("BAD %d %s subj=%d at=%zu pcrec=%ld,%ld pcre2=%ld,%ld\n", P->id, k, si, at, a, b, c, d); }
static int adv(size_t p) { size_t q = p + 1; if (P->utf) while (q < N && (S[q] & 0xC0) == 0x80) q++; return (int)(q - p); }
int main(void)
{
  long cells = 0, npat = 0;
  for (int k = 0; k < es_nall; k++) {
    P = es_all[k]; int en; PCRE2_SIZE eo; size_t *ov;
    pcre2_code *re = pcre2_compile((PCRE2_SPTR)P->pat, PCRE2_ZERO_TERMINATED, P->utf ? PCRE2_UTF : 0, &en, &eo, 0);
    if (!re) { printf("PERR %d\n", P->id); continue; }
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, 0); ov = pcre2_get_ovector_pointer(md);
    npat++; es_nm = 0; int fills = 0; volatile int deads = 0;
    ptrdiff_t caps[32][2];
    for (si = 0; si < P->ns; si++) {
      N = (size_t)P->slen[si]; unsigned char *h = malloc(N ? N : 1); memcpy(h, P->subj[si], N); S = h; es_filled = 0;
      volatile size_t at;
      for (at = 0; at <= N; at++) {
        if (P->utf && at < N && (S[at] & 0xC0) == 0x80) continue;
        cells += 2;
        int rc = pcre2_match(re, S, N, at, 0, md, 0); long a = rc > 0 ? (long)ov[0] : -1, b = rc > 0 ? (long)ov[1] : -1;
        if (setjmp(es_jb)) { if (!deads++) printf("DEAD %d search %s subj=%d at=%zu\n", P->id, es_deadm, si, (size_t)at); }
        else { int r = P->s(S, N, at, caps); long c = r == 1 ? caps[0][0] : -1, d = r == 1 ? caps[0][1] : -1;
          if (r < 0) printf("GAVE %d %d\n", P->id, r); else if (a != c || b != d) bad("search", at, c, d, a, b); }
        rc = pcre2_match(re, S, N, at, PCRE2_ANCHORED, md, 0); a = rc > 0 ? (long)(ov[1] - at) : -1;
        if (setjmp(es_jb)) { if (!deads++) printf("DEAD %d match %s subj=%d at=%zu\n", P->id, es_deadm, si, (size_t)at); }
        else { rx_ctx cx = { .subject = S, .len = N, .pos = at }; long c = P->m(&cx);
          if (c < -1) printf("GAVE %d %ld\n", P->id, c); else if (a != c) bad("match", at, c, 0, a, 0); }
      }
      /* find-all: libpcre2's documented loop */
      if (setjmp(es_jb)) { if (!deads++) printf("DEAD %d next %s subj=%d at=0\n", P->id, es_deadm, si); }
      else {
        rx_iter it = rx_iter_init(S, N); size_t lo = 0; uint32_t o = 0; int i = 0; cells++;
        for (;; i++) {
          int rc;
          for (;;) { if (lo > N) { rc = -1; break; }
            rc = pcre2_match(re, S, N, lo, o, md, 0); if (rc > 0 || !o) break;
            o = 0; lo += lo < N ? (size_t)adv(lo) : 1; }
          int r = P->n(&it, caps);
          if ((rc > 0) != (r == 1)) { bad("next", (size_t)i, r, it.rc, rc, 0); break; }
          if (r != 1) break;
          if (caps[0][0] != (ptrdiff_t)ov[0] || caps[0][1] != (ptrdiff_t)ov[1]) { bad("next", (size_t)i, caps[0][0], caps[0][1], (long)ov[0], (long)ov[1]); break; }
          lo = ov[1]; o = ov[0] == ov[1] ? PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED : 0;
        }
      }
      fills += es_filled; free(h);
    }
    if (es_nm) { printf("FILL %d %d", P->id, fills); for (int i = 0; i < es_nm; i++) printf(" %s", es_m[i]); printf("\n"); }
    if (deads) printf("DEADS %d %d\n", P->id, deads);
    pcre2_match_data_free(md); pcre2_code_free(re);
  }
  printf("DONE %ld %ld\n", npat, cells);
  return 0;
}
'''


def cstr(b):
    return '"' + ''.join('\\%03o' % x for x in b) + '"'


def batch(a, first, cases):
    """Build and run one binary; returns the tallies and the report lines."""
    st, rep = collections.Counter(), []
    with tempfile.TemporaryDirectory(prefix='edgesweep') as tmp:
        ids, files = {}, []
        for i, (pat, utf, fl, subs) in enumerate(cases, first):
            exe = a.pcrec
            if any(f.startswith('--harness') for f in fl):
                exe = os.path.join(os.path.dirname(a.pcrec), 'pcrec-harness')
            r = subprocess.run([exe, '-p', 'rx%d' % i, '--features', 'all', *fl]
                               + (['-e', 'utf8'] if utf else [])
                               + ['-o', '-', '--pattern', pat], capture_output=True, timeout=60)
            if r.returncode:
                st['refused'] += 1
                if re.search(b'internal error|unknown option', r.stderr) or r.returncode < 0:
                    rep.append('ICE %r %s %s' % (pat, fl, r.stderr[-200:]))
                continue
            text, edges = instrument(r.stdout.decode('utf-8', 'surrogateescape'))
            st['engine-' + ('dfa' if '_ENGINE "dfa"' in text else 'vm')] += 1
            st['utf8' if utf else 'byte'] += 1
            ids[i] = (pat, utf, fl, subs, sorted(set(edges)))
            for m in set(edges):
                st['edge-' + m] += 1
            st['edge-any'] += bool(edges)
            st['edge-utf8'] += bool(edges and utf)
            sb = [s.encode() for s in subs]
            f = os.path.join(tmp, 'p%d.c' % i)
            with open(f, 'w', encoding='utf-8', errors='surrogateescape') as h:
                h.write('void es_dead(const char *); void es_full(const char *);\n')
                h.write(text + GLUE)
                h.write('static const char *const es_s[] = { %s };\n' % ', '.join(map(cstr, sb)))
                h.write('static const int es_l[] = { %s };\n' % ', '.join(str(len(x)) for x in sb))
                h.write('const struct es_pat es_p%d = { %s, %d, rx%d_search, rx%d_match, rx%d_next, '
                        'RX%d_NCAPS, es_s, es_l, %d, %d };\n'
                        % (i, cstr(pat.encode()), utf, i, i, i, i, len(sb), i))
            r = subprocess.run(['gcc', *SAN, '-c', '-o', f[:-1] + 'o', f], capture_output=True)
            if r.returncode:
                rep.append('GCC %r %s %s' % (pat, fl, r.stderr[-300:]))
                del ids[i]
                continue
            files.append(f[:-1] + 'o')
        if not ids:
            return st, rep
        d = os.path.join(tmp, 'drv.c')
        head = subprocess.run([a.pcrec, '-p', 'rx', '-o', '-', '--pattern', 'a'],
                              capture_output=True, text=True).stdout
        with open(d, 'w') as h:
            h.write(head[:head.index('int rx_search(')] + '\n#include <stdlib.h>\n' + GLUE
                    + ''.join('extern const struct es_pat es_p%d;\n' % i for i in ids) + DRIVER
                    + 'const struct es_pat *const es_all[] = { %s };\nconst int es_nall = %d;\n'
                    % (', '.join('&es_p%d' % i for i in ids), len(ids)))
        exe = os.path.join(tmp, 'drv')
        r = subprocess.run(['gcc', *SAN, '-o', exe, d, *files, '-lpcre2-8'], capture_output=True)
        if r.returncode:
            rep.append('LINK %s' % r.stderr[-1500:].decode())
            return st, rep
        r = subprocess.run([exe], capture_output=True, timeout=600)
        out = r.stdout.decode('utf-8', 'replace').split('\n')
        if r.returncode or not any(x.startswith('DONE') for x in out):
            st['san'] += 1
            rep.append('SAN batch at %d rc=%d %s' % (first, r.returncode, r.stderr[:1500].decode('utf-8', 'replace')))
        for ln in out:
            t = ln.split()
            if not t:
                continue
            if t[0] == 'DONE':
                st['compared'] += int(t[1])
                st['cells'] += int(t[2])
                continue
            st[t[0]] += 1
            if t[0] == 'FILL':
                st['subjects-filling'] += int(t[2])
                for m in t[3:]:
                    st['filled-' + m] += 1
            elif t[0] == 'DEADS':
                st['dead-cells'] += int(t[2])
            elif t[0] in ('BAD', 'DEAD'):
                pat, utf, fl, subs, _ = ids[int(t[1])]
                if t[0] == 'DEAD':
                    st['stepped-dead-' + t[3]] += 1
                k = int(re.search(r'subj=(\d+)', ln)[1])
                rep.append('%s   %r utf=%d %s on %r' % (ln, pat, utf, ' '.join(fl), subs[k]))
    return st, rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--patterns', type=int, default=20000)
    ap.add_argument('--subjects', type=int, default=24)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--pcrec', default=os.path.join(ROOT, 'build', 'pcrec'))
    ap.add_argument('--report', type=int, default=40, help='report lines printed')
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    cases, seen = [], set()
    while len(cases) < a.patterns:
        utf = rnd.random() < 0.35
        g = Gen(rnd, ATOMS8 if utf else ATOMS)
        fl = rnd.choices([f for f, _ in FLAGS], [w for _, w in FLAGS])[0]
        if (g.text, utf, tuple(fl)) in seen:
            continue
        seen.add((g.text, utf, tuple(fl)))
        cases.append((g.text, int(utf), fl, g.subjects(a.subjects)))
    st, rep = collections.Counter(), []
    with ThreadPoolExecutor(a.jobs) as ex:
        for s, r in ex.map(lambda i: batch(a, i, cases[i:i + BATCH]), range(0, len(cases), BATCH)):
            st += s
            rep += r
    for ln in rep[:a.report]:
        print(ln)
    if len(rep) > a.report:
        print('... %d more' % (len(rep) - a.report))
    for k in sorted(st):
        print('%-24s %d' % (k, st[k]))
    wrong = st['BAD'] + st['DEAD'] + st['san'] + sum(not x.startswith(('BAD', 'DEAD', 'SAN')) for x in rep)
    print('edge sweep: seed %d, %d patterns, %d compared, %d hold a dead-ending edge, %d of them filled: %d finding(s)'
          % (a.seed, len(cases), st['compared'], st['edge-any'], st['FILL'], wrong))
    return 1 if wrong or not st['FILL'] else 0


if __name__ == '__main__':
    sys.exit(main())
