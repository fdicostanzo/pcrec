"""r67rev2 prototype census, stage 1 (THROWAWAY; walk_loop.md rev 2). Over u2time's population, main's DEFAULT text a.c and
the R-67 rev 2 text r.c made from it BY TEXT, only at the sites rev 2's predicate (§3) covers:
  covered = a B-walk compare walk (not the table), written compares 1..4, NOT a gcc bit-test candidate (BT below),
            the plain resume, the bound C + w < N.
  BT (LOOP-12) = written compares >= 3 and every constant the walk's test compares with inside one 64-value span
            (max - min <= 63): the shape gcc's switch lowering may turn into one bit test and lay out with a forward
            jump. At a BT site the gcc arm spells the stop ITSELF as one branch-free bit test over the set's members:
            ((MASK >> ((unsigned)(B - LO) & 63u)) & ((unsigned)(B - LO) <= SPANu)), B the stop byte (*P or P[d]).
  (R67_BT=0: BT sites keep the compare chain, the r425 LOOP-12 control.)
The gcc arm (LOOP-3): P = S + C, L = S + (N > w ? N - w : 0), the stop read at P[d] (P[0] written *P); C = P - S at a stop.
The #else arm: today's loop, its window test named through WT. WT is defined once, unconditionally.
python3 -I census2.py OUT [N]"""
import os, re, sys, json
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
WT_TREE = os.environ.get('R67_TREE', '/Users/claude/pcrec/worktrees/r67design')
sys.path[:0] = [WT_TREE + '/tests/memfn/timing', WT_TREE + '/docs/dev/lanes/loopwhy_evidence']
import u2time_lib as L, arms
PCREC = os.environ.get('R67_PCREC', WT_TREE + '/build/pcrec')
GCC = '#if defined(__GNUC__) && !defined(__clang__)\n'
DEF = re.compile(r'^#define (?P<name>(?P<up>\w+)_MF(?P<k>\d+)_WV)\((?P<s>\w+), (?P<n>\w+), (?P<c>\w+)\) (?P<body>.*) \n', re.M)
TAB = re.compile(r'\{ size_t (\w+k) = (\w+); while')


def bt(e):
    """(written compares, constant span, bit-test candidate) of a walk's stop test e"""
    k = [int(x) for x in re.findall(r'(?:<=|>=|==|<|>) (\d+)\b', e)]
    n = len(re.findall(r'<=|>=|==', e))
    sp = (max(k) - min(k)) if k else None
    return n, sp, (n >= 3 and sp is not None and sp <= 63)


def bitform(stop):
    """the stop as ONE branch-free bit test: members within 64 values of the least (the set read from the stop's own text)"""
    ref = re.search(r'\*(\w+_p)\b|(\w+_p)\[(-?\d+)\]', stop)[0]
    e = stop.replace(ref, 'x').replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ').replace(' not =', '!=')
    assert re.fullmatch(r'[x0-9()<>=! andort]*', e), e
    f = eval('lambda x:' + e)
    mem = [x for x in range(256) if f(x)]
    neg = max(mem) - min(mem) > 63           # one-sided compares: the NON-members fit in 64 values; test them, negated
    if neg: mem = [x for x in range(256) if not f(x)]
    lo = min(mem); assert max(mem) - lo <= 63, (stop, mem)
    mask = sum(1 << (x - lo) for x in mem)
    b = '((0x%xull >> ((unsigned)(%s - %d) & 63u)) & ((unsigned)(%s - %d) <= %du))' % (mask, ref, lo, ref, lo, max(mem) - lo)
    return '!' + b if neg else b


def r67(src, gate=True):
    """(R text, sites, skipped): gate=False writes the loop at EVERY compare walk (the LOOP-12 control)"""
    out = src; sites = []; skip = []
    for m in list(DEF.finditer(src)):
        name, S, N, C = m['name'], m['s'], m['n'], m['c']; h = C[:-1]
        body = m['body']
        if TAB.match(body):
            skip.append('table'); sites.append(dict(kind='table', covered=False)); continue
        use = '%s(%s, %s, %s) ' % (name, S, N, C)
        i = out.find('for (;;) { ' + use)
        if i < 0: skip.append('no-loop-head'); continue
        mm = None
        for x in arms.SITE.finditer(out[:i] + out[i:].replace(use, body + ' ', 1)):
            if x.start() == i: mm = x; break
        if not mm: skip.append('site-shape'); continue
        x = re.match(r'if \(!\(%s(?: \+ (\d+))? < %s\)\) break; ' % (re.escape(C), re.escape(N)), mm['rest'])
        if not x: skip.append('bound-shape'); continue
        testm = re.match(r'if (.*) \{ %sf = 1; break; \}$' % re.escape(h), mm['rest'][x.end():])
        if not testm or re.search(r'\b%sf\b' % re.escape(h), testm[1]): skip.append('test-shape'); continue
        n, sp, isbt = bt(mm['e'])
        d0 = int((mm['b'].split(C)[1].split('<')[0].replace(' ', '') or '0'))
        w = int(x[1] or 0)
        why = 'five' if n > 4 else 'bt' if isbt else 'cov'
        cov = why == 'cov' or (why == 'bt') or not gate
        test = testm[1]
        ck = sorted(set(re.sub(r'\d+', 'k', y) for y in re.findall(r'%s(?: [+-] \d+)? (?:<|>=|<=|>) %s|%s < \d+' % (
            re.escape(C), re.escape(N), re.escape(C)), test)))
        info = dict(kind='walk', cmps=n, span=sp, bt=isbt, why=why, w=w, d=d0, ck=ck, covered=cov)
        if not info['covered']:
            sites.append(info); continue
        P = h + 'p'; Lm = h + 'l'
        lim = '%s + %s' % (S, N) if not w else '%s + (%s > %d ? %s - %d : 0)' % (S, N, w, N, w)
        stop = re.sub(r'%s\[%s(?: ([+-]) (\d+))?\]' % (re.escape(S), re.escape(C)),
                      lambda z: '*' + P if not z[1] else '%s[%s%s]' % (P, '' if z[1] == '+' else '-', z[2]), mm['e'])
        if why == 'bt' and os.environ.get('R67_BT', '1') == '1':
            stop = bitform(stop)
        wt = '%s_MF%s_WT' % (m['up'], m['k']); wl = '%s_MF%s_WL' % (m['up'], m['k']); F = h + 'f'
        one = ('{ const unsigned char *%s = %s + %s, *%s = %s; for (; %s < %s; %s++) { if (__builtin_expect(!(%s), 1)) continue; '
               '%s = (size_t)(%s - %s); if %s(%s, %s, %s) { %s = 1; break; } } } ' % (P, S, C, Lm, lim, P, Lm, P, stop, C, P, S, wt, S, N, C, F))
        today_len = len(mm[0]) - len(body + ' ') + len(use)
        today = out[i:i + today_len]
        assert today.startswith('for (;;) { ' + use) and today.endswith(' } '), today[-40:]
        today_wt = today.replace('if %s {' % test, 'if %s(%s, %s, %s) {' % (wt, S, N, C), 1)
        block = ('#define %s(%s, %s, %s) %s\n' % (wt, S, N, C, test) + GCC +
                 '#define %s(%s, %s, %s, %s) %s\n#else\n#define %s(%s, %s, %s, %s) %s\n#endif\n' % (
                     wl, S, N, C, F, one, wl, S, N, C, F, today_wt))
        out = out[:i] + '%s(%s, %s, %s, %s) ' % (wl, S, N, C, F) + out[i + today_len:]
        out = out.replace(m[0], m[0] + block, 1)
        info['block'] = len(block)
        sites.append(info)
    return out, sites, skip


def row(r, OUT):
    d = os.path.join(OUT, r['id']); os.makedirs(d, exist_ok=True)
    pat = L.unesc(r['pattern_esc'])
    rc, err = L.compile_c(PCREC, r['args'], pat, d + '/a.c')
    if rc: return dict(id=r['id'], state='refused', err=err.decode('latin-1')[:200])
    src = open(d + '/a.c', encoding='latin-1').read()
    t, sites, skip = r67(src, os.environ.get('R67_GATE', '1') == '1')
    open(d + '/r.c', 'w', encoding='latin-1').write(t)
    return dict(id=r['id'], state='ok', band=r['band'], form=r['form'], walks=src.count('_WV('), sites=sites, skip=skip,
                dlen=len(src), rlen=len(t), rewritten=sum(1 for s in sites if s.get('block')), pattern=r['pattern_esc'], args=r['args'])


def report(R):
    ok = [x for x in R if x['state'] == 'ok']
    print('rows', len(R), 'ok', len(ok), 'refused', len(R) - len(ok))
    print('with a walk macro', sum(1 for x in ok if x['walks']), 'rewritten (hold _WL)', sum(1 for x in ok if x['rewritten']))
    print('skips', dict(Counter(s for x in ok for s in x['skip'])))
    S = [s for x in ok for s in x['sites']]
    print('sites by kind/why', dict(Counter((s['kind'], s.get('why', '-')) for s in S)))
    print('compare sites by band', dict(Counter((s['cmps'], s['why']) for s in S if s['kind'] == 'walk')))
    print('bit-test candidates (excluded, LOOP-12)', sorted(x['id'] for x in ok for s in x['sites'] if s.get('why') == 'bt'))
    cov = [(x['id'], s) for x in ok for s in x['sites'] if s.get('block')]
    print('d', dict(Counter(s['d'] for _, s in cov)), 'w', dict(Counter(min(s['w'], 9) for _, s in cov)))
    g = [(i, s['ck']) for i, s in cov if s['ck']]
    lft = sum(1 for _, c in g if any(re.match(r'.*< k$', y) and 'n' not in y for y in c))
    rgt = sum(1 for _, c in g if any(' n' in y or y.endswith('n') for y in c))
    print('guard sites (the test reads C itself, U1b class): distinct', len(g), 'left', lft, 'right', rgt,
          'both', lft + rgt - len(g), [i for i, _ in g])
    dl = sorted(x['rlen'] - x['dlen'] for x in ok if x['rewritten'])
    if dl: print('bytes added: median', dl[len(dl) // 2], 'min', dl[0], 'max', dl[-1], 'n', len(dl))


if __name__ == '__main__':
    OUT = sys.argv[1]; pop = L.read_pop(WT_TREE + '/tests/memfn/timing/u2time_pop.tsv')
    if len(sys.argv) > 2: pop = pop[:int(sys.argv[2])]
    with ThreadPoolExecutor(8) as P: R = list(P.map(lambda r: row(r, OUT), pop))
    json.dump(R, open(OUT + '/stage1.json', 'w'), indent=0)
    report(R)
