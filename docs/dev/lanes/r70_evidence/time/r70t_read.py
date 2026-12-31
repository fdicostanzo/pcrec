"""r70t_read: R-70's timing READER (docs/dev/lanes/r70time_rule.md; the writer is r70t.py).

  python3 -I r70t_read.py LEGDIR [LEGDIR ..]    the gcc leg decides, every other leg is listed
  python3 -I r70t_read.py --selftest SCRATCH    builds ONE row with the REAL writer (r70t.py build/time, R70T_STUB for the
                                                figures) into two per-leg dirs, then reads: HOLDS; a gcc loss -> FAILS; a
                                                null over 3 % -> VOID; a BAD answer -> STOP; legs whose shared fields
                                                differ -> STOP; a leg dir with no times -> STOP

Per leg: a cell is (row, text). Its figures: cycles a byte (driver cycles / text bytes) per arm and placement. A figure is
the median over the placements. Noise: the largest |median(ta) - median(tb)| over the four placement groups (j div 4).
LOSS (R-70's DONE WHEN): tn - ta over the noise AND over 0.10 cycles a byte AND over 5 % of ta, and the same bars (0.10 and
5 %) holding in at least 3 of the 4 groups; else `placement`. GAIN the other way. UNDECIDED: over 0.10 and 5 % but within
the noise. VOID (a text): the 95th percentile over its cells of |log(tb/ta)| over log 1.03.
Lines: per leg `VERDICT r70 <leg> HOLDS | FAILS <n> | VOID <texts> | STOP <why>`, every loss listed (`LOSS ..`) on every
leg (R-4); then ONE line `VERDICT r70 gcc HOLDS|FAILS|VOID|STOP` from the leg named gcc*."""
import collections, json, math, os, shutil, statistics, subprocess, sys

H = os.path.dirname(os.path.abspath(__file__))
TEXTS = ('prose', 'log', 'source', 'records', 'none', 'dense', 'shfox', 'shmix', 'shdense')


def read_leg(d):
    if not os.path.exists(d + '/times.tsv') or not os.path.exists(d + '/shared.txt') or not os.path.exists(d + '/leg.txt'):
        return None, 'STOP %s is not a leg dir (no times.tsv, shared.txt or leg.txt)' % d
    leg = dict(l.split(' ', 1) for l in open(d + '/leg.txt').read().split('\n') if ' ' in l)
    if int(leg.get('bad', '1')) or int(leg.get('void_layouts', '1')):
        return None, 'STOP %s: bad %s, void layouts %s' % (d, leg.get('bad'), leg.get('void_layouts'))
    nb, why = {}, []
    for i in sorted(os.listdir(d)):
        a = d + '/' + i + '/args.json'
        if not os.path.exists(a): continue
        j = json.load(open(a)); nb[i] = j['bytes']
        if j['census'] != 'ok': why.append('census %s %s' % (i, j['census']))
        if 'BAD' in open(d + '/' + i + '/check.txt').read(): why.append('answers %s' % i)
    if why: return None, 'STOP ' + '; '.join(why[:5])
    F = collections.defaultdict(lambda: collections.defaultdict(dict))   # (row, text) -> arm -> layout -> c/B
    for l in open(d + '/times.tsv'):
        f = l.rstrip('\n').split('\t')
        if len(f) < 7: continue
        rid, j, text, _m, arm, _ns, cy = f[:7]
        if text in TEXTS: F[(rid, text)][arm][int(j)] = float(cy) / nb[rid][text]
    return dict(leg=leg, F=F, shared=open(d + '/shared.txt').read(), rows=len(nb)), None


def cell(c):
    A = {a: [c[a][j] for j in sorted(c[a])] for a in ('ta', 'tb', 'tn')}
    if any(len(v) == 0 for v in A.values()) or len({len(v) for v in A.values()}) != 1: return None
    n = len(A['ta']); g = lambda a, k: statistics.median(A[a][k * n // 4:(k + 1) * n // 4] or A[a])
    ta, tb, tn = (statistics.median(A[a]) for a in ('ta', 'tb', 'tn'))
    noise = max(abs(g('ta', k) - g('tb', k)) for k in range(4))
    bars = lambda x, y: x - y > 0.10 and x - y > 0.05 * y
    held_l = sum(bars(g('tn', k), g('ta', k)) for k in range(4)); held_g = sum(bars(g('ta', k), g('tn', k)) for k in range(4))
    if bars(tn, ta) and tn - ta > noise: cls = 'LOSS' if held_l >= 3 else 'placement'
    elif bars(ta, tn) and ta - tn > noise: cls = 'GAIN' if held_g >= 3 else 'placement'
    elif bars(tn, ta) or bars(ta, tn): cls = 'UNDECIDED'
    else: cls = '-'
    return dict(ta=ta, tb=tb, tn=tn, noise=noise, cls=cls, null=abs(math.log(tb / ta)) if ta > 0 and tb > 0 else 0.0,
                groups=[(g('ta', k), g('tb', k), g('tn', k)) for k in range(4)])


def verdict(legdirs, out=print):
    legs, lines, shared = {}, [], None
    for d in legdirs:
        r, why = read_leg(d)
        name = os.path.basename(d.rstrip('/'))
        if why: lines.append('VERDICT r70 %s %s' % (name, why)); legs[name] = 'STOP'; continue
        if shared is None: shared = r['shared']
        elif r['shared'] != shared:
            lines.append('VERDICT r70 %s STOP the legs differ in their shared fields (rule, population, texts or arm texts)' % name); legs[name] = 'STOP'; continue
        C = {k: cell(v) for k, v in r['F'].items()}; C = {k: v for k, v in C.items() if v}
        bytext = collections.defaultdict(list)
        for (rid, t), c in C.items(): bytext[t].append(c['null'])
        void = [t for t, v in sorted(bytext.items()) if sorted(v)[max(0, math.ceil(0.95 * len(v)) - 1)] > math.log(1.03)]
        cnt = collections.Counter(c['cls'] for c in C.values())
        for (rid, t), c in sorted(C.items()):
            if c['cls'] in ('LOSS', 'UNDECIDED', 'placement'):
                lines.append('%s %s %s %s ta %.3f tb %.3f tn %.3f noise %.3f groups %s' % (c['cls'], name, rid, t, c['ta'], c['tb'], c['tn'], c['noise'],
                             ' '.join('%.3f/%.3f/%.3f' % x for x in c['groups'])))
        lines.append('COUNT %s cells %d %s rows %d' % (name, len(C), ' '.join('%s=%d' % kv for kv in sorted(cnt.items())), r['rows']))
        if void: v = 'VOID ' + ','.join(void)
        elif cnt['LOSS']: v = 'FAILS %d' % cnt['LOSS']
        else: v = 'HOLDS'
        lines.append('VERDICT r70 %s %s' % (name, v)); legs[name] = v.split()[0]
    g = [n for n in legs if n.startswith('gcc')]
    lines.append('VERDICT r70 gcc %s' % (legs[g[0]] if len(g) == 1 else 'STOP %d gcc legs' % len(g)))
    for l in lines: out(l)
    return lines[-1]


def selftest(scr):
    """the REAL writer (r70t.py build + time) over one row into TWO per-leg dirs, the figures from R70T_STUB"""
    W = os.path.join(H, 'r70t.py'); env = dict(os.environ, J='2'); ok = 0; n = 0
    cc = ('gcc', 'clang') if os.uname().sysname == 'Linux' else ('gcc-16', 'clang')
    rid = 'J5825bc97d'   # `[0-9]*aa[bc]`, one of the 14
    def leg(tag, stub, plant=None):
        o = os.path.join(scr, tag)
        if not os.path.exists(o + '/t'): os.makedirs(o, exist_ok=True); shutil.copytree(os.path.join(scr, 't'), o + '/t')
        for c in cc:
            subprocess.run([sys.executable, '-I', W, 'build', o, c, '4', rid], env=env, check=True, capture_output=True)
            e = dict(env, R70T_STUB=stub.get(c, stub['*']))
            subprocess.run([sys.executable, '-I', W, 'stubtime', o, c, '4'], env=e, check=True, capture_output=True)
        if plant: plant(o)
        return [os.path.join(o, c) for c in cc]
    if not os.path.exists(scr + '/t/prose'):
        subprocess.run([sys.executable, '-I', W, 'texts', scr], check=True, capture_output=True)
    def bad(o): open(os.path.join(o, cc[0], rid, 'check.txt'), 'a').write('BAD planted\n')
    def nolegs(o): os.rename(os.path.join(o, cc[1], 'times.tsv'), os.path.join(o, cc[1], 'times.moved'))
    def differ(o): open(os.path.join(o, cc[1], 'shared.txt'), 'a').write('row planted\n')
    cases = [('holds', {'*': 'ta=1.0,tb=1.0,tn=1.0'}, None, 'VERDICT r70 gcc HOLDS'),
             ('fails', {cc[0]: 'ta=1.0,tb=1.0,tn=1.2', '*': 'ta=1.0,tb=1.0,tn=1.0'}, None, 'VERDICT r70 gcc FAILS'),
             ('clangloss', {cc[1]: 'ta=1.0,tb=1.0,tn=1.2', '*': 'ta=1.0,tb=1.0,tn=1.0'}, None, 'VERDICT r70 gcc HOLDS'),
             ('void', {'*': 'ta=1.0,tb=1.1,tn=1.0'}, None, 'VERDICT r70 gcc VOID'),
             ('bad', {'*': 'ta=1.0,tb=1.0,tn=1.0'}, bad, 'VERDICT r70 gcc STOP'),
             ('nolegs', {'*': 'ta=1.0,tb=1.0,tn=1.0'}, nolegs, 'VERDICT r70 gcc HOLDS'),
             ('differ', {'*': 'ta=1.0,tb=1.0,tn=1.0'}, differ, 'VERDICT r70 gcc HOLDS')]
    for tag, stub, plant, want in cases:
        n += 1; dirs = leg(tag, stub, plant); got = []
        last = verdict(dirs, got.append)
        good = last.startswith(want)
        if tag == 'clangloss': good = good and any(l.startswith('LOSS ' + cc[1]) for l in got)   # R-4: clang losses listed
        if tag in ('nolegs', 'differ'): good = good and any(l.startswith('VERDICT r70 %s STOP' % cc[1]) for l in got)
        ok += good; print('selftest %-10s %s  (%s)' % (tag, 'ok' if good else 'WRONG', last))
    print('selftest: %d of %d' % (ok, n)); return ok == n


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--selftest': sys.exit(0 if selftest(a[1]) else 1)
    last = verdict(a); sys.exit(0 if last.endswith('HOLDS') else 1)
