"""Exhaustive comparison: literal model (gfmodel) vs libpcre2 (boracle).
usage: python3 -I run.py PATTERNFILE MAXLEN [opts k=v ...]
PATTERNFILE: one pattern per line (# comments).  Subject alphabet = letters of the pattern (max 4) else abc.
"""
import sys, itertools, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfmodel as G

HERE = os.path.dirname(os.path.abspath(__file__))

def letters(p):
    ls = sorted(set(ch for ch in p if ch.isalpha()))
    return ls

def oracle(pat, cases):
    inp = ''.join('%d\t%s\n' % (f, s) for s, f in cases)
    r = subprocess.run([os.environ.get('BORACLE', HERE + '/boracle'), pat], input=inp, capture_output=True, text=True)
    out = r.stdout.split('\n')
    res = []
    for line in out[:len(cases)]:
        res.append(None if line == 'nomatch' else tuple(map(int, line.split())))
    return res

def main():
    pf, maxlen = sys.argv[1], int(sys.argv[2])
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split('='); kw[k] = {'True': True, 'False': False}.get(v, v)
    opts = G.Opts(**kw)
    pats = [l.rstrip('\n') for l in open(pf) if l.strip() and not l.startswith('#')]
    tot = 0; bad_total = 0
    for pat in pats:
        L = letters(pat)
        sub_alpha = L if 3 <= len(L) <= 5 else ((L + [c for c in 'abc' if c not in L])[:3] if len(L) < 3 else L[:5])
        A = sorted(set(sub_alpha) | set(L) | {'#'})
        ast = G.parse(pat)
        fwd = G.Machine(ast, A, 'fwd', opts); rev = G.Machine(ast, A, 'rev', opts)
        cases = []
        for n in range(maxlen + 1):
            for t in itertools.product(sub_alpha, repeat=n):
                s = ''.join(t)
                froms = range(n + 1) if n <= min(maxlen, 5) else [0]
                for f in froms: cases.append((s, f))
        want = oracle(pat, cases)
        bad = []; fbad = 0
        for (s, f), w in zip(cases, want):
            got, why = G.model_search(fwd, rev, s, f, opts)
            if got != w: bad.append((s, f, got, w, why))
            if (got is None) != (w is None) or (got and w and got[1] != w[1]): fbad += 1
        tot += len(cases); bad_total += len(bad)
        try:
            ns, npay, capped = G.count_states(fwd, A, cap=3000) if fwd.admitted else ('skip', '-', False)
        except Exception as e:
            ns, npay, capped = -1, -1, str(e)
        bmin = min(bad, key=lambda b: (len(b[0]), b[1])) if bad else None
        print('%-28s adm=%s cases=%6d wrong=%5d endwrong=%d fwdstates=%s%s payloads=%s minwit=%s' % (
            pat, 'Y' if fwd.admitted and rev.admitted else 'N', len(cases), len(bad), fbad, ns, '+CAP' if capped is True else '', npay,
            ('%r from=%d model=%s pcre2=%s %s' % bmin) if bmin else '-'), flush=True)
    print('TOTAL cases=%d wrong=%d opts=%s' % (tot, bad_total, kw))

main()
