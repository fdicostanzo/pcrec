"""own_cost.py PCREC WORKDIR -- pcrec's own user instructions and peak memory, and gcc -O2's, for the largest finishes: --engine=dfa beside the
default and --no-captures; and the growth with the number of fields."""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../../../../tests/captures')
import finish_big
PCREC, S = sys.argv[1], sys.argv[2]
def cost(a):
    m = S + '/own.mem'
    r = subprocess.run(['perf', 'stat', '-x', ',', '-e', 'instructions:u', '/usr/bin/time', '-q', '-o', m, '-f', '%M', *a], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    err = r.stderr.decode(errors='replace').split('\n')
    n = [l for l in err if 'instructions' in l]
    return int(n[0].split(',')[0]) / 1e6, int(open(m).read().split()[-1]) / 1024, r.returncode, err[0]
def K(k, r): return b'^(?:' + b''.join(b'(.*)' + bytes([c]) for c in (b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOP')[:k]) + b'){%d}' % r
rows = [(n, (b'(?m)' if 'm' in f else b'') + p) for n, f, p, *_ in finish_big.rows() if n in ('log-dots', 'nginx-error', 'userpass', 'uri-rfc3986', 'words-16', 'dots-any-8')]
rows += [('fields-%d' % k, b'^' + b','.join([b'(.*)'] * k) + b'$') for k in (8, 16, 32, 64, 128)]
rows += [('words-%d' % k, b'^' + b'\\W'.join([b'(.+)'] * k) + b'$') for k in (4, 8, 12, 16, 20)]
rows += [('K(%d,%d)' % x, K(*x)) for x in ((8, 32), (38, 6), (8, 128), (8, 256))]   # review r416's dearest: `^(?:(.*)a(.*)b..){r}`, k letters
print('pattern', 'arm', 'pcrec M instr', 'pcrec peak MB', 'gcc M instr', 'gcc peak MB', 'C bytes', 'note', sep='\t')
for n, p in rows:
    for arm, o in (('today', []), ('dfa', ['--engine=dfa']), ('no-captures', ['--no-captures'])):
        c = S + '/own.c'
        i, m, rc, err = cost([PCREC, '--features', 'all', '-p', 'rx', '-o', c, *o, '--pattern', p])
        if rc: print(n, arm, '%.1f' % i, '%.1f' % m, '-', '-', '-', err[:110], sep='\t'); continue
        gi, gm, grc, _ = cost(['timeout', '300', 'gcc', '-O2', '-w', '-c', c, '-o', S + '/own.o'])
        print(n, arm, '%.1f' % i, '%.1f' % m, '%.0f' % gi, '%.0f' % gm, os.path.getsize(c), '' if not grc else 'gcc rc %d' % grc, sep='\t')
