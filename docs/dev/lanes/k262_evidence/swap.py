#!/usr/bin/env python3
"""swap.py COUNT.so SCRATCH BASE NEW -- which lines cost it (D233): NEW's C with the body of its needed-run search
(`rx_reqrun__body` / its memchr loop) replaced by BASE's, all else kept. A third column equal to the first says the loss
is that function and nothing else. 64 K; -fprefilter-collapse."""
import ctypes as C, re, subprocess, sys, tempfile
P = b'the old man sat by the river and read a book of tales until the sun went down over the hills '
FN = re.compile(r'static[^\n;]*size_t rx_reqrun__body\(.*?\n}\n', re.S)
so, scratch, *bins = sys.argv[1:]
cnt = C.CDLL(so).count_call; cnt.restype = C.c_longlong
def cuts(r): return ((r + b' ') * 65536)[:65536]
prose = (P * 800)[:65536]
for p, t in [(r'(ab){300}', prose), (r'(a{10,20}){10,50}', prose), (r'(b)(a){200,}?b', prose),
             (r'[ac]{17}[bc]{17}(?<=(?<=ca{16})b{17}).', prose),
             (r'(a|bc|de)\d{3}-\d{4}', cuts(b'c000-000')), (r'(x)?(?>ab|aa){9,}?[cd]', cuts(b'a' * 17))]:
    d, src, out = tempfile.mkdtemp(dir=scratch), [], []
    for b in bins:
        src.append(subprocess.run([b, '-p', 'rx', '--features', 'all', '-fprefilter-collapse', '-o', '-', '--pattern', p],
                                  check=True, capture_output=True, text=True).stdout)
    f = [FN.search(s) for s in src]
    if all(f):
        src.append(src[1].replace(f[1].group(0), f[0].group(0)))
    for i, s in enumerate(src):
        c = '%s/%d.c' % (d, i)
        open(c, 'w').write(s)
        open(d + '/rx.h', 'w').write('')
        subprocess.run(['gcc', '-O2', '-w', '-shared', '-fPIC', '-o', c + '.so', c], check=True)
        rc, sp = C.c_int(), (C.c_ssize_t * 16)()
        out.append(cnt(C.cast(C.CDLL(c + '.so').rx_search, C.c_void_p), t, C.c_size_t(len(t)), sp, C.byref(rc)))
    print(p, *out, 'body swapped' if len(out) > 2 else 'NO BODY PAIR', sep='\t')
    if '-v' in sys.argv or len(out) < 3:
        print(f)
