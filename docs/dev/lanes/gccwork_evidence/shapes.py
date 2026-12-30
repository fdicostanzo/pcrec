"""shapes.py [OUTDIR] -- gcc's work on ONE function of n states written as jumps, by the shape of the jumps (docs/dev/lanes/gccwork_report.md, Cause).
Every state is what src/gen/emit_finish.c writes: the end test, one byte test (a switch where it has more than two ways), `at++`, a jump.
Prints user instructions (M) of `CC FLAGS -c`; for gcc also what the first value-numbering pass says of itself: block visits a block and the most
times one block was visited (-fdump-tree-fre1-stats). 60 s and 4 GB a compile (scripts/watchdog); 3 at a time."""
import os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..')
OUT = tempfile.mkdtemp(dir=sys.argv[1] if len(sys.argv) > 1 else None)

def rnd(n, i): return random.Random(n * 10007 + i).randrange(n)
SHAPES = {   # name: the states that state i of n jumps to
    'chain': lambda n, i: [i + 1],
    'ladder (i+1, i+2)': lambda n, i: [i + 1, i + 2],
    'tree (2i+1, 2i+2)': lambda n, i: [2 * i + 1, 2 * i + 2],
    'self loops (i, i+1)': lambda n, i: [i, i + 1],
    'back to the first (0, i+1)': lambda n, i: [0, i + 1],
    'back by one (i-1, i+1)': lambda n, i: [max(i - 1, 0), i + 1],
    'knots of 8 in a row': lambda n, i: [i // 8 * 8 + 2 * (i % 8) % 8, i // 8 * 8 + (2 * (i % 8) + 1) % 8 if i % 8 < 7 else i + 1],
    'knots of 64 in a row': lambda n, i: [i // 64 * 64 + 2 * (i % 64) % 64, i // 64 * 64 + (2 * (i % 64) + 1) % 64 if i % 64 < 63 else i + 1],
    'one knot (2i, 2i+1 mod n)': lambda n, i: [2 * i % n, (2 * i + 1) % n],
    'one knot, 4 ways': lambda n, i: [(4 * i + k) % n for k in range(4)],
    'one knot, 8 ways': lambda n, i: [(8 * i + k) % n for k in range(8)],
    'random, 2 ways': lambda n, i: [i + 1, rnd(n, i)],
}

def source(shape, n):
    b = []
    for i in range(n):
        to = ['s%d' % t if t < n else 'out' for t in SHAPES[shape](n, i)]
        b.append('s%d:\n    if (at == end) goto lost;' % i)
        if len(to) == 1: b.append("    if (s[at] != 'a') goto lost;\n    at++;\n    goto %s;" % to[0])
        elif len(to) == 2: b.append('    if (s[at] <= 97) {\n        at++;\n        goto %s;\n    }\n    at++;\n    goto %s;' % tuple(to))
        else: b.append('    switch (cls[s[at++]]) {\n' + ''.join('    case %d: goto %s;\n' % x for x in enumerate(to[1:])) + '    default: goto %s;\n    }' % to[0])
    return ('extern const unsigned char cls[256];\nvoid walk(const unsigned char *s, long at, long end, long *m)\n{\n    goto s0;\n'
            + '\n'.join(b) + '\nout:\n    m[0] = at;\n    return;\nlost:\n    __builtin_trap();\n}\n')

def work(src, cc, *flags):
    fd, o = tempfile.mkstemp(dir=OUT); os.close(fd)
    r = subprocess.run(['nice', W + '/scripts/watchdog', '-s', '60', '-m', '4g', '-S', 'gccwork', '--', 'perf', 'stat', '-x,', '-o', o + '.p', '-e', 'instructions:u',
                        cc, *flags, '-w', '-c', src, '-o', o], capture_output=True, text=True)
    if r.returncode: return None
    return int(re.search(r'^(\d+),', open(o + '.p').read(), re.M)[1]) // 10**6

def visits(src):
    fd, o = tempfile.mkstemp(dir=OUT); os.close(fd)
    subprocess.run(['nice', 'gcc', '-O2', '-w', '-c', src, '-o', o, '-fdump-tree-fre1-stats=' + o + '.f'], timeout=60)
    m = re.search(r'visited (\d+) blocks in total.*?iterating ([\d.]+) times.*?max\. (\d+) times', open(o + '.f').read())
    return m[2], m[3]

def one(job):
    shape, n = job
    src = '%s/%s_%d.c' % (OUT, re.sub(r'\W+', '_', shape), n)
    open(src, 'w').write(source(shape, n))
    g = work(src, 'gcc', '-O2')
    return shape, n, g, work(src, 'gcc', '-O1'), work(src, 'clang', '-O2'), *(visits(src) if g else ('-', '-'))

if __name__ == '__main__':
    print('shape', 'states', 'gcc -O2 M', 'gcc -O1 M', 'clang -O2 M', 'visits a block', 'most', sep='\t')
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, [(s, n) for s in SHAPES for n in (128, 256, 512, 1024)]):
            print(*r, sep='\t'); sys.stdout.flush()
