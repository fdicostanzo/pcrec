"""r68design prototype (THROWAWAY, design evidence only): where D-hors (B-hors, the hop by a shift table) fires today.

Over the byte corpus (every `pattern` row of tests/**/*.rxt whose encoding is byte, `--list-source`), each pattern is
compiled twice by the worktree's pcrec, `-p rx --features all` (emit_sweep's c-default argv) and the same with
`--no-captures`. A B-hors site is a file-scope `<H>sh[256]` table and its loop
  unsigned char <H>b = <H>s[<H>c + D]; if (!(STOP)) { <H>c += <H>sh[<H>b]; continue; }
Per site: k = the window length (max of sh), the stop's written compares, the stop mass and E[sh] under the default
analysis's byte-rate (`pcrec --list-analysis default --view=decoded`), and E[sh] under a flat rate (1/256 each).

python3 -I hors_census.py PCREC PATS.tsv RATE.txt OUTDIR   ->  OUTDIR/hors_sites.tsv, a summary on stdout
"""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

PCREC, PATS, RATE, OUT = sys.argv[1:5]
rate = [int(x.split()[1]) for x in open(RATE)]
TOT = sum(rate)


def unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'\\': '\\', 't': '\t', 'n': '\n', 'r': '\r'}.get(s[i + 1], '\\' + s[i + 1])); i += 2
        else:
            out.append(s[i]); i += 1
    return ''.join(out)


SH = re.compile(r'static const unsigned char (\w+)sh\[256\] = \{ ([0-9, ]+) \};')
LOOP = re.compile(r'unsigned char (\w+)b = \1s\[\1c(?: \+ (\d+))?\]; if \(!\((.*?)\)\) \{ \1c \+= \1sh\[\1b\]; continue; \}')


def stop_truth(expr, h):
    e = expr.replace(h + 'b', 'B').replace('&&', ' and ').replace('||', ' or ')
    if not re.fullmatch(r'[\sB0-9()<>=andor]*', e): return None
    return [bool(eval(e, {}, {'B': b})) for b in range(256)]


def one(row):
    pat, flags = row
    p = unesc(pat)
    if flags and re.fullmatch(r'[imsx]+', flags): p = '(?%s)%s' % (flags, p)
    elif flags: return []
    res = []
    for arm, extra in (('cap', []), ('nocap', ['--no-captures'])):
        o = os.path.join(OUT, 'tmp_%d_%s.c' % (abs(hash((pat, flags))) % 10**12, arm))
        r = subprocess.run([PCREC, '-p', 'rx', '--features', 'all', *extra, '-o', o, '--pattern', p],
                           capture_output=True, timeout=60)
        if r.returncode != 0 or not os.path.exists(o): continue
        src = open(o, encoding='latin-1').read()
        os.unlink(o)
        tabs = {m[1]: [int(x) for x in m[2].split(',')] for m in SH.finditer(src)}
        for m in LOOP.finditer(src):
            h, d, expr = m[1], int(m[2] or 0), m[3]
            sh = tabs.get(h)
            if not sh: continue
            t = stop_truth(expr, h)
            cmps = len(re.findall(r'<=|>=|==', expr))
            k = max(sh)
            esh = sum(rate[b] * sh[b] for b in range(256)) / TOT
            eflat = sum(sh) / 256
            mass = sum(rate[b] for b in range(256) if t and t[b]) / TOT if t else -1
            p1 = sum(rate[b] for b in range(256) if sh[b] == 1) / TOT
            res.append((arm, p.encode('unicode_escape').decode(), d, k, cmps, '%.4f' % mass, '%.3f' % esh, '%.3f' % eflat,
                        '%.3f' % p1, len(src)))
    return res


rows = [tuple((l.rstrip('\n').split('\t') + [''])[:2]) for l in open(PATS)]
os.makedirs(OUT, exist_ok=True)
with ThreadPoolExecutor(8) as ex:
    allr = [x for r in ex.map(one, rows) for x in r]
with open(os.path.join(OUT, 'hors_sites.tsv'), 'w') as f:
    f.write('arm\tpattern\td\tk\tstop_cmps\tstop_mass\tEsh_rate\tEsh_flat\tP_sh1\tbytes\n')
    for r in sorted(allr, key=lambda r: (r[0], float(r[6]))):
        f.write('\t'.join(map(str, r)) + '\n')
print('patterns', len(rows), 'B-hors sites', len(allr), 'distinct patterns', len({r[1] for r in allr}))
