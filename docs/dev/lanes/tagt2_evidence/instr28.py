"""instr28.py PCREC WORKDIR [copies] -- step T2 over the 28 patterns of tests/captures/finish_big.py: user instructions a match (find-all over the
pattern's own text) and a KB of prose with no match, artifact size (text + data, gcc -O2) and gcc's own instructions, --engine=dfa beside the default and
beside --no-captures. Every group of every match is compared. `copies`: only the register copies the walk runs a match, and its registers."""
import os, re, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..')
sys.path.insert(0, W + '/tests/captures')
import finish_big
PCREC, S = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
COPIES = 'copies' in sys.argv[3:]
PROSE = bytes(x for x in open(W + '/docs/dev/dev_journal.md', 'rb').read(400000) if x < 128 and x not in b'=,/@"')[:65536]
ARMS = {'today': [], 'dfa': ['--engine=dfa'], 'plain': ['--no-captures']}

def run(a, **k): return subprocess.run(a, capture_output=True, text=True, timeout=300, **k)

def one(row):
    n, f, p, _, text = row
    d = S + '/' + n; os.makedirs(d, exist_ok=True)
    pat = (b'(?m)' if 'm' in f else b'') + p
    size, gcc = {}, {}
    for a, o in ARMS.items():
        r = run([PCREC, '--features', 'all', '-p', a, '-o', f'{d}/{a}.inc.c', *o, '--pattern', pat])
        assert not r.returncode, (n, a, r.stderr)
        c = open(f'{d}/{a}.inc.c').read()
        if a == 'dfa':
            regs = len(set(re.findall(r'\n    ptrdiff_t (r\d+);', c)))
            if COPIES: c = 'extern unsigned long copies;\n' + re.sub(r'\n( +)(r\d+ = r\d+[^;]*;)', r'\n\1copies++; \2', c)
        c += f'\nint {a}_go(const unsigned char *b, size_t n, size_t p, ptrdiff_t (*c)[2]) {{ return {a}_search(b, n, p, c); }}\n'
        open(f'{d}/{a}.c', 'w').write(c)
        cc = ['gcc', '-O2', '-w', '-c', f'{d}/{a}.c', '-o', f'{d}/{a}.o']
        r = run(['perf', 'stat', '-x', ',', '-e', 'instructions:u', *cc])
        assert not r.returncode, (n, a, r.stderr[:400])
        gcc[a] = int(r.stderr.split(',')[0])
        size[a] = sum(map(int, run(['size', f'{d}/{a}.o']).stdout.split()[6:8]))
    ng = pat.count(b'(') - pat.count(b'(?') - pat.count(b'\\(') + pat.count(b'(?m)') * 0 + 1
    open(d + '/t', 'wb').write(text); open(d + '/none', 'wb').write(PROSE)
    r = run(['gcc', '-O2', '-w', f'-DNG={max(ng, 1) + 8}', H + '/idrv28.c', *[f'{d}/{a}.o' for a in ARMS], '-o', d + '/x']); assert not r.returncode, r.stderr
    got = [[x.split() for x in run([d + '/x', d + '/' + t]).stdout.strip().split('\n')] for t in ('t', 'none')]
    return n, regs, size, gcc, *got

def main():
    with ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, finish_big.rows()))
    if COPIES:
        for n, regs, _, _, g, _ in rows: print(n, regs, '%.1f' % (int(g[1][4]) / int(g[1][0])), sep='\t')
        print('sum', sum(r[1] for r in rows), '%.1f' % sum(int(r[4][1][4]) / int(r[4][1][0]) for r in rows), sep='\t')
        return
    print('pattern', 'matches', 'today', 'dfa', 'no-captures', 'dfa/today', 'no match a KB: today', 'dfa', 'no-captures', 'bytes: today', 'dfa', 'dfa/today', 'gcc M instr: today', 'dfa', 'dfa/today', 'registers', 'note', sep='\t')
    R, N, Z, G = [], [], [], []
    for n, regs, size, gcc, g, none in rows:
        m = int(g[1][0]); v = [int(x[3]) / max(int(x[0]), 1) for x in g]
        note = [a for a, x in zip(ARMS, g) if x[2] != 'ok'] + (['today gives up, rc ' + g[0][1]] if int(g[0][1]) < 0 else [])
        k = [int(x[3]) / 64 for x in none]; miss = none[1][0] == '0'
        if not note: R.append(v[1] / v[0])
        if miss: N.append(k[1] / k[0])
        Z.append(size['dfa'] / size['today']); G.append(gcc['dfa'] / gcc['today'])
        print(n, m, *('%.0f' % x for x in v), '%.3f' % (v[1] / v[0]), *(('%.0f' % x for x in k) if miss else ('matches',) * 3), size['today'], size['dfa'], '%.2f' % Z[-1],
              gcc['today'] // 10**6, gcc['dfa'] // 10**6, '%.2f' % G[-1], regs, '; '.join(note), sep='\t')
    for what, x in (('instructions a match', R), ('no match', N), ('size', Z), ('gcc', G)):
        print('# %s, dfa/today: %d patterns, median %.3f, least %.3f, most %.3f' % (what, len(x), statistics.median(x), min(x), max(x)))
main()
