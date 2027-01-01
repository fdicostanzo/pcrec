"""onewabfix: whole-compile instructions (perf stat, user) of a line of steps entered at every place, F1 of review r445.
cost.py NAME=PCREC ..    the pattern is the review's ident_c3.py; k two-byte alternatives widen the class count."""
import os, subprocess, sys, tempfile
B = [a.split('=', 1) for a in sys.argv[1:]]
X = ['\\x%02x' % b for b in range(0x80, 0x100)]


def alts(k):
    return '(?:' + '|'.join(X[i] + X[(i * 7 + 1) % k] for i in range(k)) + ')?' if k else ''


print('%4s %5s' % ('k', 'N'), *['%12s' % n for n, _ in B], '(millions of instructions; exit code where it is not 0)  same artifact')
for k in (0, 30, 120):
    for n in (120, 240, 480, 960, 1920):
        row, arts = [], set()
        for _, p in B:
            with tempfile.TemporaryDirectory(dir=os.environ['TMPDIR']) as d:
                r = subprocess.run(['perf', 'stat', '-x,', '-e', 'instructions:u', '-o', d + '/perf', p, '--features', 'all', '-p', 'rx', '--engine=dfa',
                                    '-o', '-', '--pattern', '^(?:(a{%d})|[^\\n]{%d})(b*)%s-' % (n, n, alts(k))], capture_output=True, timeout=120)
                with open(d + '/perf') as f:
                    ins = [x for x in f if 'instructions' in x][0].split(',')[0]
            arts.add((r.returncode, r.stdout, r.stderr))
            row.append('%.0f%s' % (int(ins) / 1e6, ' (%d)' % r.returncode if r.returncode else ''))
        print('%4d %5d' % (k, n), *['%12s' % x for x in row], ' ', len(arts) == 1, flush=True)
