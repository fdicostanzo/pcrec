"""r68a: the census of R-68 (a)'s timing (docs/dev/lanes/r68time_rule.md rev 3.1, FROZEN at 8243307c3: "Population",
"At the dry run", "The judged rows are read from the census, not assumed"). No time is read here.

  python3 -I -B r68a_census.py drops            OUT/drops.tsv: the dry run's drops (a row whose pattern OR search text equals a
                                                bench pattern's on the box; a row of R-67's frozen list), each printed
  python3 -I -B r68a_census.py leg LEG CC OLEV  OUT/census-LEG.tsv (every population row: kept or dropped, the reason) and
                                                OUT/judged-LEG.tsv (the judged rows); last line `R68ACENSUS ...`; exit 3 on an
                                                N census FAILURE (the fact moved a k >= 3 site: stop before timing, to main)
  python3 -I -B r68a_census.py --selftest       planted drops: the per-stratum refill (FREEZE-1), the floors, the N failure
  env: OUT (the run dir: rows.tsv, c/{H,W,Wd}/ID.c from r68a_prep.py bundle), POP (the frozen population), FRESH3 (R-67's
       frozen list, fresh3.tsv at c36d60faf), REPO (pcrec-bench is its sibling: u2time_lib.bench_rows), PU (the U1a pcrec), J.

THE RULES (verbatim effect):
- M row kept only if H's text holds `<H>sh[256]` (one site: a single D-hors mover), W's does not, W's text equals the same
  build's `--memfn=no-window-skip` text (Wd) byte for byte, and the two arms' machine code differs in the leg (CC -OLEV, objdump,
  addresses cut).
- N row kept only if H's and W's TEXTS are byte-equal and hold `<H>sh[256]`; an N row whose texts differ is a census FAILURE.
- Drops (both kinds, the census's and the dry run's) are refilled IN EACH M STRATUM from that stratum's own spares in `rank`
  order: the judged rows of a stratum are its first 12 by rank left after the drops (never refilled from another stratum);
  N's judged rows are the first 24 by rank left after the drops.
- Floors: 40 judged M rows and 20 judged N rows a leg, else the leg is INCOMPLETE; an M stratum under 8 judged rows makes the
  leg INCOMPLETE (mark E's floor, FREEZE-3). INCOMPLETE is printed on the last line; the ana reads it."""
import os, re, subprocess, sys

SH = re.compile(r'static const unsigned char (\w+?)sh\[256\] = \{')
STRATA_M = ('W/tab', 'R/tab', 'W/cmp', 'R/cmp')
PER_STRATUM, N_JUDGED, FLOOR_M, FLOOR_N, FLOOR_STRATUM = 12, 24, 40, 20, 8


def read_pop(path):
    L = [l.rstrip('\n').split('\t') for l in open(path, encoding='latin-1') if l.strip() and not l.startswith('#')]
    return [dict(zip(L[0], x)) for x in L[1:]]


def select(pop, dropped):
    """the judged rows: per M stratum the first PER_STRATUM by rank not dropped; N the first N_JUDGED by rank not dropped.
    Returns (judged ids in order, {stratum: n judged}, n M, n N)"""
    judged, per = [], {}
    for s in STRATA_M:
        rs = sorted((r for r in pop if r['group'] == 'M' and r['stratum'] == s), key=lambda r: int(r['rank']))
        take = [r['id'] for r in rs if r['id'] not in dropped][:PER_STRATUM]
        per[s] = len(take); judged += take
    ns = sorted((r for r in pop if r['group'] == 'N'), key=lambda r: int(r['rank']))
    nt = [r['id'] for r in ns if r['id'] not in dropped][:N_JUDGED]
    judged += nt
    return judged, per, sum(per.values()), len(nt)


def floors(per, nm, nn):
    why = []
    if nm < FLOOR_M:
        why.append('M judged %d under its floor %d' % (nm, FLOOR_M))
    if nn < FLOOR_N:
        why.append('N judged %d under its floor %d' % (nn, FLOOR_N))
    for s, n in per.items():
        if n < FLOOR_STRATUM:
            why.append('stratum %s judged %d under %d (mark E, FREEZE-3)' % (s, n, FLOOR_STRATUM))
    return why


def norm_obj(o):
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', o], capture_output=True, text=True, timeout=300).stdout
    out = []
    for l in t.split('\n'):
        if 'file format' in l or not l.strip():
            continue
        l = re.sub(r'^\s*[0-9a-f]+:\s*', '', l); l = re.sub(r'^[0-9a-f]+ <', '<', l)
        l = re.sub(r'\b0x[0-9a-f]+\b', '0x', l); l = re.sub(r'\b[0-9a-f]+ (<[^>]*>)', r'\1', l)
        out.append(l.strip())
    return out


def machine_differs(cc, olev, a, b, tag):
    out = os.environ['OUT'] + '/tmp'; os.makedirs(out, exist_ok=True); ob = []
    for k, x in enumerate((a, b)):
        o = '%s/%s.%d.o' % (out, tag, k)
        try:
            q = subprocess.run([cc, '-O' + olev, '-w', '-c', '-fPIC', '-I', os.path.dirname(x), '-o', o, x], capture_output=True, timeout=600)
        except (OSError, subprocess.TimeoutExpired):
            return None
        if q.returncode:
            return None
        ob.append(norm_obj(o))
    return ob[0] != ob[1]


def text(arm, i):
    p = '%s/c/%s/%s.c' % (os.environ['OUT'], arm, i)
    return open(p, encoding='latin-1').read() if os.path.exists(p) else None


def judge_row(args):
    r, cc, olev, leg = args
    i = r['id']; H, W, Wd = text('H', i), text('W', i), text('Wd', i)
    if H is None or W is None or Wd is None:
        return i, 'drop', 'no text (pcrec refused or failed)'
    nh = len(SH.findall(H))
    if r['group'] == 'M':
        if nh != 1:
            return i, 'drop', 'H holds %d <H>sh[256] sites, not one D-hors mover' % nh
        if SH.search(W):
            return i, 'drop', 'W still holds <H>sh[256]'
        if W != Wd:
            return i, 'drop', "W's text differs from --memfn=no-window-skip's"
        d = machine_differs(cc, olev, '%s/c/H/%s.c' % (os.environ['OUT'], i), '%s/c/W/%s.c' % (os.environ['OUT'], i), '%s.%s' % (leg, i))
        if d is None:
            return i, 'drop', 'the leg compiler did not build H or W'
        if not d:
            return i, 'drop', 'H and W machine code equal in the leg'
        return i, 'kept', '-'
    if H != W:
        return i, 'FAILURE', 'N row: H and W texts differ (the fact moved a k >= 3 site)'
    if nh < 1:
        return i, 'drop', 'N row: H holds no <H>sh[256]'
    return i, 'kept', '-'


def search_key(src):
    """gen_pop3.py's search text: the kit's file-scope tables and macro lines and the scan statement"""
    if not src:
        return None
    keep = [l for l in src.splitlines() if re.match(r'(static const unsigned char rx_mf\d+_|#define RX_MF\d+_)', l)
            or 'rx_mf1_s = (const unsigned char *)' in l]
    return '\n'.join(keep) or None


def drops():
    E = os.environ; OUT = E['OUT']; sys.path.insert(0, E['TOOLS'])
    import u2time_lib as L
    pop = read_pop(E['POP'])
    f3 = set()
    for l in open(E['FRESH3'], encoding='latin-1'):
        p = l.rstrip('\n').split('\t')
        if len(p) > 3:
            f3.add(L.unesc(p[3]))
    root, B = L.bench_rows(E['REPO'])
    tmp = OUT + '/tmp/bench'; os.makedirs(tmp, exist_ok=True)
    bkeys, bpats = {}, {}
    for k, (name, p) in enumerate(B):
        bpats[p] = name
        o = '%s/b%04d.c' % (tmp, k)
        rc, _ = L.compile_c(E['PU'], '--no-captures', p, o, ['--memfn=no-skip-floor'])
        if not rc:
            key = search_key(open(o, encoding='latin-1').read())
            if key:
                bkeys[key] = name
    out = []
    for r in pop:
        p = L.unesc(r['pattern_esc'])
        if p in bpats:
            out.append((r['id'], 'pattern equals bench pattern %s' % bpats[p]))
        else:
            key = search_key(text('H', r['id']) or '')
            if key and key in bkeys:
                out.append((r['id'], 'search text equals bench pattern %s' % bkeys[key]))
        if p in f3:
            out.append((r['id'], "in R-67's frozen list (fresh3.tsv)"))
    with open(OUT + '/drops.tsv', 'w') as f:
        for i, w in out:
            f.write('%s\t%s\n' % (i, w)); print('DROP', i, w)
    print('R68ADROPS bench root %s: %d patterns, %d search texts; R-67 list %d patterns; dropped %d rows' % (
        root, len(B), len(bkeys), len(f3), len(out)))


def leg():
    from multiprocessing import Pool
    import multiprocessing
    multiprocessing.set_start_method('fork', force=True)
    E = os.environ; OUT = E['OUT']; lg, cc, olev = sys.argv[2:5]
    pop = read_pop(E['POP'])
    dry = {}
    if os.path.exists(OUT + '/drops.tsv'):
        for l in open(OUT + '/drops.tsv'):
            i, w = l.rstrip('\n').split('\t', 1); dry.setdefault(i, w)
    with Pool(int(E.get('J', '4'))) as p:
        X = {i: (s, w) for i, s, w in p.map(judge_row, [(r, cc, olev, lg) for r in pop], chunksize=2)}
    fails = [(i, w) for i, (s, w) in X.items() if s == 'FAILURE']
    dropped = {i for i, (s, w) in X.items() if s != 'kept'} | set(dry)
    judged, per, nm, nn = select(pop, dropped)
    J = set(judged)
    with open('%s/census-%s.tsv' % (OUT, lg), 'w') as f:
        f.write('id\tgroup\tstratum\trank\tcensus\tdry_run\tjudged\treason\n')
        for r in pop:
            s, w = X[r['id']]
            f.write('\t'.join([r['id'], r['group'], r['stratum'], r['rank'], s, 'drop' if r['id'] in dry else '-',
                               'y' if r['id'] in J else 'n', w if s != 'kept' else dry.get(r['id'], '-')]) + '\n')
    byid = {r['id']: r for r in pop}
    with open('%s/judged-%s.tsv' % (OUT, lg), 'w', encoding='latin-1') as f:
        cols = list(pop[0].keys())
        f.write('\t'.join(cols) + '\n')
        for i in judged:
            f.write('\t'.join(byid[i][c] for c in cols) + '\n')
    for i, w in fails:
        print('FAILURE', i, w)
    inc = floors(per, nm, nn)
    print('R68ACENSUS leg=%s M=%d N=%d strata=%s dropped=%d failures=%d %s' % (
        lg, nm, nn, ','.join('%s:%d' % kv for kv in per.items()), len(dropped), len(fails),
        'INCOMPLETE ' + '; '.join(inc) if inc else 'floors-ok'))
    sys.exit(3 if fails else 0)


def selftest():
    pop = []
    for g, ss, n in (('M', STRATA_M, 16), ('N', ('short', 'long'), 16)):
        k = 0
        for j in range(n):
            for s in ss:
                k += 1; pop.append(dict(id='%s%02d%s' % (g, k, s[:1]), group=g, stratum=s, rank=str(k)))
    ok = True

    def chk(name, cond):
        nonlocal ok
        print('selftest', 'ok ' if cond else 'BAD', name); ok &= bool(cond)

    j, per, nm, nn = select(pop, set())
    chk('no drops: 12 a stratum, 48 M, 24 N', per == {s: 12 for s in STRATA_M} and nm == 48 and nn == 24 and not floors(per, nm, nn))
    wt = sorted((r for r in pop if r['stratum'] == 'W/tab'), key=lambda r: int(r['rank']))
    d = {wt[0]['id'], wt[3]['id']}
    j2, per2, _, _ = select(pop, d)
    want = [r['id'] for r in wt if r['id'] not in d][:12]
    chk('two W/tab drops refilled from W/tab spares 13 and 14, in rank order', [x for x in j2 if x in {r['id'] for r in wt}] == want
        and want[-2:] == [wt[12]['id'], wt[13]['id']])
    chk('the other strata unchanged by W/tab drops', all(per2[s] == 12 for s in STRATA_M) and
        [x for x in j2 if x not in {r['id'] for r in wt}] == [x for x in j if x not in {r['id'] for r in wt}])
    d6 = {r['id'] for r in wt[:6]}
    j3, per3, nm3, _ = select(pop, d6)
    chk('six W/tab drops: W/tab has 10, never refilled from another stratum', per3['W/tab'] == 10 and nm3 == 46
        and not any(x in d6 for x in j3))
    d9 = {r['id'] for r in wt[:9]}
    _, per4, nm4, nn4 = select(pop, d9)
    f4 = floors(per4, nm4, nn4)
    chk('nine W/tab drops: 7 judged, stratum under 8 -> INCOMPLETE', per4['W/tab'] == 7 and any('W/tab' in x for x in f4))
    rt = sorted((r for r in pop if r['stratum'] == 'R/tab'), key=lambda r: int(r['rank']))
    dm = {r['id'] for r in wt[:5]} | {r['id'] for r in rt[:5]}
    _, per5, nm5, nn5 = select(pop, dm)
    f5 = floors(per5, nm5, nn5)
    chk('five drops in each of two strata: M 46 >= 40, strata 11 each, floors ok', nm5 == 46 and not f5)
    rc = sorted((r for r in pop if r['stratum'] == 'R/cmp'), key=lambda r: int(r['rank']))
    wc = sorted((r for r in pop if r['stratum'] == 'W/cmp'), key=lambda r: int(r['rank']))
    dm2 = {r['id'] for x in (wt, rt, rc, wc) for r in x[:7]}
    _, per6, nm6, nn6 = select(pop, dm2)
    f6 = floors(per6, nm6, nn6)
    chk('seven drops in every stratum: M 36 under the floor 40 -> INCOMPLETE', nm6 == 36 and any('M judged 36' in x for x in f6))
    nr = sorted((r for r in pop if r['group'] == 'N'), key=lambda r: int(r['rank']))
    dn = {r['id'] for r in nr[:13]}
    j7, _, _, nn7 = select(pop, dn)
    f7 = floors({s: 12 for s in STRATA_M}, 48, nn7)
    chk('thirteen N drops: N 19 under its floor 20 -> INCOMPLETE; N refilled in rank order', nn7 == 19 and any('N judged 19' in x for x in f7)
        and [x for x in j7 if x.startswith('N')] == [r['id'] for r in nr[13:32]])
    # the N census failure: judge_row on planted texts
    import tempfile
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../lib')); import pcrec_tmproot  # roots tempfile + TMPDIR (scripts/tmpdir.sh), never /tmp
    d = tempfile.mkdtemp(prefix='r68a-census-selftest.')
    os.environ['OUT'] = d
    for a in ('H', 'W', 'Wd'):
        os.makedirs('%s/c/%s' % (d, a))
    sh = 'static const unsigned char rx_mf1_sh[256] = { 2 };\n'
    for i, (h, w, wd) in {'n1': (sh, sh + ' ', sh), 'n2': (sh, sh, sh), 'm1': (sh, 'walk', 'walk'), 'm2': (sh, 'walk', 'walk2'),
                          'm3': (sh + sh, 'walk', 'walk'), 'm4': (sh, sh, sh)}.items():
        for a, t in (('H', h), ('W', w), ('Wd', wd)):
            open('%s/c/%s/%s.c' % (d, a, i), 'w').write(t)
    jr = lambda i, g: judge_row((dict(id=i, group=g), 'false-cc', '2', 'self'))[1:]
    chk('N row whose texts differ is a FAILURE', jr('n1', 'N')[0] == 'FAILURE')
    chk('N row with equal texts holding sh is kept', jr('n2', 'N')[0] == 'kept')
    chk("M row whose W differs from no-window-skip's text is dropped", jr('m2', 'M')[0] == 'drop' and 'no-window-skip' in jr('m2', 'M')[1])
    chk('M row with two sites is dropped', jr('m3', 'M')[0] == 'drop' and 'not one' in jr('m3', 'M')[1])
    chk('M row whose W keeps the hop is dropped', jr('m4', 'M')[0] == 'drop')
    chk('M row whose leg compiler cannot build is dropped (never kept unchecked)', jr('m1', 'M')[0] == 'drop')
    print('r68a_census selftest', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        selftest()
    {'drops': drops, 'leg': leg}[sys.argv[1]]()
