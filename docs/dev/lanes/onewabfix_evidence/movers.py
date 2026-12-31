"""onewabfix: two compilers over files of patterns (a JSON string a line), whole artifact, message and exit code; then the second one's
harness binary with --harness=state-records: the same artifact, no record refused, as many states checked as written.
movers.py BASE_BUILD NEW_BUILD JOBS FILE:N ..      N patterns of each file (0: all). The files: kit.py `gen 2 40000` and `corpus`,
ident_tgen.py, ident_edge.py of docs/dev/reviews/2026-12-31-r445-onewab-code/."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
BASE, NEW, JOBS = sys.argv[1], sys.argv[2], int(sys.argv[3])
SETS = {'corpus': ['--engine=dfa', '--engine=dfa --tune=-2', '', '--tune=-2', '--engine=dfa -e utf8 --ucp'], 'gen2': ['--engine=dfa', '--engine=dfa -e utf8 -i', '--engine=dfa --tune=-2']}


def run(exe, flags, p, *more):
    try:
        r = subprocess.run([exe, *more, '--features', 'all', '-p', 'rx', '-o', '-', *flags, '--pattern', p], capture_output=True, timeout=120)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return 'timeout', b'', b''


def one(a):
    p, flags = a
    x, y, h = run(BASE + '/pcrec', flags, p), run(NEW + '/pcrec', flags, p), run(NEW + '/pcrec-harness', flags, p, '--harness=state-records')
    n = [(int(s), int(c)) for s, c in re.findall(rb'STATERECORDS \S+ states=(\d+) checked=(\d+)\n', h[2])]
    bad = h[:2] != y[:2] or re.sub(rb'STATERECORDS [^\n]*\n', b'', h[2]) != y[2] or any(c < s for s, c in n) or (b'__groups(const' in y[1] and not n)
    return p, x != y, 'timeout' in (x[0], y[0], h[0]), b'__groups(const' in y[1], y[0] != 0, bad, sum(c for _, c in n)


rc = 0
with ThreadPoolExecutor(JOBS) as X:
    for f in sys.argv[4:]:
        f, n = f.rsplit(':', 1)
        with open(f) as h:
            ps = [json.loads(x) for x in h][:int(n) or None]
        name = f.rsplit('/', 1)[-1].split('.')[0]
        for flags in SETS.get(name, ['--engine=dfa']):
            r = list(X.map(one, [(p, flags.split()) for p in ps]))
            moved, bad = [x[0] for x in r if x[1]], [x[0] for x in r if x[5]]
            print('%-7s %-26s patterns %5d refused %5d timeouts %d with a group step %5d MOVERS %d; lever: %d states checked, wrong or refused %d'
                  % (name, flags or 'default', len(r), sum(x[4] for x in r), sum(x[2] for x in r), sum(x[3] for x in r), len(moved), sum(x[6] for x in r), len(bad)),
                  moved[:3], bad[:3], flush=True)
            rc |= bool(moved or bad)
print('movers: DONE rc=%d' % rc)
sys.exit(rc)
