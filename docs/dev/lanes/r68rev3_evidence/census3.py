"""r68rev3 (design evidence, COUNTS only, never times): every corpus D-hors site at R-67's BUILT code, limit (a) as
ruled in R-7 (the hop declined at k <= 2), what it moves, and what each moved site costs before and after.

Input: PATS.tsv (rev 2's make_pats.py: every byte-corpus pattern of tests/**/*.rxt by `--list-source`). Each pattern
compiled `-p rx --features all`, with groups ("cap") and `--no-captures` ("nocap"), by PCREC (built at the baseline).
Per D-hors site (esh.py's reader, rev 2): k = the window's positions (probe offset D + 1; the fact (a) reads), the shift
table's largest entry, the verify's tested offsets, m(STOP), M, E_rate and E_fail under default, log, weblog, flat.

At every site with k <= 2 (the sites (a) moves), and at every k >= 3 site E_fail would have declined at 1.4, 2 or 3
(reported, not deciding): two texts, H (today: the hop) and W (`--memfn=no-window-skip`: the row below D-hors, which is
exactly what (a)'s decline renders, since (a) only withholds D-hors's fact), compiled -O2 by gcc-16 (arm64; R-67's `#if`
takes its gcc arm), Apple clang (arm64) and clang -target x86_64-apple-macos (the `#else` arm, today's loop). Read off
the machine code (r68design_evidence/kern.py's `hot`): the smallest backward conditional-branch loop holding a byte
load, its instructions and branches (H: one probe; W: one byte of the walk). With replay3.py's advance a failing probe
at the driver's semantics on six texts, the COUNT model per byte of failing text is
    H: H_insns / advance            W: W_insns (the walk's turn alone)
Both of its errors favour the hop (H's two dependent loads, about 10 cycles a probe on Zen 4 (losswhy cause 7), are not
counted; W's exits to the verify at each stop byte are not counted against H's own), so "the hop wins by count" is an
UPPER BOUND on the sites where the hop wins.

python3 -I -B census3.py PCREC TREE PATS.tsv OUTDIR -> OUTDIR/sites.tsv, OUTDIR/moved.tsv, OUTDIR/census.txt
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'r68rev2_evidence'), os.path.join(HERE, '..', 'r68design_evidence')]
import esh  # noqa: E402
import replay3  # noqa: E402
from kern import hot  # noqa: E402

PCREC, TREE, PATS, OUT = sys.argv[1:5]
TMP = os.environ.get('TMPDIR') or None
THREADS = int(os.environ.get('R68_THREADS', '4'))
RATES = {a: esh.rate(PCREC, a) for a in esh.ANALYSES}
RATES['flat'] = [1] * 256
CANDS = (1.4, 2.0, 3.0)
CELLS = [('gcc16-a64', 'gcc-16', [], 'arm64'), ('clang-a64', 'clang', [], 'arm64'),
         ('clang-x86', 'clang', ['-target', 'x86_64-apple-macos'], 'x86')]
NATURAL = ('prose', 'source', 'log', 'records')


def unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'\\': '\\', 't': '\t', 'n': '\n', 'r': '\r'}.get(s[i + 1], '\\' + s[i + 1])); i += 2
        else:
            out.append(s[i]); i += 1
    return ''.join(out)


def row_kind(t):
    if not t: return 'none'
    if re.search(r'sh\[256\]', t): return 'hop'
    wl = re.search(r'#define \w+_WL\(', t)
    if re.search(r'st\[256\]', t): return 'table' + ('+WL' if wl else '')
    if re.search(r'_WV\(', t): return 'walk' + ('+WL' if wl else '')
    if 'memchr' in t: return 'memchr'
    return 'other'


def one(row):
    pat, flags = row
    p = unesc(pat)
    if flags and re.fullmatch(r'[imsx]+', flags): p = '(?%s)%s' % (flags, p)
    elif flags: return []
    res = []
    for arm, extra in (('cap', []), ('nocap', ['--no-captures'])):
        src = esh.emit(PCREC, p, extra, TMP)
        if not src or not esh.SH.search(src): continue
        ss = esh.sites(src)
        if ss is None: res.append((arm, pat, p, extra, None)); continue
        for s in ss: res.append((arm, pat, p, extra, s))
    return res


def cost(p, extra, tag):
    """H and W machine-code counts for one site: {cell: ((H ins, br), (W ins, br))}, W's row kind"""
    d = os.path.join(OUT, 'obj'); os.makedirs(d, exist_ok=True)
    out, kinds = {}, {}
    for f, more in (('H', []), ('W', ['--memfn=no-window-skip'])):
        c = os.path.join(d, '%s_%s.c' % (tag, f))
        subprocess.run([PCREC, '-p', 'rx', '--features', 'all', *extra, *more, '-o', c, '--pattern', p], check=True,
                       capture_output=True, timeout=120)
        txt = open(c, encoding='latin-1').read()
        kinds[f] = row_kind(txt); kinds[f + '_bytes'] = len(txt)
        for name, cc, cx, arch in CELLS:
            o = c[:-2] + '_' + name + '.o'
            r = subprocess.run([cc, '-O2', '-c', '-w', *cx, '-o', o, c], capture_output=True)
            out.setdefault(name, {})[f] = hot(o, arch) if r.returncode == 0 else None
    return out, kinds


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in open(PATS, encoding='latin-1')]
    rows = [(r[0], r[1] if len(r) > 1 else '') for r in rows]
    with ThreadPoolExecutor(THREADS) as tp:
        found = [x for res in tp.map(one, rows) for x in res]
    T = replay3.texts(TREE, RATES['default'])
    unparsed = [x for x in found if x[4] is None]
    sites = [x for x in found if x[4] is not None]
    hdr = ['arm', 'pattern', 'k', 'max_sh', 'offsets', 'm_stop', 'M'] + \
          ['Efail_%s' % a for a in RATES] + ['adv_%s' % x for x in T] + ['matches_%s' % x for x in T]
    lines, moved, efail_k3 = [], [], {v: [] for v in CANDS}
    for arm, pat, p, extra, s in sites:
        f = {a: s.facts(r) for a, r in RATES.items()}
        rp = {x: replay3.replay(s, T[x]) for x in T}
        k = replay3.kwin(s)
        lines.append([arm, pat, k, s.k, ','.join(str(o) for o, _ in s.tests), '%.4f' % f['default']['m_stop'],
                      '%.4f' % f['default']['M']] + ['%.3f' % f[a]['e_fail'] for a in RATES] +
                     ['%.3f' % rp[x][0] for x in T] + [str(rp[x][3]) for x in T])
        if k <= 2: moved.append((arm, pat, p, extra, s, f, rp, k))
        else:
            for v in CANDS:
                if min(f[a]['e_fail'] for a in esh.ANALYSES) < v: efail_k3[v].append((arm, pat, p, extra, s, f, rp, k))
    with open(os.path.join(OUT, 'sites.tsv'), 'w', encoding='latin-1') as o:
        o.write('\t'.join(hdr) + '\n')
        for l in sorted(lines, key=lambda l: (l[2], l[1], l[0])): o.write('\t'.join(map(str, l)) + '\n')
    # costs, at every moved site and every k >= 3 site E_fail would have declined at 3 (the widest candidate)
    need = {(x[0], x[1]): x for x in moved + efail_k3[3.0]}
    with ThreadPoolExecutor(THREADS) as tp:
        costs = dict(zip(need, tp.map(lambda kv: cost(kv[2], kv[3], 's%03d_%s' % (sorted(need).index((kv[0], kv[1])), kv[0])),
                                      [need[q] for q in need])))
    mh = ['arm', 'pattern', 'k', 'E_fail_default', 'E_fail_least', 'W_row', 'bytes_H', 'bytes_W'] + \
         ['%s_%s' % (c[0], f) for c in CELLS for f in ('H', 'W')] + \
         ['adv_%s' % x for x in T] + ['%s_wins_by_count' % c[0] for c in CELLS]
    rep = []

    def row_of(x):
        arm, pat, p, extra, s, f, rp, k = x
        cs, kinds = costs[(arm, pat)]
        r = [arm, pat, k, '%.3f' % f['default']['e_fail'], '%.3f' % min(f[a]['e_fail'] for a in esh.ANALYSES), kinds['W'],
             kinds['H_bytes'], kinds['W_bytes']]
        wins = []
        for c in CELLS:
            h, w = cs[c[0]].get('H'), cs[c[0]].get('W')
            r += ['%d/%d' % h if h else 'ERR', '%d/%d' % w if w else 'ERR']
            # texts where H's instructions a byte (one probe over its advance) are below W's a byte
            nat = [x for x in NATURAL if rp[x][0] == rp[x][0]]
            wn = [x for x in nat if h and w and h[0] / rp[x][0] < w[0]]
            wins.append('%d/%d' % (len(wn), len(nat)))
        r += ['%.2f' % rp[x][0] for x in T] + wins
        return r

    with open(os.path.join(OUT, 'moved.tsv'), 'w', encoding='latin-1') as o:
        o.write('# the k <= 2 sites limit (a) moves (H today, W declined); then every k >= 3 site E_fail would have '
                'declined at 3 (reported only). Cells: hot-loop instructions/branches; wins_by_count: natural texts '
                'where H_insns/advance < W_insns (an upper bound on the hop winning)\n')
        o.write('set\t' + '\t'.join(mh) + '\n')
        for x in sorted(moved, key=lambda x: (x[1], x[0])):
            r = row_of(x); rep.append(('moved', r)); o.write('moved\t' + '\t'.join(map(str, r)) + '\n')
        for x in sorted(efail_k3[3.0], key=lambda x: (x[7], x[1], x[0])):
            r = row_of(x); rep.append(('efail', r)); o.write('efail_k3\t' + '\t'.join(map(str, r)) + '\n')
    with open(os.path.join(OUT, 'census.txt'), 'w') as o:
        pr = lambda *a: print(*a, file=o) or print(*a)
        pr('patterns %d; D-hors sites %d over %d patterns; unparsed %d %s' % (
            len(rows), len(sites), len({x[1] for x in sites}), len(unparsed), [x[1] for x in unparsed][:5]))
        byk = {}
        for x in sites: byk[replay3.kwin(x[4])] = byk.get(replay3.kwin(x[4]), 0) + 1
        pr('sites by k (window positions):', ' '.join('%d:%d' % kv for kv in sorted(byk.items())))
        diff = [(x[0], x[1], replay3.kwin(x[4]), x[4].k) for x in sites if replay3.kwin(x[4]) != x[4].k]
        pr('sites whose largest shift differs from k: %d %s' % (len(diff), diff[:8]))
        pr('limit (a), k <= 2: %d sites move (%d patterns): %s' % (
            len(moved), len({x[1] for x in moved}), ' '.join(sorted({x[1] for x in moved}))))
        for v in CANDS:
            pr('E_fail < %.1f under any shipped analysis at k >= 3 (reported, not deciding): %d sites: %s' % (
                v, len(efail_k3[v]), ' '.join(sorted({x[1] for x in efail_k3[v]}))))
        for c in CELLS:
            n = sum(1 for t, r in rep if t == 'moved' and r[-3 + CELLS.index(c)].split('/')[0] != '0')
            pr('moved sites where the hop wins by count on at least one natural text (%s): %d of %d' % (c[0], n, len(moved)))


main()
