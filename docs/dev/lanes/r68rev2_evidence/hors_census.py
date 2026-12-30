"""r68rev2 (design evidence, COUNTS only): every D-hors (B-hors) site of the byte corpus, with rev 2's measure.

Rev 1's census (r68design_evidence/hors_census.py) re-run in full with esh.py's reader: each pattern of PATS.tsv
(make_pats.py) compiled `-p rx --features all` and the same with `--no-captures`; per site k, the stop's written
compares, m(STOP), M (the window's match mass under the default rate), E_rate and E_fail under each shipped analysis
(default, log, weblog) and the flat NONE row.

python3 -I hors_census.py PCREC PATS.tsv OUTDIR -> OUTDIR/hors_sites.tsv, OUTDIR/hors_movers.txt (movers by v, analysis)
"""
import os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esh

PCREC, PATS, OUT = sys.argv[1:4]
RATES = {a: esh.rate(PCREC, a) for a in esh.ANALYSES}
RATES['flat'] = [1] * 256
CANDS = (1.4, 2.0, 3.0)
TMP = os.environ.get('TMPDIR') or None


def unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'\\': '\\', 't': '\t', 'n': '\n', 'r': '\r'}.get(s[i + 1], '\\' + s[i + 1])); i += 2
        else:
            out.append(s[i]); i += 1
    return ''.join(out)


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
        if ss is None:
            res.append((arm, p.encode('unicode_escape').decode('latin-1'), 'UNPARSED')); continue
        for s in ss:
            f = {a: s.facts(r) for a, r in RATES.items()}
            res.append((arm, p.encode('unicode_escape').decode('latin-1'), s.d, s.k, len(s.tests),
                        '%.4f' % f['default']['m_stop'], '%.4f' % f['default']['M'],
                        *['%.3f\t%.3f' % (f[a]['e_rate'], f[a]['e_fail']) for a in RATES]))
    return res


rows = [tuple((l.rstrip('\n').split('\t') + [''])[:2]) for l in open(PATS, encoding='latin-1')]
with ThreadPoolExecutor(8) as ex:
    allr = [x for r in ex.map(one, rows) for x in r]
bad = [r for r in allr if r[2] == 'UNPARSED']
good = [r for r in allr if r[2] != 'UNPARSED']
with open(os.path.join(OUT, 'hors_sites.tsv'), 'w') as f:
    f.write('arm\tpattern\td\tk\ttests\tm_stop\tM\t' + '\t'.join('Erate_%s\tEfail_%s' % (a, a) for a in RATES) + '\n')
    for r in sorted(good, key=lambda r: (r[0], float(r[7].split('\t')[1]))):
        f.write('\t'.join(map(str, r)) + '\n')
    for r in bad: f.write('\t'.join(r) + '\n')
with open(os.path.join(OUT, 'hors_movers.txt'), 'w') as f:
    for a in RATES:
        i = 7 + list(RATES).index(a)
        for v in CANDS:
            mv = [r for r in good if float(r[i].split('\t')[1]) < v]
            f.write('%s v=%.1f movers %d (%d nocap): %s\n' % (a, v, len(mv), sum(r[0] == 'nocap' for r in mv),
                    ' '.join(sorted({r[1] for r in mv}))))
print('patterns', len(rows), 'D-hors sites', len(allr), 'unparsed', len(bad), 'distinct patterns', len({r[1] for r in allr}))
