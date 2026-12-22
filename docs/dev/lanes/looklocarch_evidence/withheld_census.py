#!/usr/bin/env python3
"""SUPERSEDED by primed_census.py (review r268 F21: `-fno-req-handoff` also drops lookahead bytes, so it over-counts).
looklocarch: how many corpus lookbehind patterns lose the wide run to `rb_top_back_displaces`.

usage: python3 -I withheld_census.py REPO PCREC ANALYSIS_DIR SCRATCH_DIR
Compiles every distinct corpus pattern containing `(?<=` as is and with `-fno-req-handoff` (which makes
the walk's `fwd_reentry` false, so BACK's run is stated wherever the run choice takes it) and compares
the `RX_REQ_RUN` stamp. `two-literal-bytes` counts artifacts with memchr calls on two or more different
literal bytes: a ceiling for "two searches disagree" (an alternation also has two)."""
import collections, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
REPO, B, A, OUT = sys.argv[1:5]
sys.path.insert(0, REPO + '/scripts')
import emit_sweep as es

pats = sorted({p for _, _, p in es.enumerate_corpus(B, REPO, 30)})
lb = [p for p in pats if (b'(?<=' if isinstance(p, bytes) else '(?<=') in p]
print('distinct', len(pats), 'with (?<=', len(lb))

def st(p, extra):
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        o = d + '/o.c'
        r = subprocess.run([B, '--features', 'all', '-p', 'rx', '-o', o] + extra + ['--pattern', p],
                           capture_output=True)
        if r.returncode:
            return None
        t = open(o, errors='replace').read()
    g = lambda k: (re.findall(r'#define RX_' + k + r' +(.*)', t) or [''])[0].strip('"')
    return g('REQ_RUN').split('@')[0], g('ENGINE'), re.findall(r'memchr\([^;]*?, *(\d+),', t)

for enc, tab in (('byte', []), ('utf8', []), ('utf8', ['-I', A, '--analysis', 'u8g2s30'])):
    base = ['-e', enc] + tab
    with ThreadPoolExecutor(6) as ex:
        rs = [r for r in ex.map(lambda p: (st(p, base), st(p, base + ['-fno-req-handoff'])), lb)
              if r[0] and r[1]]
    w = [r for r in rs if r[0][0] != r[1][0]]
    eng = collections.Counter(r[0][1] for r in w)
    two = [r for r in rs if len(set(r[0][2])) > 1]
    print(enc, tab[-1:], 'compiled', len(rs), 'withheld', len(w), dict(eng),
          'two-literal-bytes', len(two), 'of them withheld', sum(r in two for r in w),
          'first search byte moves', sum(bool(r[0][2] and r[1][2]) and r[0][2][0] != r[1][2][0] for r in w))
