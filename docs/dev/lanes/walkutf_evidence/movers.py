"""walkutf: which artifacts the rule moves.   movers.py OLD NEW ANALYSES OUT SETTING ..   (two pcrec; ANALYSES: flat.rxt and rated.rxt; OUT fresh)
ways.py's population under each setting: default, tune-2, tune2, dfa (as the pattern stands), byte, utf8, utf8dfa, flat (byte, uniform rates), rated (utf8 under the
shipped rates). Every mover is compiled -O1 and -O2 -Wall -Wextra -Werror; ODD: refused by one alone, a moved stamp beside FINDINGS, an engine, a compiler message."""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
import ways, kinds as K
TABLE = re.compile(r'static const void \*const to\['); BACK = re.compile(r'if \(at \+ 1 < \w+\) at = \w+ - 1;|while \(at \+ 1 < \w+ && '); DEF = re.compile(r'(?m)^#define (RX_\w+) (.*)$')
def main(OLD, NEW, AN, OUT, *SETS):
    A = ['-I', AN, '--analysis']
    OPT = {'default': [], 'tune-2': ['--tune=-2'], 'tune2': ['--tune=2'], 'dfa': ['--engine=dfa'], 'byte': ['-e', 'byte'], 'utf8': ['-e', 'utf8'], 'utf8dfa': ['-e', 'utf8', '--engine=dfa'],
           'flat': ['-e', 'byte', *A, 'flat'], 'rated': ['-e', 'utf8', *A, 'rated']}
    os.makedirs(OUT); P = ways.population()
    def one(a):
        i, (k, kind), s = a
        q = k if s in ('default', 'tune-2', 'tune2', 'dfa') else (k[0].replace('u', ''), k[1])
        o, n = (K.emit(x, q, 'rx', OPT[s]) for x in (OLD, NEW))
        if o == n: return s, kind, o is not None, None
        odd = []; row = ''
        if o is None or n is None: odd.append('refused by one')
        else:
            x, y = dict(DEF.findall(o)), dict(DEF.findall(n)); d = {q for q in {*x, *y} if x.get(q) != y.get(q)} - {'RX_FINDINGS'}
            if d: odd.append('stamps ' + ' '.join('%s %s>%s' % (q[3:], x.get(q), y.get(q)) for q in sorted(d)))
            row = 'tables %d>%d loops %d>%d' % (len(TABLE.findall(o)), len(TABLE.findall(n)), len(BACK.findall(o)), len(BACK.findall(n)))
            c = '%s/%s%d' % (OUT, s, i); open(c + '.c', 'w', encoding='latin-1').write(n)
            for f in ('-O1', '-O2'):
                z = subprocess.run(['gcc', f, '-std=gnu11', '-Wall', '-Wextra', '-Werror', '-c', c + '.c', '-o', c + '.o'], capture_output=True, text=True)
                if z.returncode: odd.append(z.stderr[:200])
        return s, kind, True, ('; '.join(odd), row, k[0], ascii(k[1].decode('latin-1'))[1:-1][:130])
    with ThreadPoolExecutor(16) as X: R = list(X.map(one, [(i, p, s) for s in SETS for i, p in enumerate(P.items())]))
    for s in SETS:
        Q = [r for r in R if r[0] == s]; M = [r for r in Q if r[3]]
        print('%s: patterns %d accepted %d moved %d: corpora %d, shapes of this lane %d; odd %d' % (s, len(Q), sum(r[2] for r in Q), len(M), sum(not r[1].startswith('extra') for r in M), sum(r[1].startswith('extra') for r in M), sum(bool(r[3][0]) for r in M)))
    for r in R:
        if r[3] and (r[3][0] or not r[1].startswith('extra')): print('\t'.join((r[0], r[1][:30], *r[3][1:], 'ODD ' + r[3][0] if r[3][0] else '')))
if __name__ == '__main__': main(*sys.argv[1:])
