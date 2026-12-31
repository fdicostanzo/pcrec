"""r68rev2 (design evidence, COUNTS only, no time): does E_fail predict the hop's advance where the search spends its time?

For each pattern, its emitted D-hors loop is replayed in Python on texts (the emitted semantics, esh.py's reader:
probe s[c+D]; not a stop byte -> c += sh[b]; a stop -> the verify's tests in their written order, then c += sh[b]).
Counted at FAILING probes only (the window at c does not match): the mean advance a probe, and the verify bytes read a
probe. Texts, 64 KB each: prose (docs/spec), source (memfn/src), log (the vendored Apache sample), records
(UnicodeData), iid (bytes drawn from the default rate, seed 68), wrap (prose re-wrapped at 8..31 bytes a line).

python3 -I replay.py PCREC TREE PATTERNS.txt OUT.tsv   (one pattern a line, unicode_escape'd; `--no-captures`)
"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esh

PCREC, TREE, PATS, OUT = sys.argv[1:5]
N = 64 * 1024


def cat(paths):
    b = b''
    for p in sorted(paths):
        b += open(p, 'rb').read()
        if len(b) >= N: break
    return b[:N]


def texts(rate):
    sp = os.path.join(TREE, 'docs/spec'); ms = os.path.join(TREE, 'memfn/src')
    prose = cat([os.path.join(sp, f) for f in os.listdir(sp) if f.endswith('.md')])
    rnd = random.Random(68)
    words, wrap, line = prose.split(), [], b''
    for w in words:
        if len(line) + len(w) + 1 > rnd.randint(8, 31): wrap.append(line); line = b''
        line = (line + b' ' + w) if line else w
    pop = [b for b in range(256) for _ in range(rate[b])]
    return {
        'prose': prose,
        'source': cat([os.path.join(ms, f) for f in os.listdir(ms) if f.endswith('.c')]),
        'log': open(os.path.join(TREE, 'third_party/elastic-examples-apache-logs-bc53b584/apache_logs.txt'), 'rb').read()[:N],
        'records': open(os.path.join(TREE, 'third_party/ucd-16.0.0/UnicodeData.txt'), 'rb').read()[:N],
        'iid': bytes(rnd.choice(pop) for _ in range(N)),
        'wrap': (b'\n'.join(wrap))[:N],
    }


def replay(s, t):
    n, c, adv, probes, reads = len(t), 0, 0, 0, 0
    lo = -min([o for o, _ in s.tests] + [0])
    c = lo
    hi = max([o for o, _ in s.tests] + [s.d])
    while c + hi < n:
        b = t[c + s.d]
        if s.stop[b]:
            ok, r = True, 0
            for o, tt in s.tests:
                r += 1
                if not tt[t[c + o]]: ok = False; break
            if ok: c += s.sh[b]; continue  # a match: not a failing probe
            reads += r
        probes += 1; adv += s.sh[b]; c += s.sh[b]
    return (adv / probes if probes else float('nan')), (reads / probes if probes else float('nan'))


def main():
    rate = esh.rate(PCREC, 'default')
    T = texts(rate)
    with open(OUT, 'w') as f:
        f.write('pattern\tk\tm_stop\tM\tE_rate\tE_fail\t' + '\t'.join('adv_%s\treads_%s' % (x, x) for x in T) + '\n')
        for l in open(PATS, encoding='latin-1'):
            pat = l.rstrip('\n').encode('latin-1').decode('unicode_escape')
            if not pat: continue
            ss = esh.sites(esh.emit(PCREC, pat, ['--no-captures']) or '')
            if not ss: continue
            s = ss[0]; fx = s.facts(rate)
            row = [pat.encode('unicode_escape').decode('latin-1'), s.k, '%.3f' % fx['m_stop'], '%.3f' % fx['M'],
                   '%.3f' % fx['e_rate'], '%.3f' % fx['e_fail']]
            for x in T:
                a, r = replay(s, T[x]); row += ['%.3f' % a, '%.2f' % r]
            f.write('\t'.join(map(str, row)) + '\n')


main()
