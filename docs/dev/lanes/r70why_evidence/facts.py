"""r70why facts: compile-time facts of every row (its pattern and its emitted N text), tested as separators of the gcc losers.
  python3 -I facts.py CNTDIR LOSERS [CELLS CNT]   CNTDIR: cnt.py's OUTDIR (ID/tn.c); LOSERS: comma list of row ids
Facts (no text is read for them): lookbehind in the pattern; landmark-set size (nonzero cells of tn_landmark_bytes);
the rewind DFA's cell count; the pattern's width bounds (python re's parser, where it parses); -i; utf8; no-captures.
For each fact (and simple thresholds): the confusion counts against LOSER (a row with >= 1 gcc LOSS cell)."""
import os, re, sys, csv, collections as C
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), 'r70_evidence/time'))
import r70t
try: import re._parser as SP
except ImportError: import sre_parse as SP
def table(s, name):
    m = re.search(r'%s\[(\d+)\] = \{(.*?)\};' % re.escape(name), s, re.S); return [int(x, 0) for x in re.findall(r'0x[0-9a-fA-F]+|\d+', m[2])] if m else None
def width(p):
    q = p.decode('latin-1')
    q = re.sub(r'\\p\{\w+\}', 'a', q); q = q.replace('(?:)', '')
    try: return SP.parse(q).getwidth()
    except Exception: return None
def facts(cdir):
    F = {}
    for u in r70t.rows(r70t.POPF):
        s = open(os.path.join(cdir, u['id'], 'tn.c'), encoding='latin-1').read(); p = r70t.un(u['pattern_esc'])
        lm = table(s, 'tn_landmark_bytes'); rw = table(s, 'tn_landmark_next_state'); w = width(p)
        F[u['id']] = dict(lookbehind=b'(?<=' in p or b'(?<!' in p, lmset=sum(1 for x in lm if x), rewind_cells=len(rw) if rw else 0,
                          wmin=w[0] if w else None, wmax=w[1] if w else None, icase=u['icase'] == '1', utf8=u['enc'] == 'utf8',
                          nocap=u['set'] == 'nocap', pat=u['pattern_esc'])
    return F
def conf(F, L, name, pred):
    tp = sum(1 for i in L if pred(F[i])); fp = sum(1 for i in F if i not in L and pred(F[i]))
    return '%-34s TP %2d FN %2d FP %3d TN %3d' % (name, tp, len(L) - tp, fp, len(F) - len(L) - fp)
if __name__ == '__main__':
    F = facts(sys.argv[1]); L = set(sys.argv[2].split(','))
    assert L <= set(F), L - set(F)
    print('rows %d losers %d' % (len(F), len(L)))
    tests = [('lookbehind', lambda f: f['lookbehind']), ('icase', lambda f: f['icase']), ('utf8', lambda f: f['utf8']), ('nocap', lambda f: f['nocap'])]
    for k in (1, 2, 4, 8, 16, 32, 64, 128): tests.append(('lmset >= %d' % k, lambda f, k=k: f['lmset'] >= k))
    for k in (1, 2, 3, 4, 6): tests.append(('wmax <= %d (width parsed)' % k, lambda f, k=k: f['wmax'] is not None and f['wmax'] <= k))
    for k in (1, 2, 3): tests.append(('wmin <= %d (width parsed)' % k, lambda f, k=k: f['wmin'] is not None and f['wmin'] <= k))
    tests.append(('lookbehind and wmax <= 3', lambda f: f['lookbehind'] and f['wmax'] is not None and f['wmax'] <= 3))
    tests.append(('lookbehind or wmax <= 3', lambda f: f['lookbehind'] or (f['wmax'] is not None and f['wmax'] <= 3)))
    tests.append(('width unparsed', lambda f: f['wmax'] is None))
    for n, p in tests: print(conf(F, L, n, p))
    print('losers:'); [print('  %s %s' % (i, {k: v for k, v in F[i].items()})) for i in sorted(L)]
