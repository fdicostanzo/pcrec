"""r68rev2 (design evidence, COUNTS only): the hop's expected shift on a FAILING probe, read from pcrec's emitted text.

A D-hors (B-hors) site in the emitted C is a file-scope `<H>sh[256]` and the loop
    unsigned char <H>b = <H>s[<H>c + D]; if (!(STOP)) { <H>c += <H>sh[<H>b]; continue; } if (VERIFY) { .. found .. }
    <H>c += <H>sh[<H>b];
VERIFY is a conjunction of one test per offset (window positions and the assertions' context bytes, each with its
own end guard `<H>c < j ||` / `<H>c + j >= <H>n ||`, read as false: an interior probe).

Two figures per site and byte-rate r (an analysis's `freq` rows):
  E_rate = sum_b r(b) sh[b]                                  (rev 1's figure: the probe byte drawn from the rate)
  E_fail = sum_b r_f(b) sh[b],  r_f(b) = r(b) (1 - [b in STOP] M_rest) / (1 - M)
           M_rest = prod over VERIFY's offsets of the rate mass of that offset's set,  M = m(STOP) * M_rest
i.e. the probe byte drawn from the rate CONDITIONED ON THE WINDOW AT THIS PROBE NOT MATCHING (bytes independent):
the text a search spends its time on. A window whose tests are all common (M near 1, `[^\\n]{32}`) has its breaker
mass raised to about 1/k there (E_fail about 2 - 1/k or more); a window that fails by a rare test elsewhere (an
assertion's context, a rare lookahead byte: M near 0) keeps E_rate.

Library: sites(src) -> [Site]; rate(pcrec, analysis) -> [256 ints]. CLI:
  python3 -I esh.py PCREC PATTERN [pcrec args..]   -> one line a site: k, D, offsets, m(STOP), M, E_rate/E_fail a
                                                      shipped analysis (default, log, weblog) and flat
"""
import os, re, subprocess, sys, tempfile

ANALYSES = ('default', 'log', 'weblog')
SH = re.compile(r'static const unsigned char (\w+?)sh\[256\] = \{ ([0-9, ]+) \};')
VS = re.compile(r'int (\w+?vs\d+)__body\(const unsigned char \*\w+, size_t \w+\)\n\{\n    return (.*?);\n\}')
LOOP = re.compile(r'unsigned char (\w+?)b = \1s\[\1c(?: \+ (\d+))?\]; if \(!\((.*?)\)\) \{ \1c \+= \1sh\[\1b\]; continue; \} '
                  r'if \((.*?)\) \{ \1f = 1; break; \} \1c \+= \1sh\[\1b\]; \}')


def rate(pcrec, analysis):
    out = subprocess.run([pcrec, '--list-analysis', analysis, '--view=decoded'], capture_output=True, text=True,
                         check=True).stdout
    r = [0] * 256
    for l in out.splitlines():
        f = l.split('\t')
        if len(f) >= 3 and f[0] == 'freq' and f[1] == 'row':
            b, n = f[2].split()
            r[int(b, 16)] = int(n)
    return r


def split_top(expr, op):
    out, depth, i, start = [], 0, 0, 0
    while i < len(expr):
        ch = expr[i]
        if ch == '(': depth += 1
        elif ch == ')': depth -= 1
        elif depth == 0 and expr.startswith(op, i):
            out.append(expr[start:i].strip()); i += len(op); start = i; continue
        i += 1
    out.append(expr[start:].strip())
    return out


def strip_parens(e):
    e = e.strip()
    while e.startswith('(') and e.endswith(')'):
        d = 0
        for i, ch in enumerate(e):
            d += ch == '('; d -= ch == ')'
            if d == 0 and i < len(e) - 1: return e
        e = e[1:-1].strip()
    return e


def truth(expr):
    """expr over the single variable B -> 256 booleans (None if expr holds anything else)"""
    e = expr.replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ').replace(' not =', '!=')
    if not re.fullmatch(r'[\sB0-9()<>=!andortn]*', e): return None
    return [bool(eval(e, {}, {'B': b})) for b in range(256)]


class Site:
    def __init__(self, h, d, sh, stop, tests):
        self.h, self.d, self.sh, self.stop, self.tests = h, d, sh, stop, tests  # tests: [(offset, truth)]
        self.k = max(sh)

    def facts(self, r):
        tot = sum(r)
        mass = lambda t: sum(r[b] for b in range(256) if t[b]) / tot
        m_stop = mass(self.stop)
        m_rest = 1.0
        for _, t in self.tests: m_rest *= mass(t)
        M = m_stop * m_rest
        e_rate = sum(r[b] * self.sh[b] for b in range(256)) / tot
        rf = [r[b] / tot * (1 - (m_rest if self.stop[b] else 0.0)) for b in range(256)]
        z = sum(rf)
        e_fail = sum(rf[b] * self.sh[b] for b in range(256)) / z if z > 0 else float(self.k)
        return dict(m_stop=m_stop, M=M, e_rate=e_rate, e_fail=e_fail)


def sites(src):
    tabs = {m[1]: [int(x) for x in m[2].split(',')] for m in SH.finditer(src)}
    # an out-of-line verify `<H>vsN(<H>s, <H>c)` (long windows) is read from its body, the same conjunction
    bodies = {m[1]: m[2] for m in VS.finditer(src)}
    src = re.sub(r'(\w+?)(vs\d+)\(\1s, \1c\)', lambda m: '(' + bodies.get(m[1] + m[2], m[0]) + ')', src)
    out = []
    for m in LOOP.finditer(src):
        h, d, stop_e, ver_e = m[1], int(m[2] or 0), m[3], m[4]
        if h not in tabs: continue
        stop = truth(stop_e.replace(h + 'b', 'B'))
        tests = []
        def flat(e):
            parts = split_top(strip_parens(e), '&&')
            return [strip_parens(e)] if len(parts) == 1 else [x for q in parts for x in flat(q)]
        for cj in flat(ver_e):
            parts = split_top(cj, '||')
            guard = [p for p in parts if re.fullmatch(r'%sc (?:< \d+|\+ \d+ >= %sn)' % (h, h), p.strip())]
            body = ' || '.join(p for p in parts if p not in guard)
            offs = set(re.findall(r'%ss\[%sc(?: ([+-]) (\d+))?\]' % (h, h), body))
            if len(offs) != 1: return None  # not a one-offset test: say so, never guess
            sg, n = offs.pop()
            off = (-int(n) if sg == '-' else int(n or 0))
            t = truth(re.sub(r'%ss\[%sc(?: [+-] \d+)?\]' % (h, h), 'B', body))
            if t is None: return None
            tests.append((off, t))
        if stop is None: return None
        out.append(Site(h, d, tabs[h], stop, tests))
    return out


def emit(pcrec, pat, extra=(), tmp=None):
    with tempfile.TemporaryDirectory(dir=tmp) as dd:
        o = os.path.join(dd, 'a.c')
        try:
            r = subprocess.run([pcrec, '-p', 'rx', '--features', 'all', *extra, '-o', o, '--pattern', pat],
                               capture_output=True, timeout=60)
        except (ValueError, subprocess.TimeoutExpired):
            return None  # a NUL in the string (no argv can hold it), or a compile over 60 s: no text
        return open(o, encoding='latin-1').read() if r.returncode == 0 and os.path.exists(o) else None


if __name__ == '__main__':
    pcrec, pat, extra = sys.argv[1], sys.argv[2], sys.argv[3:]
    rates = {a: rate(pcrec, a) for a in ANALYSES}
    rates['flat'] = [1] * 256
    ss = sites(emit(pcrec, pat, extra) or '')
    if not ss: print(pat, 'no D-hors site (or a test this reader does not parse)'); sys.exit(1)
    for s in ss:
        f = {a: s.facts(r) for a, r in rates.items()}
        print(pat, 'k=%d D=%d offsets=%s' % (s.k, s.d, ','.join(str(o) for o, _ in s.tests)),
              'm_stop=%.3f M=%.3f' % (f['default']['m_stop'], f['default']['M']),
              *['%s=%.2f/%.2f' % (a, f[a]['e_rate'], f[a]['e_fail']) for a in rates], sep='\t')
