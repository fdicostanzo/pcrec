"""u2time: the helpers the population, bundle and census scripts share (R-64 U2's timing, u2time_rule.md).

The walk is read from OLD's text (`--memfn=no-walk-vector`, the build before the walk function, byte for byte):
  B-walk        while (Hc[ + d] < Hn && !(EXPR)) Hc++;
  B-walk-table  { size_t Hk = Hc; while (Hk[ + d] < Hn && !Hst[Hs[Hk[ + d]]]) Hk++; Hc = Hk; }   Hst[256] at file scope
The BAND is the number of written compares (`<=`, `>=`, `==`) of the walk's test as B-walk writes it, read from the text
compiled with `--memfn=no-byte-table` as well (loopmend's count, arms.py). Population row: id, src, args, pattern_esc."""
import os, re, subprocess

A = r'rx_mf\d+_'
CMP = re.compile(r'while \((%s)c( [+-] \d+)? < \1n && !\((.*?)\)\) \1c\+\+;' % A)
TAB = re.compile(r'while \((%s)k( [+-] \d+)? < \1n && !\1st\[\1s\[\1k( [+-] \d+)?\]\]\) \1k\+\+;' % A)
IDX = re.compile(r'(%ss)\[%s[ck]( [+-] \d+)?\]' % (A, A))


def args(a):
    """pcrec's argv for a population row's args word: `-` none; else space-separated, `_` for a space inside one"""
    return [] if a in ('', '-') else [x.replace('_', ' ') for x in a.split()]


def unesc(pe):
    """pattern_esc -> bytes (python escapes, latin-1, as loopmend's man.tsv)"""
    return pe.encode('latin-1').decode('unicode_escape').encode('latin-1')


def esc(p):
    """bytes -> pattern_esc, one TSV field (no tab, no newline)"""
    return p.decode('latin-1').encode('unicode_escape').decode('latin-1')


def compile_c(pcrec, a, pat, out, extra=(), env=None, timeout=120):
    """pcrec -p rx --features all ARGS EXTRA -o OUT --pattern PAT; returns (rc, stderr bytes)"""
    r = subprocess.run([pcrec, '-p', 'rx', '--features', 'all', *args(a), *extra, '-o', out, '--pattern', pat],
                       capture_output=True, timeout=timeout, env=env)
    return r.returncode, r.stderr


def walk(src):
    """the FIRST walk of an OLD text: dict(form 'cmp'|'tab', n walks, d offset, cmps, truth[256] or None); None: no walk"""
    ms = sorted([('cmp', m) for m in CMP.finditer(src)] + [('tab', m) for m in TAB.finditer(src)], key=lambda x: x[1].start())
    if not ms:
        return None
    form, m = ms[0]
    r = dict(form=form, n=len(ms), d=int((m[2] or '0').replace(' ', '')), cmps=None, truth=None, h=m[1])
    if form == 'cmp':
        t = m[3]
        r['cmps'] = len(re.findall('<=|>=|==', t))
        ix = {x.group(0) for x in IDX.finditer(t)}
        e = IDX.sub('x', t).replace('&&', ' and ').replace('||', ' or ')
        if len(ix) == 1 and re.fullmatch(r'[x0-9()<>=! andor]*', e):
            try:
                f = eval('lambda x:' + e)  # the walk's own test, on one byte; only digits, x and operators reach here
                r['truth'] = [int(bool(f(x))) for x in range(256)]
            except Exception:
                pass
    else:
        tm = re.search(r'static const unsigned char %sst\[256\] = \{([0-9, ]*)\};' % re.escape(m[1]), src)
        if tm:
            v = [int(x) for x in tm[1].split(',') if x.strip()]
            if len(v) == 256:
                r['truth'] = [int(bool(x)) for x in v]
    return r


def band(c):
    """the written-compare band of a compare count"""
    if c is None:
        return '?'
    return str(c) if c <= 4 else '5-8' if c <= 8 else '9+'


def read_pop(path):
    """the population TSV: list of dicts (header row names the columns)"""
    L = [l.rstrip('\n').split('\t') for l in open(path, encoding='latin-1') if l.strip()]
    return [dict(zip(L[0], x)) for x in L[1:]]


def bench_rows(tree):
    """pcrec-bench's patterns, read-only (scripts/cls_identity.py's bench_root and reader): (name, bytes); [] if absent"""
    r = subprocess.run(['git', '-C', tree, 'rev-parse', '--path-format=absolute', '--git-common-dir'], capture_output=True, text=True)
    main = os.path.dirname(r.stdout.strip()) if r.returncode == 0 else tree
    root = os.path.join(os.path.dirname(main), 'pcrec-bench', 'bench')
    out = []
    if os.path.isdir(root):
        for d in sorted(os.listdir(root)):
            pd = os.path.join(root, d, 'patterns')
            if os.path.isdir(pd):
                for fn in sorted(os.listdir(pd)):
                    if fn.endswith('.rx'):
                        p = open(os.path.join(pd, fn), 'rb').read()
                        out.append(('%s/%s' % (d, fn[:-3]), p[:-1] if p.endswith(b'\n') else p))
    return root, out
