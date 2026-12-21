#!/usr/bin/env python3
"""r268 F8 and F1: with BACK's displacement rule forced open, which corpus patterns change run, which of
them re-enter, and in how many the wide run does not contain the landmark it replaces.
usage: python3 -I primed_census.py REPO PCREC PCREC_WIDE ANALYSIS_DIR SCRATCH_DIR
PCREC_WIDE = the same tree with rb_top_back_displaces() returning true (one line)."""
import collections, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
REPO, B, W, A, OUT = sys.argv[1:6]
sys.path.insert(0, REPO + '/scripts')
import emit_sweep as es
pats = sorted({p for _, _, p in es.enumerate_corpus(B, REPO, 30)})
lb = [p for p in pats if (b'(?<=' if isinstance(p, bytes) else '(?<=') in p]
print('with (?<=', len(lb))

def positions(run):
    return re.findall(r'\[[^\]]*\]|[0-9a-f]{2}', run)

def st(b, p, x):
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        if subprocess.run([b, '--features', 'all', '-p', 'rx', '-o', d + '/o.c'] + x + ['--pattern', p],
                          capture_output=True).returncode:
            return None
        t = open(d + '/o.c', errors='replace').read()
    g = lambda k: (re.findall(r'#define RX_' + k + r' +(.*)', t) or [''])[0].strip('"')
    return dict(run=g('REQ_RUN').split('@')[0].split('/')[0], full=g('REQ_RUN'), byte=g('REQ_BYTE'),
                eng=g('ENGINE'), pf=g('DFA_PREFILTER'),
                mem=re.findall(r'memchr\([^;]*?, *(\d+),', t))

def contains(o, n):
    w = positions(n['run']) if n['run'] != 'none' else []
    if o['run'] != 'none':
        r = positions(o['run'])
        return any(w[i:i + len(r)] == r for i in range(len(w) - len(r) + 1))
    return o['byte'] == 'none' or '%02x' % int(o['byte']) in w

for enc, x in (('byte', ['-e', 'byte']), ('utf8', ['-e', 'utf8']),
               ('utf8+30', ['-e', 'utf8', '-I', A, '--analysis', 'u8g2s30'])):
    with ThreadPoolExecutor(4) as ex:
        rs = [(p, o, n) for p, o, n in ex.map(lambda p: (p, st(B, p, x), st(W, p, x)), lb) if o and n]
    mv = [r for r in rs if r[1]['full'].split('@')[0] != r[2]['full'].split('@')[0]]
    d = [r for r in mv if r[2]['eng'] == 'dfa']
    re_ = lambda r, i: r[i]['pf'] == 'handoff'
    print(enc, 'compiled', len(rs), 'run changes', len(mv), dict(collections.Counter(r[2]['eng'] for r in mv)))
    print('  dfa: re-enters with the wide run', sum(re_(r, 2) for r in d), 'before too', sum(re_(r, 1) and re_(r, 2) for r in d),
          'lost', sum(re_(r, 1) and not re_(r, 2) for r in d))
    print('  vm: no DFA prefilter', sum(r[1]['pf'] == '' for r in mv if r[2]['eng'] == 'vm'), 'hybrid', sum(r[1]['pf'] != '' for r in mv if r[2]['eng'] == 'vm'))
    print('  all: first memchr byte moves', sum(bool(r[1]['mem'] and r[2]['mem']) and r[1]['mem'][0] != r[2]['mem'][0] for r in mv),
          'artifacts with two or more literal memchr bytes today', sum(len(set(o['mem'])) > 1 for _, o, _ in rs))
    nc = [r for r in d if not contains(r[1], r[2])]
    print('  dfa: old landmark not in the wide run', len(nc), 're-entering', sum(re_(r, 2) for r in nc), [r[0] for r in nc][:6])
