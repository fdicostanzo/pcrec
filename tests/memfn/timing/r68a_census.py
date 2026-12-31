"""r68a: the census of R-68 (a)'s timing (docs/dev/lanes/r68time_rule.md rev 3.1, FROZEN at 8243307c3: "Population",
"At the dry run", "The judged rows are read from the census, not assumed"). No time is read here.

  python3 -I -B r68a_census.py leg LEG CC OLEV  OUT/census-LEG.tsv (every population row: kept or dropped, the reason) and
                                                OUT/judged-LEG.tsv (the judged rows); last line `R68ACENSUS ...`; exit 3 on an
                                                N census FAILURE (the fact moved a k >= 3 site: stop before timing, to main).
                                                With env DROPLIST (the committed r68a_drops.tsv, R-9) the judged set is the
                                                list's, the leg's own census must agree with it (else exit 4, STOP: make the
                                                list again), and OUT/apart-LEG.tsv names the rows dropped only by OTHER legs
                                                whose code differs here: timed apart, never judged
  python3 -I -B r68a_census.py boxdrops BOX OUT.tsv LEG..  the box's drops file (R-9): each leg's census verdict a row,
                                                + the bench drops (BOX x86: the box's pcrec-bench, read only) + R-67's list
  python3 -I -B r68a_census.py union X86.tsv MAC.tsv OUT.tsv  THE ONE COMMITTED LIST (R-9): the union of every leg's census
                                                drops + bench + R-67's (id, pattern sha256, reason, the legs); STOPS (exit
                                                5, no list) if it takes more than a tenth of an M stratum's rows that differ
                                                on some leg, leaves a text under 4 judged M rows, or breaks a floor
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


def bench_live(E, L, pop):
    """the bench drops, LIVE, made on the Linux box only (inside `r68a_job.sh --drops-x86`): a row whose pattern OR search
    text equals a pcrec-bench pattern's. pcrec-bench is read only (git --no-optional-locks). -> (commit, [(id, why)], note)"""
    root, B = L.bench_rows(E['REPO'])
    if not B:
        sys.exit('refused: no pcrec-bench patterns under %s: the x86 drops read the box\'s pcrec-bench checkout' % root)
    g = lambda *a: subprocess.run(['git', '--no-optional-locks', '-C', root] + list(a), capture_output=True, text=True)
    c = g('rev-parse', 'HEAD')
    if c.returncode:
        sys.exit('refused: %s is not in a git checkout' % root)
    if g('status', '--porcelain', '--untracked-files=no', '.').stdout.strip():
        sys.exit('refused: the pcrec-bench checkout has local changes under %s: its commit would not name the patterns read' % root)
    tmp = E['OUT'] + '/tmp/bench'; os.makedirs(tmp, exist_ok=True)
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
    return c.stdout.strip(), out, '%d bench patterns, %d search texts at %s' % (len(B), len(bkeys), root)


ALL_LEGS = ('x86-gcc-O2', 'x86-clang-O2', 'x86-gcc-O3', 'x86-clang-O3', 'mac-gcc-O2', 'mac-clang-O2')
BOXHEAD = ['id', 'group', 'stratum', 'rank', 'pattern_sha256', 'source', 'census', 'reason', 'texts']
LISTHEAD = ['id', 'pattern_sha256', 'reason', 'legs']
SOURCES = ('bench', 'r67')   # a drop for every leg; never timed apart


def pat_sha(L, r):
    import hashlib
    return hashlib.sha256(L.unesc(r['pattern_esc'])).hexdigest()


def tname(x):
    return os.path.basename(x).replace('.set', '')


def r67_drops(E, L, pop):
    f3 = set()
    for l in open(E['FRESH3'], encoding='latin-1'):
        p = l.rstrip('\n').split('\t')
        if len(p) > 3:
            f3.add(L.unesc(p[3]))
    return [(r['id'], "in R-67's frozen list (fresh3.tsv)") for r in pop if L.unesc(r['pattern_esc']) in f3]


def boxdrops():
    """`boxdrops BOX OUT.tsv LEG..`: after each leg's census (OUT/census-LEG.tsv, compile only), the box's drops file (R-9):
    one line per (row, leg) census verdict, plus the bench drops (x86: live, read only) and R-67's list. The union reads two."""
    E = os.environ; OUT = E['OUT']; sys.path.insert(0, E['TOOLS'])
    import u2time_lib as L
    box, dst, legs = sys.argv[2], sys.argv[3], sys.argv[4:]
    pop = read_pop(E['POP'])
    tx = {}
    for l in open(OUT + '/texts.tsv'):
        f = l.rstrip('\n').split('\t')
        tx[f[0]] = ' '.join(sorted(tname(x) for x in f[1].split()))
    bc, bench, note = ('none', [], 'no pcrec-bench on this box')
    if box == 'x86':
        bc, bench, note = bench_live(E, L, pop)
    lines = []
    byid = {r['id']: r for r in pop}
    for lg in legs:
        for c in read_pop('%s/census-%s.tsv' % (OUT, lg)):
            r = byid[c['id']]
            lines.append([r['id'], r['group'], r['stratum'], r['rank'], pat_sha(L, r), lg, c['census'],
                          c['reason'] if c['census'] != 'kept' else '-', tx.get(r['id'], '')])
    for src, dl in (('bench', bench), ('r67', r67_drops(E, L, pop))):
        for i, w in dl:
            r = byid[i]
            lines.append([i, r['group'], r['stratum'], r['rank'], pat_sha(L, r), src, 'drop', w, tx.get(i, '')])
    with open(dst, 'w') as f:
        f.write('# r68a box drops (R-9): box=%s U=%s pcrec-bench=%s legs=%s (%s)\n' % (box, E['U_SHA'], bc, ','.join(legs), note))
        f.write('\t'.join(BOXHEAD) + '\n')
        for x in lines:
            f.write('\t'.join(x) + '\n')
    nd = len({x[0] for x in lines if x[6] != 'kept'})
    print('R68ABOXDROPS box=%s legs=%s rows dropped on some leg or source %d (bench %d, r67 %d) -> %s' % (
        box, ','.join(legs), nd, len(bench), sum(x[5] == 'r67' for x in lines), dst))


def read_head(path, want):
    hd, rows = {}, []
    for l in open(path, encoding='latin-1'):
        l = l.rstrip('\n')
        if l.startswith('#'):
            for kv in l[1:].split():
                if '=' in kv:
                    k, v = kv.split('=', 1); hd.setdefault(k, v)
            continue
        rows.append(l.split('\t'))
    if not rows or rows[0] != want:
        sys.exit('refused: %s: its header row is not %s' % (path, '/'.join(want)))
    return hd, [dict(zip(want, x)) for x in rows[1:]]


def union_of(boxfiles, pop, need_legs=ALL_LEGS):
    """the committed list (R-9) from the boxes' files -> (header, rows [(id, sha, reason, legs)], stops [str], info [str])"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from r68a_ana import TEXTS
    heads, lines = [], []
    for b in boxfiles:
        h, ls = read_head(b, BOXHEAD); heads.append(h); lines += ls
    stops, info = [], []
    us = {h.get('U') for h in heads}
    if len(us) != 1:
        return None, [], ['the box files were made at different U commits: %s' % ' '.join(sorted(map(str, us)))], info
    legs = sorted({x['source'] for x in lines if x['source'] not in SOURCES})
    miss = [l for l in need_legs if l not in legs]
    if miss:
        stops.append('the box files lack legs %s' % ','.join(miss))
    bcs = sorted({h.get('pcrec-bench') for h in heads} - {'none', None})
    byid = {r['id']: r for r in pop}
    per = {}
    for x in lines:
        if x['id'] not in byid:
            return None, [], ['%s is not a population row' % x['id']], info
        per.setdefault(x['id'], []).append(x)
    for i, xs in per.items():
        if len({x['pattern_sha256'] for x in xs}) > 1 or len({x['texts'] for x in xs}) > 1:
            stops.append('%s: the boxes disagree on its pattern or texts' % i)
        f = [x for x in xs if x['census'] == 'FAILURE']
        if f:
            stops.append('%s: N census FAILURE on %s (%s)' % (i, ','.join(x['source'] for x in f), f[0]['reason']))
    out, dropped = [], set()
    for r in pop:
        dl = [x for x in per.get(r['id'], []) if x['census'] != 'kept']
        if not dl:
            continue
        dropped.add(r['id'])
        rs = {}
        for x in dl:
            rs.setdefault(x['reason'], []).append(x['source'])
        out.append((r['id'], dl[0]['pattern_sha256'], '; '.join('%s (%s)' % (w, ','.join(v)) for w, v in sorted(rs.items())),
                    ','.join(sorted({x['source'] for x in dl}))))
    # the tenth (R-9 2, R-11): per M stratum, its rows that DIFFER ON SOME LEG: kept by some leg's census (H and W machine
    # code differ there) OR taken by a source (the bench list, R-67's list: R-11, such a drop counts among the rows that differ,
    # so it cannot shrink its own base); the union may take no more than a tenth of them. N rows never differ (H == W): no tenth.
    for s_ in STRATA_M:
        diff = [r['id'] for r in pop if r['group'] == 'M' and r['stratum'] == s_ and any(
            (x['census'] == 'kept' and x['source'] not in SOURCES) or (x['census'] != 'kept' and x['source'] in SOURCES)
            for x in per.get(r['id'], []))]
        took = [i for i in diff if i in dropped]
        info.append('stratum %s: %d rows differ on some leg, the union takes %d (a tenth: %.1f)' % (s_, len(diff), len(took), len(diff) / 10))
        if len(took) > len(diff) / 10:
            stops.append('the union takes %d of stratum %s\'s %d rows that differ on some leg, more than a tenth (%s)' % (
                len(took), s_, len(diff), ' '.join(took)))
    judged, pst, nm, nn = select(pop, dropped)
    tx = {i: set(xs[0]['texts'].split()) for i, xs in per.items() if xs}
    jm = [i for i in judged if byid[i]['group'] == 'M']
    for t in TEXTS:
        n = sum(t in tx.get(i, set()) for i in jm)
        if n < 4:
            stops.append('text %s has %d judged rows, under 4' % (t, n))
    stops += floors(pst, nm, nn)
    hd = dict(U=us.pop(), bench=','.join(bcs) or 'none', legs=','.join(legs))
    info.append('judged M %d N %d strata %s' % (nm, nn, ','.join('%s:%d' % kv for kv in pst.items())))
    return hd, out, stops, info


def union():
    """`union X86.tsv MAC.tsv OUT.tsv`: the ONE committed drop list (R-9), or STOP (exit 5, no list written) before any timing"""
    import hashlib
    E = os.environ
    a, b, dst = sys.argv[2:5]
    pop = read_pop(E['POP'])
    hd, out, stops, info = union_of([a, b], pop)
    for l in info:
        print('# ' + l)
    if stops:
        print('R68ADROPS STOP (the kit asks main; no list written): ' + '; '.join(stops))
        sys.exit(5)
    sh = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
    with open(dst, 'w') as f:
        f.write('# r68a drops (R-9): made by r68a_job.sh --drops-union U=%s pcrec-bench=%s legs=%s from x86 %s mac %s: '
                '%d rows. A leg refuses unless `git diff --quiet U U_SHA -- <EMIT paths>` holds.\n' % (
                    hd['U'], hd['bench'], hd['legs'], sh(a), sh(b), len(out)))
        f.write('\t'.join(LISTHEAD) + '\n')
        for x in out:
            f.write('\t'.join(x) + '\n')
    print('R68ADROPS UNION ok: %d rows -> %s' % (len(out), dst))


def read_list(path, pop, L):
    """the COMMITTED list: every row's pattern sha256 must be the population's -> (header, {id: (reason, set(legs))})"""
    hd, rows = read_head(path, LISTHEAD)
    byid = {r['id']: r for r in pop}; out = {}
    for x in rows:
        if x['id'] not in byid:
            sys.exit('refused: %s: %s is not a population row' % (path, x['id']))
        if pat_sha(L, byid[x['id']]) != x['pattern_sha256']:
            sys.exit('refused: %s: %s pattern sha256 differs from the population\'s' % (path, x['id']))
        out[x['id']] = (x['reason'], set(x['legs'].split(',')))
    return hd, out


def agree(pop, X, lst, lg):
    """R-9: this leg's census X {id: (verdict, why)} against the committed list lst {id: (reason, legs)} -> (dry {id: reason},
    apart [ids dropped only by OTHER legs and kept here: timed apart, never judged], bad [disagreements: STOP exit 4]).
    A row the list drops by a source (bench, R-67's list) is dropped everywhere and is never a disagreement."""
    dry, apart, bad = {}, [], []
    for r in pop:
        i = r['id']; mine = X[i][0] != 'kept'; w, lg_ = lst.get(i, ('-', set()))
        if mine != (lg in lg_) and not (lg_ & set(SOURCES)):
            bad.append('%s (census %s: %s; list %s)' % (i, X[i][0], X[i][1], ('drops it on ' + ','.join(sorted(lg_))) if lg_ else 'keeps it'))
        if i in lst:
            dry[i] = w
            if not mine and not (lg_ & set(SOURCES)):
                apart.append(i)   # dropped only by other legs: timed here apart, not judged (R-9 1)
    return dry, apart, bad


def leg():
    from multiprocessing import Pool
    import multiprocessing
    multiprocessing.set_start_method('fork', force=True)
    E = os.environ; OUT = E['OUT']; lg, cc, olev = sys.argv[2:5]
    pop = read_pop(E['POP'])
    if E.get('R68A_FAKE_CENSUS'):   # the fake leg (r68a_job.sh --selftest-leg): the census verdicts from a file, no compiler
        X = {}
        for l in open(E['R68A_FAKE_CENSUS']):
            f = l.rstrip('\n').split('\t')
            if len(f) == 3 and f[0] != 'id':
                X[f[0]] = (f[1], f[2])
    else:
        with Pool(int(E.get('J', '4'))) as p:
            X = {i: (s, w) for i, s, w in p.map(judge_row, [(r, cc, olev, lg) for r in pop], chunksize=2)}
    fails = [(i, w) for i, (s, w) in X.items() if s == 'FAILURE']
    dry, apart, bad, lst = {}, [], [], {}
    if E.get('DROPLIST'):   # R-9: the judged set is the committed list's; this leg's census must agree with it
        sys.path.insert(0, E['TOOLS']); import u2time_lib as L
        _, lst = read_list(E['DROPLIST'], pop, L)
        dry, apart, bad = agree(pop, X, lst, lg)
        dropped = set(lst)
    else:
        dropped = {i for i, (s, w) in X.items() if s != 'kept'}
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
    with open('%s/apart-%s.tsv' % (OUT, lg), 'w', encoding='latin-1') as f:
        cols = list(pop[0].keys())
        f.write('\t'.join(cols + ['dropped_by']) + '\n')
        for i in apart:
            f.write('\t'.join([byid[i][c] for c in cols] + [','.join(sorted(lst[i][1]))]) + '\n')
    for i, w in fails:
        print('FAILURE', i, w)
    if bad:
        print('R68ACENSUS leg=%s STOP the leg\'s census disagrees with the committed list on %d rows (make the list again): %s' % (
            lg, len(bad), '; '.join(bad[:8])))
        sys.exit(4)
    inc = floors(per, nm, nn)
    print('R68ACENSUS leg=%s M=%d N=%d strata=%s dropped=%d apart=%d failures=%d %s' % (
        lg, nm, nn, ','.join('%s:%d' % kv for kv in per.items()), len(dropped), len(apart), len(fails),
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
    # R-9: the ONE drop list: union over legs, reasons and legs per row, the tenth STOP, the thin-text STOP, list agreement
    TX = 'dense freq late near none prose log records short source'
    def boxfile(path, box, legs, drop, kept_none=()):
        """drop: {(id, leg): reason}; legs: the box's legs; every M/N row a line a leg"""
        with open(path, 'w') as f:
            f.write('# r68a box drops (R-9): box=%s U=abc123 pcrec-bench=%s legs=%s\n' % (box, 'bc99' if box == 'x86' else 'none', ','.join(legs)))
            f.write('\t'.join(BOXHEAD) + '\n')
            for r in pop:
                tx = TX if r['id'] not in kept_none else TX.replace('late ', '')
                for lg in legs:
                    w = drop.get((r['id'], lg))
                    f.write('\t'.join([r['id'], r['group'], r['stratum'], r['rank'], 'h' + r['id'], lg, 'drop' if w else 'kept', w or '-', tx]) + '\n')
            if box == 'x86':
                f.write('\t'.join([pop[5]['id'], 'M', pop[5]['stratum'], pop[5]['rank'], 'h' + pop[5]['id'], 'bench', 'drop', 'pattern equals bench pattern x/y', TX]) + '\n')
    X86, MAC = ALL_LEGS[:4], ALL_LEGS[4:]
    wt = [r['id'] for r in pop if r['stratum'] == 'W/tab']
    d1 = {(wt[0], 'x86-gcc-O2'): 'H and W machine code equal in the leg', (wt[0], 'x86-gcc-O3'): 'H and W machine code equal in the leg',
          (wt[0], 'mac-clang-O2'): 'the leg compiler did not build H or W'}
    boxfile(d + '/x.tsv', 'x86', X86, d1); boxfile(d + '/m.tsv', 'mac', MAC, d1)
    hd, out, st_, info = union_of([d + '/x.tsv', d + '/m.tsv'], pop)
    row = {x[0]: x for x in out}
    chk('the union: a row dropped on 3 of 6 legs is listed once, with each reason and its legs; the bench drop folded in; no STOP',
        not st_ and set(row) == {wt[0], pop[5]['id']} and row[wt[0]][3] == 'mac-clang-O2,x86-gcc-O2,x86-gcc-O3'
        and row[wt[0]][2] == 'H and W machine code equal in the leg (x86-gcc-O2,x86-gcc-O3); the leg compiler did not build H or W (mac-clang-O2)'
        and row[pop[5]['id']][3] == 'bench' and hd['bench'] == 'bc99' and hd['U'] == 'abc123')
    d2 = dict(d1); d2[(wt[1], 'mac-gcc-O2')] = 'H and W machine code equal in the leg'
    boxfile(d + '/m2.tsv', 'mac', MAC, d2)
    _, _, st2, _ = union_of([d + '/x.tsv', d + '/m2.tsv'], pop)
    chk('the tenth: the union takes 2 of W/tab\'s 16 rows that differ on some leg -> STOP', any('more than a tenth' in x and 'W/tab' in x for x in st2))
    boxfile(d + '/m3.tsv', 'mac', MAC, {(wt[0], 'mac-gcc-O2'): 'H and W machine code equal in the leg'})
    boxfile(d + '/x3.tsv', 'x86', X86, {(wt[0], 'x86-gcc-O2'): 'H and W machine code equal in the leg'})
    _, out3, st3, _ = union_of([d + '/x3.tsv', d + '/m3.tsv'], pop)
    chk('one row of a 16-row stratum is a tenth or under: no STOP', not st3 and len(out3) == 2)
    mrows = [r['id'] for r in pop if r['group'] == 'M']
    boxfile(d + '/x4.tsv', 'x86', X86, {}, kept_none=set(mrows[3:])); boxfile(d + '/m4.tsv', 'mac', MAC, {}, kept_none=set(mrows[3:]))
    _, _, st4, _ = union_of([d + '/x4.tsv', d + '/m4.tsv'], pop)
    chk('a text on 3 judged M rows after the union -> STOP naming it', any(x == 'text late has 3 judged rows, under 4' for x in st4))
    _, _, st5, _ = union_of([d + '/x.tsv'], pop)
    chk('the union without the Mac legs -> STOP', any('lack legs mac-gcc-O2,mac-clang-O2' in x for x in st5))
    open(d + '/x6.tsv', 'w').write(open(d + '/x.tsv').read().replace('U=abc123', 'U=def456', 1))
    _, _, st6, _ = union_of([d + '/x6.tsv', d + '/m.tsv'], pop)
    chk('box files made at different U commits -> STOP', any('different U commits' in x for x in st6))
    # R-11: a row a source takes counts among its stratum's rows that differ, even when every leg's census drops it too
    rt = [r['id'] for r in pop if r['stratum'] == 'R/tab']
    allx = {(rt[0], lg): 'H and W machine code equal in the leg' for lg in X86}; allm = {(rt[0], lg): 'H and W machine code equal in the leg' for lg in MAC}
    boxfile(d + '/x7.tsv', 'x86', X86, allx); boxfile(d + '/m7.tsv', 'mac', MAC, allm)
    t = open(d + '/x7.tsv').read().replace('\t'.join([pop[5]['id'], 'M', pop[5]['stratum'], pop[5]['rank'], 'h' + pop[5]['id'], 'bench']),
                                           '\t'.join([rt[0], 'M', 'R/tab', [r['rank'] for r in pop if r['id'] == rt[0]][0], 'h' + rt[0], 'bench']))
    open(d + '/x7.tsv', 'w').write(t)
    _, _, st7, info7 = union_of([d + '/x7.tsv', d + '/m7.tsv'], pop)
    chk('R-11: a row the bench list takes (and every leg drops) counts in its stratum\'s base: R/tab 16 rows differ, 1 taken',
        not st7 and 'stratum R/tab: 16 rows differ on some leg, the union takes 1 (a tenth: 1.6)' in info7)
    print('r68a_census selftest', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        selftest()
    {'leg': leg, 'boxdrops': boxdrops, 'union': union}[sys.argv[1]]()
