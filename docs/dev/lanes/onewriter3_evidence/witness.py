"""onewriter3 (G2): new witnesses for the suites whose pattern was "too large" only with today's text. Each is asked of both texts, with the size the limit saw.   witness.py TRACE_PCREC [COMPOUND_DRIVE]
TRACE_PCREC: the trial's sources built by run_fallback_table.sh's build_ref line `trplain`"""
import os, re, subprocess, sys
T = sys.argv[1]; ENV = {k: v for k, v in os.environ.items() if not k.startswith('OW_')}
def ask(p, o, form):
    r = subprocess.run([T, '-p', 'rx', '--features', 'all', *o, '-o', '-', '--pattern', p], capture_output=True, text=True, encoding='latin-1', env=dict(ENV, OW_FORM=form) if form else ENV, timeout=300)
    s = dict(re.findall(r'^#define RX_(\w+) +(.*)$', r.stdout, re.M)); rungs = [x.split('\t')[2] for x in r.stderr.split('\n') if x.startswith('CANDTRACE\tfallback\t')]
    return 'rc %d %s %s [%s] %s' % (r.returncode, s.get('ENGINE_SEL', ''), s.get('VM_PREFILTER_LANG_WHY', ''), ' > '.join(rungs), r.stderr.split('pcrec: ')[-1].strip()[-150:] if r.returncode else 'C %d B' % len(r.stdout))
U = ('-e', 'utf8', '-fprefilter'); G = lambda n: '^(.+)' + r'\W(.+)' * (n - 1) + '$'
P = [(r'^(\p{Xwd}{1,%d})?$' % n, U) for n in (3, 12)] + [(r'(?:^|\s)(\p{L}{2,%d})\d\p{L}+' % n, U[:2]) for n in (5, 12)] + [(G(n), ('--engine=dfa',)) for n in (20, 21, 22, 23)]
for p, o in P: print(p if len(p) < 60 else p[:20] + '.. %d groups' % p.count('('), ' '.join(o)); print('   today:', ask(p, o, '')); print('   new:  ', ask(p, o, 'S'), flush=True)
# tests/compound's own driver, linked with the trial's library: `walk-faults`, whose second pattern has to have a part over the limit of emitted code
if len(sys.argv) > 2:
    for n in (10, 11, 12):
        for form in ('', 'S'):
            r = subprocess.run([sys.argv[2], 'walk-faults', '^abc|x+$', '^abc|(?:a|b)*a(?:a|b){%d}$' % n, r'^#|(?!https?:)[\w:/.]{1,200}$'], capture_output=True, text=True, env=dict(ENV, OW_FORM=form) if form else ENV)
            print('walk-faults {%d}, %s: rc %d; %s' % (n, 'new' if form else 'today', r.returncode, '; '.join(l for l in r.stdout.split('\n') if 'a part over' in l)))
