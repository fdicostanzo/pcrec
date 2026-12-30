"""jitsteps: for how many corpus patterns each fact behind a combined step holds.   census.py OUT.tsv
G = --engine=dfa where the groups move (the artifact has the group walk); D = the default artifact. The machines are tagdesign_evidence/tagmodel.py's."""
import sys, os, re, collections, signal
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H, H + '/../caprepb_evidence', H + '/../tagdesign_evidence']
import sweep, tagmodel as M
BIG = 400
class Slow(Exception): pass
def alarm(*_): raise Slow()
def loops(t):
    """the machine that jumps by a table for each byte: has it a state that steps to itself? (a class of bytes; the widest, in bytes)"""
    if 'rx_targets_' not in t: return None
    c = [int(z) for z in re.findall(r'\d+', re.search(r'rx_byte_class\[256\] = \{(.*?)\}', t, re.S)[1])]; w = collections.Counter(c); best = 0
    for i, row in re.findall(r'rx_targets_(\d+)\[\d+\] = \{(.*?)\};', t, re.S): best = max(best, sum(w[j] for j, x in enumerate(row.split(',')) if x.strip() == '&&rx_s' + i))
    return best
def machine(p, flags, utf8, tagged, anch):
    N = M.NFA; M.NFA = lambda a, b, anchored=True: N(a, b, anchored=anch); signal.signal(signal.SIGALRM, alarm); signal.alarm(20)
    try: return M.Mach(p, flags, utf8, tagged=tagged, retry=False)
    except (M.No, M.tdfa.TooBig, Slow): return 'big'
    except (M.tdfa.Unsupported, RecursionError): return 'model'
    except Exception as e: return 'model'
    finally: signal.alarm(0); M.NFA = N
def saves(m):        # must a value be kept while the walk goes on past an end? (a state that may end here and steps on to one that may not)
    s = 0
    for i in range(m.n):
        for c, v in m.fin[i].items():
            if c in ('eof', 'nl') or not m.tr[i][c]: continue
            j = m.tr[i][c][0]
            if not (len(m.fin[j]) >= m.K + 1): s = 1
    return s
def one(k):
    r = {}; t = sweep.run(W + '/build/pcrec', k, []); f = []
    if t is not None:
        f.append('D ' + sweep.st(t, 'ENGINE')); z = loops(t)
        if z is not None: f.append('D table jump a byte'); z > 1 and f.append('D table jump a byte, a loop over 2 bytes or more'); z >= 10 and f.append('D table jump a byte, a loop over 10 bytes or more')
    t = sweep.run(W + '/build/pcrec', k, ['--engine=dfa'])
    if t is None or 'rx__groups(' not in t: return k, f
    f.append('G'); st = sweep.st(t, 'DFA_START'); sc = sweep.st(t, 'DFA_SCAN'); f.append('G start: ' + st); f.append('G scan: ' + sc); z = loops(t)
    if z is not None: f.append('G table jump a byte'); z > 1 and f.append('G table jump a byte, a loop over 2 bytes or more'); z >= 10 and f.append('G table jump a byte, a loop over 10 bytes or more')
    a = 'u' in k[0]; fl = 'i' if 'i' in k[0] else ''
    if 'p' in k[0]: f.append('G model: left out'); return k, f
    m = machine(k[1], fl, a, True, True)
    if isinstance(m, str): f.append('G model: left out' if m == 'model' else 'G groups in the forward walk: over the limit'); return k, f
    f.append('G modelled'); u0 = machine(k[1], fl, a, False, True)
    if not isinstance(u0, str): f.append('G groups in the forward walk: states ' + ('the same' if m.n <= u0.n else 'up to 2 times' if m.n <= 2 * u0.n else 'over 2 times'))
    f.append('G groups in the forward walk: ' + ('a saved copy needed at an end that may not be the last' if saves(m) else 'no saved copy'))
    if st == 'reverse-pass':
        f.append('G back')
        for tag, w in ((False, 'start'), (True, 'start and groups')):
            x = machine(k[1], fl, a, tag, False); f.append('G back, %s in one forward walk: %s' % (w, 'over %d states' % BIG if x == 'big' or x != 'model' and x.n > BIG else 'left out' if x == 'model' else 'yes'))
    return k, f
def main():
    pop = sweep.population(); C = collections.Counter()
    with ProcessPoolExecutor(5) as P, open(sys.argv[1], 'w') as w:
        for k, f in P.map(one, pop, chunksize=16): C.update(f); w.write('%s\t%r\t%s\n' % (*k, '; '.join(f)))
    print('patterns', len(pop)); [print('%-90s %5d' % x) for x in sorted(C.items())]
if __name__ == '__main__': main()
