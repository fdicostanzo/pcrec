"""walkutf: up to how many words a list is a DFA, and gcc's time on it.   range.py WORDS OUT JOBS ENC COUNTS NAME=PCREC ..
WORDS a file `w1|w2|..`, or `cyr`, `cjk` (made up, one seed); families below at each of COUNTS (8,50,..) words; per arm the engine, emitted bytes, object bytes, gcc -O2 seconds
(cap 300). One line a cell: engine C-bytes object seconds per arm; then LOSS where the first arm has a DFA and another has none, SLOW where another takes over 1.5 times its time."""
import os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
FAM = {'^.*(?:N)': ('', '^.*(?:%s)'), '^[a-z]*(?:N)$': ('', '^[a-z]*(?:%s)$'), '(?i)^.*(?:N)': ('', '(?i)^.*(?:%s)'), '(?m)^.*(?:N)': ('', '(?m)^.*(?:%s)'), r'\G.*?(?:N)': ('', r'\G.*?(?:%s)')}
def words(name):
    if not os.path.exists(name):
        R = random.Random(7); al = [chr(c) for c in (range(0x430, 0x450) if name == 'cyr' else range(0x4E00, 0x5200))]; out = []
        while len(out) < 700:
            w = ''.join(R.choice(al) for _ in range(R.randint(4, 9) if name == 'cyr' else R.randint(2, 4)))
            if w not in out: out.append(w)
        return out
    return re.sub(r'^.*\(\?:|\).*$', '', open(name).read().strip()).split('|')
def one(a):
    exe, enc, fam, n, W, c = a
    p = FAM[fam][1] % '|'.join(W[:n])
    r = subprocess.run([exe, '-p', 'rx', '--features', 'all', '-e', enc, '-o', c + '.c', '--pattern', p], capture_output=True, text=True)
    if r.returncode: return 'refused', 0, 0, 0
    t = open(c + '.c', encoding='latin-1').read(); eng = re.search(r'RX_ENGINE "(\w+)"', t)[1]; t0 = time.time()
    try: z = subprocess.run(['gcc', '-O2', '-std=gnu11', '-c', c + '.c', '-o', c + '.o'], capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired: return eng, len(t), 0, 300
    return eng + ('' if not z.returncode else '!'), len(t), os.path.getsize(c + '.o'), time.time() - t0
if __name__ == '__main__':
    src, OUT, jobs, enc, counts, *arms = sys.argv[1:]; arms = [a.split('=') for a in arms]; W = words(src); os.makedirs(OUT, exist_ok=True)
    C = [(f, int(n)) for f in FAM for n in counts.split(',')]
    L = [(exe, enc, f, n, W, '%s/%s%d_%s_%d' % (OUT, enc, list(FAM).index(f), nm, n)) for f, n in C for nm, exe in arms]
    with ThreadPoolExecutor(int(jobs)) as X: R = list(X.map(one, L))
    print('# %s, -e %s, %d words; arms %s' % (os.path.basename(src), enc, len(W), ' '.join(n for n, _ in arms)))
    for i, (f, n) in enumerate(C):
        r = R[i * len(arms):(i + 1) * len(arms)]; note = ''
        if r[0][0] == 'dfa':
            for (nm, _), x in zip(arms[1:], r[1:]): note += ' LOSS:' + nm if x[0] != 'dfa' else ' SLOW:%s %.1fx' % (nm, x[3] / r[0][3]) if x[3] > 1.5 * r[0][3] else ''
        print('%-16s %3d | %s%s' % (f, n, ' | '.join('%-4s %7d %6d %5.1f s' % x for x in r), note))
