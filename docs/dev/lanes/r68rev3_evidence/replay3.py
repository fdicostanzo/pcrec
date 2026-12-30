"""r68rev3 (design evidence, COUNTS only, no time): the hop's advance where the search spends its time, replayed at
the DRIVER's semantics (review r428 re-check ESH-R1).

Rev 2's replay.py continued at `c += sh[b]` after a MATCHING window, so it counted overlapping starts, which the rule's
driver never makes (loopmend's `bundle/drv.c`, `pass`: after a match the next search starts at the match end). Here a
matching window ends the probe run: the replay restarts at c + k (the window's end; a match that runs past its window
only lengthens that skip, so this is the driver's nearest start, and the one that counts FEWEST bytes as skipped).
Counted at FAILING probes only: the mean advance a probe, and the verify bytes read a probe. A probe is `s[c + D]`; not
a stop byte -> c += sh[b]; a stop -> the verify's tests in their written order, failing -> c += sh[b].

Texts, 64 KB each (rev 2's six): prose (docs/spec), source (memfn/src), log (the vendored Apache sample), records
(UnicodeData), iid (bytes drawn from the default rate, seed 68), wrap (prose re-wrapped at 8..31 bytes a line).

Library: texts(tree, rate), replay(site, text) -> (advance a failing probe, verify reads a failing probe, failing probes,
matches). CLI (rev 2's validation re-derived at the driver's semantics):
  python3 -I -B replay3.py PCREC TREE PATTERNS.txt OUT.tsv    (one pattern a line, unicode_escape'd; `--no-captures`)
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'r68rev2_evidence'))
import esh  # noqa: E402  (rev 2's reader of the emitted D-hors loop; unchanged)

N = 64 * 1024


def _cat(paths):
    b = b''
    for p in sorted(paths):
        b += open(p, 'rb').read()
        if len(b) >= N: break
    return b[:N]


def texts(tree, rate):
    sp = os.path.join(tree, 'docs/spec'); ms = os.path.join(tree, 'memfn/src')
    prose = _cat([os.path.join(sp, f) for f in os.listdir(sp) if f.endswith('.md')])
    rnd = random.Random(68)
    words, wrap, line = prose.split(), [], b''
    for w in words:
        if len(line) + len(w) + 1 > rnd.randint(8, 31): wrap.append(line); line = b''
        line = (line + b' ' + w) if line else w
    pop = [b for b in range(256) for _ in range(rate[b])]
    return {
        'prose': prose,
        'source': _cat([os.path.join(ms, f) for f in os.listdir(ms) if f.endswith('.c')]),
        'log': open(os.path.join(tree, 'third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt'), 'rb').read()[:N],
        'records': open(os.path.join(tree, 'third_party/ucd-16.0.0/UnicodeData.txt'), 'rb').read()[:N],
        'iid': bytes(rnd.choice(pop) for _ in range(N)),
        'wrap': (b'\n'.join(wrap))[:N],
    }


def kwin(s):
    """the window's positions: the probe's offset D is the window's last position, the first is offset 0"""
    return s.d + 1


def replay(s, t):
    n, adv, probes, reads, matches = len(t), 0, 0, 0, 0
    lo = -min([o for o, _ in s.tests] + [0])
    hi = max([o for o, _ in s.tests] + [s.d])
    c = lo
    k = kwin(s)
    while c + hi < n:
        b = t[c + s.d]
        if s.stop[b]:
            ok, r = True, 0
            for o, tt in s.tests:
                r += 1
                if not tt[t[c + o]]: ok = False; break
            if ok:
                matches += 1; c += k; continue  # the driver's restart: at the window's end, never an overlapping start
            reads += r
        probes += 1; adv += s.sh[b]; c += s.sh[b]
    nan = float('nan')
    return (adv / probes if probes else nan), (reads / probes if probes else nan), probes, matches


def _spearman(x, y):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for q in range(i, j + 1): r[o[q]] = (i + j) / 2.0
            i = j + 1
        return r
    a, b = rank(x), rank(y); n = len(a); ma, mb = sum(a) / n, sum(b) / n
    cov = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    return cov / ((sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** 0.5)


def main():
    import math
    PCREC, TREE, PATS, OUT = sys.argv[1:5]
    rate = esh.rate(PCREC, 'default')
    T = texts(TREE, rate)
    rows = []
    with open(OUT, 'w') as f:
        f.write('pattern\tk\tmax_sh\tm_stop\tM\tE_rate\tE_fail\t' +
                '\t'.join('adv_%s\treads_%s\tmatches_%s' % (x, x, x) for x in T) + '\n')
        for l in open(PATS, encoding='latin-1'):
            pat = l.rstrip('\n').encode('latin-1').decode('unicode_escape')
            if not pat: continue
            ss = esh.sites(esh.emit(PCREC, pat, ['--no-captures']) or '')
            if not ss: continue
            s = ss[0]; fx = s.facts(rate)
            row = [pat.encode('unicode_escape').decode('latin-1'), kwin(s), s.k, '%.3f' % fx['m_stop'], '%.3f' % fx['M'],
                   '%.3f' % fx['e_rate'], '%.3f' % fx['e_fail']]
            res = {}
            for x in T:
                a, r, p, m = replay(s, T[x]); res[x] = a; row += ['%.3f' % a, '%.2f' % r, m]
            f.write('\t'.join(map(str, row)) + '\n')
            rows.append((fx, res, kwin(s)))
    print('rows', len(rows))
    for x in T:
        ok = [(fx, res[x]) for fx, res, _ in rows if res[x] == res[x]]
        er = [fx['e_rate'] for fx, _ in ok]; ef = [fx['e_fail'] for fx, _ in ok]; ad = [a for _, a in ok]
        med = lambda v: sorted(v)[len(v) // 2]
        print('%-7s n=%3d Spearman E_rate %.3f E_fail %.3f | median |log(adv/E)| E_rate %.3f E_fail %.3f' % (
            x, len(ok), _spearman(er, ad), _spearman(ef, ad),
            med([abs(math.log(a / e)) for e, a in zip(er, ad)]), med([abs(math.log(a / e)) for e, a in zip(ef, ad)])))


if __name__ == '__main__':
    main()
