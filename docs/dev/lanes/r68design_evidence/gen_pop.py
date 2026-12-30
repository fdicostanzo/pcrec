"""r68design: the FROZEN population of r68time_rule.md, made before any program of it was timed (COUNTS only).

Two lists, one file (`r68_pop.tsv`):
  limit a (the hop): generated windows that take D-hors TODAY (B-hors's `<H>sh[256]` in the default `--no-captures`
    text), banded by E[sh], the expected shift under the default analysis's byte-rate (read from the emitted table).
  limit b (the table floor): generated one-stop windows whose walk is B-walk (or B-walk-table at 6+) TODAY, banded by
    the stop test's written compares (kit_set_cmps's count, read from `--memfn=no-byte-table`'s text).
EXCLUDED (by pattern, then by search text): every pattern of findwhy (pop.tsv, man.tsv), loopmend (man.tsv, pop_all.tsv,
sel.tsv), loopwhy (fresh.tsv, fresh2.tsv), capnight (manifest.tsv, set.tsv), u2time = the wrapper's timing (u2time_pop.tsv,
lane/u2time-x86), r67design's prototype population (= u2time's), and this lane's own design evidence (kern.py's nine
classes, hors_sites.tsv's corpus windows); a candidate whose search text (the loop's statement with the prefix cut, and
the file-scope table) equals the text of any excluded pattern is excluded too. pcrec-bench is not on the Mac: the job
drops bench rows at its dry run (r68time_rule.md "Population").
Order: by sha256 of the pattern; the first N of each band are taken. Nothing is chosen by hand.

python3 -I -B gen_pop.py PCREC TREE RATE.txt OUTDIR  ->  OUTDIR/r68_pop.tsv, a band count on stdout
"""
import hashlib, itertools, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

PCREC, TREE, RATE, OUT = sys.argv[1:5]
rate = [int(x.split()[1]) for x in open(RATE)]
TOT = sum(rate)
L = TREE + '/docs/dev/lanes/'
EXCL_FILES = ['findwhy_evidence/pop.tsv', 'findwhy_evidence/man.tsv', 'loopmend_evidence/man.tsv', 'loopmend_evidence/pop_all.tsv',
              'loopmend_evidence/sel.tsv', 'loopwhy_evidence/fresh.tsv', 'loopwhy_evidence/fresh2.tsv',
              'capnight_evidence/manifest.tsv', 'capnight_evidence/set.tsv', 'r68design_evidence/hors_sites.tsv']
N_A, N_B, N_B_CTL = 12, 30, 20


def forms(v):
    v = v.strip().strip('"')
    out = {v, v.replace('\\\\', '\\')}
    try: out.add(v.encode('latin-1').decode('unicode_escape'))
    except Exception: pass
    return out


def excluded_patterns():
    ex = set()
    for f in EXCL_FILES:
        for l in open(L + f, encoding='latin-1'):
            if l.startswith('#') or not l.strip(): continue
            fl = l.rstrip('\n').split('\t')
            ex |= forms(fl[1] if f.endswith('hors_sites.tsv') else fl[-1])
    u2 = subprocess.run(['git', '-C', TREE, 'show', 'origin/lane/u2time-x86:tests/memfn/timing/u2time_pop.tsv'],
                        capture_output=True, text=True, encoding='latin-1').stdout
    for l in u2.splitlines()[1:]:
        ex |= forms(l.split('\t')[-1])
    for cls in (r'[\x80-\xff]', '[0-9]', '[.!?]', r'[ \t\r\n]', '[A-Za-z]', '[aeiou]', '[0-9a-fA-F]', r'\w', '[aeiouy0-9]'):
        ex.add(cls + r'\b')  # kern.py
    ex.discard('')
    return ex


def emit(pat, extra=()):
    import tempfile
    with tempfile.TemporaryDirectory(dir=os.path.join(OUT, 'tmp')) as d:
        o = os.path.join(d, 'a.c')
        r = subprocess.run([PCREC, '-p', 'rx', '--features', 'all', '--no-captures', *extra, '-o', o, '--pattern', pat],
                           capture_output=True, timeout=60)
        return open(o, encoding='latin-1').read() if r.returncode == 0 and os.path.exists(o) else None


def search_key(src):
    """the search's own text, prefix-free: the file-scope tables and macro lines of the kit, and the scan statement"""
    if not src: return None
    keep = [l for l in src.splitlines() if re.match(r'(static const unsigned char rx_mf\d+_|#define RX_MF\d+_)', l)
            or 'rx_mf1_s = (const unsigned char *)' in l]
    return '\n'.join(keep) or None


SH = re.compile(r'static const unsigned char rx_mf(\d+)_sh\[256\] = \{ ([0-9, ]+) \};')
WV = re.compile(r'#define RX_MF\d+_WV\(\w+, \w+, (\w+)\) while \(\1(?: [+-] \d+)? < \w+ && !\((.*?)\)\) \1\+\+; ')


def hop_facts(src):
    m = SH.search(src or '')
    if not m: return None
    sh = [int(x) for x in m[2].split(',')]
    return max(sh), sum(rate[b] * sh[b] for b in range(256)) / TOT


def walk_cmps(src_nobt):
    ms = WV.findall(src_nobt or '')
    if len(ms) != 1: return None
    return len(re.findall(r'<=|>=|==', ms[0][1]))


def sha(p): return hashlib.sha256(p.encode('latin-1')).hexdigest()


# ---- candidates, limit a: dense classes x window lengths x shapes --------------------------------------------------
DENSE = [r'\w', '[a-z]', '[A-Za-z]', r'[^\s]', r'\S', '[^\n]', '[0-9a-f]', '[0-9A-Fa-f]', '[a-m]', '[n-z]', '[^aeiou]',
         '[[:alnum:]]', '[a-z0-9]', '[a-z0-9_]', '[^ ]', '[a-zA-Z0-9.]', '[a-z.,]', '[^0-9]', '[aeiounrst]', '[a-z ]',
         '[ -~]', '[^A-Z]', '[a-f]', '[0-9a-z-]', r'[\w.-]', '[A-Z0-9a-z+/]', '[aeiou]', '[etaoin]', '[^\n\r]', r'[\w\s]']
SHAPES_A = ['{C}{{{k}}}', r'\b{C}{{{k}}}\b', '{C}{{{k}}}(?=[;:])', '(?<![0-9]){C}{{{k}}}', '{C}{{{k}}}x?', '[A-Z]{C}{{{km1}}}']
LENS = [2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 18, 20, 24, 28, 40]
BANDS_A = [(1.0, 1.5), (1.5, 2.0), (2.0, 3.0), (3.0, 4.0), (4.0, 6.0), (6.0, 10.0), (10.0, 1e9)]


def cand_a():
    out = set()
    for c, k, s in itertools.product(DENSE, LENS, SHAPES_A):
        if k == 2 and s.startswith('[A-Z]'): continue
        out.add(s.format(C=c, k=k, km1=k - 1))
    for c1, c2 in itertools.permutations(DENSE[:12], 2):
        out.add('%s%s' % (c1, c2)); out.add(r'\b%s%s\b' % (c1, c2))
    return sorted(out, key=sha)


# ---- candidates, limit b: classes of 2..6 written compares, one stop, near-miss windows --------------------------
def classes_b():
    import random
    rnd = random.Random(68)
    pool = [chr(x) for x in range(33, 127) if chr(x) not in '\\]^-[']
    seen = set()
    for _ in range(40000):
        parts = []
        for _ in range(rnd.randint(1, 4)):
            a = rnd.choice(pool)
            if rnd.random() < 0.5:
                b = chr(min(126, ord(a) + rnd.randint(1, 12)))
                if b in '\\]^-[' or b <= a: parts.append(a)
                else: parts.append('%s-%s' % (a, b))
            else: parts.append(a)
        c = '[%s]' % ''.join(parts)
        if c not in seen:
            seen.add(c); yield c


SHAPES_B = ['{C}', '{C}[0-9]{{2}}', '{C}[A-Z][a-z]', '{C}(?=[0-9])', r'{C}\b', r'\b{C}', '(?<![a-z]){C}', '{C}x[0-9]']


def judge(p, limit):
    src = emit(p)
    if limit == 'a':
        f = hop_facts(src)
        return (p, 'a', f, search_key(src)) if f else None
    if not src or SH.search(src): return None
    nobt = emit(p, ['--memfn=no-byte-table'])
    n = walk_cmps(nobt)
    if n is None or n < 2 or n > 6: return None
    return (p, 'b', n, search_key(src))


def main():
    os.makedirs(os.path.join(OUT, 'tmp'), exist_ok=True)
    ex = excluded_patterns()
    exkeys = set()
    with ThreadPoolExecutor(8) as tp:
        for k in tp.map(lambda p: search_key(emit(p)), sorted(x for x in ex if len(x) < 400)):
            if k: exkeys.add(k)
    ca = [p for p in cand_a() if p not in ex]
    cb = sorted({s.format(C=c) for c in itertools.islice(classes_b(), 900) for s in SHAPES_B} - ex, key=sha)
    with ThreadPoolExecutor(8) as tp:
        ra = [r for r in tp.map(lambda p: judge(p, 'a'), ca) if r]
        rb = [r for r in tp.map(lambda p: judge(p, 'b'), cb[:5000]) if r]
    rows, keys, cnt = [], set(exkeys), {}
    for p, lim, f, key in ra:
        k, esh = f
        band = next(i for i, (lo, hi) in enumerate(BANDS_A) if lo <= esh < hi)
        if cnt.get(('a', band), 0) >= N_A or key in keys: continue
        keys.add(key); cnt[('a', band)] = cnt.get(('a', band), 0) + 1
        rows.append(('a', 'E%d' % band, '%d' % k, '%.3f' % esh, p))
    for p, lim, n, key in rb:
        need = N_B_CTL if n == 2 else N_B
        if cnt.get(('b', n), 0) >= need or key in keys: continue
        keys.add(key); cnt[('b', n)] = cnt.get(('b', n), 0) + 1
        rows.append(('b', 'C%d' % n, '-', '%d' % n, p))
    with open(os.path.join(OUT, 'r68_pop.tsv'), 'w', encoding='latin-1') as f:
        f.write('# r68time_rule.md population, FROZEN with the rule; gen_pop.py; excluded patterns %d, excluded search texts %d\n'
                % (len(ex), len(exkeys)))
        f.write('id\tlimit\tband\tk\tvalue\tpattern_esc\n')
        for i, r in enumerate(rows):
            f.write('r68_%03d\t%s\t%s\t%s\t%s\t%s\n' % (i, r[0], r[1], r[2], r[3], r[4].encode('unicode_escape').decode('latin-1')))
    print('excluded patterns', len(ex), 'search texts', len(exkeys), '| candidates a', len(ca), 'taking D-hors', len(ra),
          '| candidates b', min(len(cb), 5000), 'B-walk 2..6', len(rb))
    for b in sorted(cnt): print(b, cnt[b])


main()
