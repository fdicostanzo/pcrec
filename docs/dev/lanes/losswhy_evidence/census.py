"""losswhy: how many corpus patterns emit each losing shape, by compiling them.  census.py OUT.tsv
Compiles: D the default, N --no-captures, L the free-search lever (fixed places), G --engine=dfa (moving groups)."""
import sys, os, re, collections, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../caprepb_evidence')
import sweep
FORMS = {'D': ([], 'pcrec'), 'N': (['--no-captures'], 'pcrec'), 'L': (['--harness=vm-free-search'], 'pcrec-harness'), 'G': (['--engine=dfa'], 'pcrec')}
def shapes(t):
    s = set()
    if 'lmwalk_reach' in t: s.add('landmark walk')
    if 'lmwalk_read' in t: s.add('landmark walk with the read count')
    if re.search(r'while \(landmark_position < subject_length && !rx_landmark_bytes\[', t): s.add('landmark walk, landmark by table')
    if re.search(r'rx_mf\d+_wa \+= ', t): s.add('two memchr cursors')
    if re.search(r'_c \+= rx_mf\d+_sh\[', t): s.add('window search, hop by a table')
    if re.search(r'scan_position = landmark_position - \d+;\n            \}\n            if \(subject_length - scan_position < \d+ULL\) return 0;', t): s.add('length test at every start-state byte')
    if re.search(r'goto \*rx_targets_', t) or 'rx_targets_0[' in t: s.add('attempt walker, a block a state')
    if re.search(r'\*\(unsigned __PTRDIFF_TYPE__ \*\)&capture_spans\[0\]\[1\]', t): s.add('start and end stored apart')
    return s
def packed(t):
    """does gcc -O2 start more than half of the walker's state blocks (each begins with endbr64) off a 64-byte line?"""
    import tempfile
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(sys.argv[1]))) as d:
        subprocess.run(['nice', 'gcc', '-O2', '-w', '-c', '-o', d + '/o', '-x', 'c', '-'], input=t.encode('latin-1'), check=True)
        o = subprocess.run(['objdump', '-d', '--no-show-raw-insn', d + '/o'], capture_output=True, text=True).stdout
    best = max(re.split(r'\n\n', o), key=lambda f: len(re.findall(r'jmp +\*', f))); al = [int(x, 16) for x in re.findall(r'^ *([0-9a-f]+):\tendbr64', best, re.M)][1:]
    return bool(al) and sum(a % 64 != 0 for a in al) * 2 > len(al)
def one(k):
    r = {}
    for f, (o, exe) in FORMS.items():
        t = sweep.run(H + '/../../../../build/' + exe, k, o)
        if t is None: r[f] = None; continue
        r[f] = shapes(t) | {'engine ' + sweep.st(t, 'ENGINE'), 'search ' + sweep.st(t, 'VM_SEARCH')}
        if f in 'NG' and 'attempt walker, a block a state' in r[f] and hash(k[1]) % 4 == 0: r[f].add('sampled'); packed(t) and r[f].add('sampled, blocks packed')
    return r
def main():
    pop = sweep.population(); C = collections.Counter(); T = collections.Counter()
    with ThreadPoolExecutor(5) as P, open(sys.argv[1], 'w') as w:
        for k, r in zip(pop, P.map(one, pop)):
            for f, s in r.items():
                if s is None: continue
                T[f] += 1
                for x in s: C[x, f] += 1
            w.write('%s\t%r\t%s\n' % (k[0], k[1], '\t'.join('%s:%s' % (f, 'refused' if s is None else ','.join(sorted(s))) for f, s in r.items())))
    print('patterns %d; compiled ' % len(pop) + ' '.join('%s %d' % x for x in T.items()))
    for x in sorted({a for a, _ in C}): print('%-42s' % x, ' '.join('%s %5d' % (f, C[x, f]) for f in FORMS))
if __name__ == '__main__': main()
