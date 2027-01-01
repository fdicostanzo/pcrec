"""onewriter: patterns that grow, today's text against the shared writer's (OW_FORM=S): the C's bytes, refused or not, gcc -O2 seconds of processor time (the box is shared).   limits.py PCREC_TRIAL SCRATCH"""
import sys, os, subprocess, random, resource
P, S = sys.argv[1:3]; R = random.Random(1)
def words(n): return '|'.join(sorted({''.join(R.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(R.randrange(4, 9))) for _ in range(n)}))
F = [('^\\w{1,%d}$', (500, 1000, 1200, 1400, 2000)), ('^(?:[a-f]\\d){%d}$', (250, 500, 1000, 1500, 2000)), ('\\G(?:[a-f]\\d){%d}', (500, 1500)), ('(?m)^(?:[a-f]\\d){%d}$', (500, 1500)),
     ('^(?:[a-f]\\d?){%d}$', (300, 900, 1300)), ('^(?:[a-f]+\\d){%d}$', (300, 900, 1300)), ('^(?:(?:a|b)c?){1,%d}', (400, 1200)), ('^[ab]*a[ab]{%d}$', (6, 8)), ('^(?:[^,\\n]*,){%d}', (200, 800, 1200)),
     ('^(?:\\w+ ){%d}\\w+$', (200, 800, 1200)), ('(?m)^(?:[^\\x00-\\x7f]|\\d){1,%d}$', (300, 900)), ('^(?:%s)$', (50, 200, 300))]
tot = {}
for f, ns in F:
    for n in ns:
        p = f % (words(n) if '%s' in f else n); out = []
        for form in ('', 'S'):
            e = {k: v for k, v in os.environ.items() if k != 'OW_FORM'}
            if form: e['OW_FORM'] = form
            r = subprocess.run([P, '-p', 'rx', '--features', 'all', '-o', '-', '--pattern', p], capture_output=True, env=e)
            if r.returncode: out.append('%s REFUSED %s' % (form or 't', r.stderr.decode().replace('\n', ' ')[:110])); continue
            if b'rx_dead' not in r.stdout: out.append((form or 't') + ' another scan'); continue
            u = lambda: resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime; z = u(); q = subprocess.run(['timeout', '100', 'gcc', '-O2', '-w', '-x', 'c', '-c', '-', '-o', S + '/z.o'], input=r.stdout); z = u() - z
            out.append('%s %7d B %5.1f s%s' % (form or 't', len(r.stdout), z, '' if q.returncode == 0 else ' (cut off)'))
        print('%-34.34s %5d  %s' % (f, n, ' | '.join(out)), flush=True)
