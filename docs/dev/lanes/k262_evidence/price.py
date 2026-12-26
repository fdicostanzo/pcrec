#!/usr/bin/env python3
"""price.py COUNT.so SCRATCH BIN BIN.. -- instructions of one search call per compiler, for the patterns of PATS (or of a
file of `flags<TAB>pattern` lines given by --pats F), gcc -O2, byte encoding, on texts of 4 K and 64 K:
  lack     prose without a digit, a capital, a `q` or a `"`: the needed run is nowhere
  first    the same with the pattern's first byte once near the start (literal-headed patterns only)
  cuts     the needed run without its last position, over and over
  half     prose, and one cut of the run at the end
  held     prose, and the whole run at the end
  byte     prose, and the stamped needed byte at the end (where the run does not hold it)
--cut TEXT: one more column, the last compiler's C without its one line that holds TEXT (which line costs it, D233)
Every compiler must give the same answer (a give-up is printed as a negative code)."""
import ctypes as C, os, re, subprocess, sys, tempfile
PROSE = b'the old man sat by the river and read a book of tales until the sun went down over the hills '
PATS = [((), p) for p in [r'"(\w+)[a-z]{3}(?=([.!]))', r'Z(\w+)\s[A-Z]{3}(?=(\d))', r'Z(a|bc|de)+[a-z]{8}(?=([0-9]))',
                          r'[ac]{17}[bc]{17}(?<=(?<=ca{16})b{17}).']] + \
       [(('-fprefilter-collapse',), p) for p in
        [r'q(a|bc|de)[a-z]{8}', r'(a|bc|de)[a-z]{8}.q', r'(a|bc|de)[a-z]{8}', r'\b(\d{4})\b',
         r'[ac]{17}[bc]{17}(?<=(?<=ca{16})b{17}).', 'CLSPACK']]


def one_run(txt):
    """One string per shape that fills the stamped run, or the needed byte."""
    run = re.search(r'#define RX_REQ_RUN +"([^"]+)"', txt).group(1)
    if run == 'none':
        m = re.search(r'#define RX_REQ_BYTE +"(\d+)"', txt)
        return bytes([int(m.group(1))]) if m else b''
    out = b''
    for grp, x in re.findall(r'\[([^]]*)\]|([0-9a-f]{2})', run.split('@')[0].split('/')[0]):
        out += bytes([int(x or grp[:2], 16)])
    return out


def main():
    so, scratch, bins = sys.argv[1], sys.argv[2], sys.argv[3:]
    pats = PATS
    if '--pats' in bins:
        i = bins.index('--pats')
        pats = [(tuple(l.split('\t')[0].split()), l.rstrip('\n').split('\t')[1]) for l in open(bins[i + 1])]
        del bins[i:i + 2]
    cut = None
    if '--cut' in bins:
        i = bins.index('--cut')
        cut = bins[i + 1]
        del bins[i:i + 2]
        bins.append(bins[-1])
    cnt = C.CDLL(so).count_call
    cnt.restype = C.c_longlong
    cnt.argtypes = [C.c_void_p, C.c_char_p, C.c_size_t, C.c_void_p, C.POINTER(C.c_int)]
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    for fl, p in pats:
        if p == 'CLSPACK':
            p = open(root + '/tests/base/clspack_atoms.rxt', encoding='latin1').read().split('\npattern (\\b[aeiou]', 1)[1].split('\n')[0]; p = '(\\b[aeiou]' + p
        d, fs, why, run = tempfile.mkdtemp(dir=scratch), [], [], b''
        for i, b in enumerate(bins):
            os.mkdir('%s/%d' % (d, i))
            c = '%s/%d/o.c' % (d, i)
            subprocess.run([b, '-p', 'rx', '--features', 'all', *fl, '-o', c, '--pattern', p], check=True)
            t = open(c).read() + open(c[:-2] + '.h').read()
            if cut and i == len(bins) - 1:
                ls = open(c).read().split('\n')
                hit = [k for k, l in enumerate(ls) if cut in l]
                if len(hit) == 1:
                    ls[hit[0]] = ''
                    open(c, 'w').write('\n'.join(ls))
                else:
                    why.append('CUT HITS %d LINES' % len(hit))
            why.append(re.search(r'REQ_WHY "([^"]+)', t).group(1))
            run = one_run(t)
            nb = re.search(r'#define RX_REQ_BYTE +"(\d+)"', t)
            nb = bytes([int(nb.group(1))]) if nb else b''
            nc = int(t.split('#define RX_NCAPS', 1)[1].split()[0].strip('()'))
            subprocess.run(['gcc', '-O2', '-w', '-shared', '-fPIC', '-o', c + '.so', c], check=True)
            fs.append(C.CDLL(c + '.so').rx_search)
        print('%s %s   [%s]' % (p, ' '.join(fl), ' / '.join(why)))
        head = p[:1].encode() if p[:1] in 'qZ"' else b''
        for size in (4096, 65536):
            prose = (PROSE * (size // len(PROSE) + 1))[:size]
            texts = [('lack', prose), ('cuts', ((run[:-1] + b' ') * size)[:size]),
                     ('half', prose[:-len(run)] + run[:-1] + b' '), ('held', prose[:-len(run)] + run)]
            if nb and nb not in run:
                texts.append(('byte', prose[:-3] + b' ' + nb + b' '))
            if head:
                texts.insert(1, ('first', b'the ' + head + prose[5:]))
            for name, t in texts:
                sp, got, ans = (C.c_ssize_t * (2 * nc + 8))(), [], []
                for f in fs:
                    rc = C.c_int()
                    got.append(cnt(C.cast(f, C.c_void_p), t, len(t), sp, C.byref(rc)))
                    ans.append(rc.value)
                print('  %3dK %-6s' % (size >> 10, name), ' '.join('%11s' % format(g, ',') for g in got),
                      ' x%.2f' % (got[-1] / got[0]), 'answer', ans[0] if len(set(ans)) == 1 else ans)


main()
