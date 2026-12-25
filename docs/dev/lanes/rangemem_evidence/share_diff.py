#!/usr/bin/env python3
"""share_diff.py BASE_PCREC NEW_PCREC N SEED: random patterns that repeat wide classes, compiled by two builds.

Compares exit code, stderr and C text under each option set of ARMS (both engines, the ends of the
dial). For lowered limits, give it two builds made with the -D set of scripts/emit_sweep.py's VARIANTS, and prints per arm how many compiled, how many were refused, how many differ. Exit 1 on a difference.
Each pattern draws its classes from a pool of 1 to 4, so equal sets recur; one in six is one class many times."""
import collections, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ATOMS = [r'\p{L}', r'[\p{L}]', r'\P{L}', r'\p{Lu}', r'(?i:\p{Lu})', r'\p{Nd}', r'[\p{L}\p{Nd}]', r'[^\p{L}]', 'é', '[éà]', '[ñö]',
         '(?i:é)', '[^é]', '.', r'\w', r'\W', r'\d', '[α-ω]', '(?i:[α-ω])', r'\p{Greek}', '[a-zé]', 'a', '[a-z]', r'\x{1f600}', r'[\x{800}-\x{ffff}]']
ARMS = {'default': [], 'vm': ['--engine=vm'], 'dfa': ['--engine=dfa'], 'min-size': ['--tune=-2'], 'max-speed': ['--tune=2'],
        'no-merge': ['-fno-altcls-merge']}

def one(r):
    pool = r.sample(ATOMS, r.randint(1, 4))
    if r.random() < 1 / 6:
        body = r.choice(pool) * r.choice([20, 60, 150])
    else:
        body = ''
        for _ in range(r.randint(2, 9)):
            c, w = r.choice(pool), r.random()
            body += (c if w < .35 else c + r.choice(['+', '*', '?', '{2,4}', '+?', '{3}', '++']) if w < .6 else '(' + c + ')' if w < .7 else
                     '(?<=' + c + ')' if w < .76 else '(?<!' + c + ')' if w < .8 else '(?=' + c + ')' if w < .85 else '(?!' + c + ')' if w < .88 else
                     '(?:' + c + 'x|' + r.choice(pool) + ')' if w < .95 else '(?>' + c + '*)')
    return r.choice(['', '', '(*UCP)', '(?i)', '^', '^abc|']) + body + r.choice(['', '', '$'])

def run(b, arm, p, d):
    f = os.path.join(d, 'a.c')
    q = subprocess.run([b, '-p', 'rx', '--features=all', '-e', 'utf8', *arm, '-o', f, '--pattern', p], capture_output=True, timeout=100)
    c = open(f, 'rb').read() if q.returncode == 0 else b''
    return q.returncode, q.stderr, c

def main():
    base, new, n, r = sys.argv[1], sys.argv[2], int(sys.argv[3]), random.Random(int(sys.argv[4]))
    pats = [one(r) for _ in range(n)]
    tally, bad = collections.Counter(), []
    def job(i):
        out = []
        with tempfile.TemporaryDirectory() as d:
            for k, a in ARMS.items():
                x, y = run(base, a, pats[i], d), run(new, a, pats[i], d)
                out.append((k, x[0], x == y, pats[i]))
        return out
    with ThreadPoolExecutor(4) as ex:
        for o in ex.map(job, range(n)):
            for k, rc, same, p in o:
                tally[k, 'ok' if rc == 0 else 'refused'] += 1
                if not same: tally[k, 'DIFFER'] += 1; bad.append((k, p))
    for k in ARMS: print('%-12s compiled %5d refused %5d differ %d' % (k, tally[k, 'ok'], tally[k, 'refused'], tally[k, 'DIFFER']))
    for b in bad[:10]: print('DIFFER', *b)
    sys.exit(bool(bad))
main()
