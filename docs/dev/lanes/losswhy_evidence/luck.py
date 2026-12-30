"""Is a loss of the group-timing night (lane groups1) in the CODE or in where the program happened to be placed? Links that lane's own
objects again and again: the arms in another order and a pad before each (16 placements), nothing else changed.  luck.py DIR-OF-build.py NAME .."""
import sys, os, json, glob, random, subprocess, statistics as st
D = sys.argv[1]; ARMS = ['today', 'dfa', 'nc', 'again']; IDX = {0: 'today', 1: 'dfa', 2: 'nc', 4: 'again'}
for f in sorted(glob.glob(D + '/w/*/args.json')):
    n, pat, args = json.load(open(f)); d = os.path.dirname(f)
    want = [x for x in sys.argv[2:] if x.split(':')[0] == n]
    if not want: continue
    kinds = want[0].split(':')[1]; keep = []
    for i in range(0, len(args), 2):
        if args[i] in kinds: keep += args[i:i + 2]
    for a in ARMS + ['drv']: subprocess.run(['gcc', '-O2', '-w', '-I' + d, '-c', '-o', f'{d}/{a}.o', D + '/drv.c' if a == 'drv' else f'{d}/{a}.c'], check=True)
    V = {}
    for j in range(17):   # 0 = the night's own order, no pad
        o = ARMS[:]; R = random.Random(j); fs = []
        if j: R.shuffle(o)
        for a in o:
            if j: open(f'{d}/pad_{a}.s', 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * R.randrange(4) + 64 * R.randrange(256))); fs.append(f'{d}/pad_{a}.s')
            fs.append(f'{d}/{a}.o')
        subprocess.run(['gcc', '-o', f'{d}/l{j}', d + '/drv.o', *fs, '-lpcre2-8', '-z', 'noexecstack'], check=True)
        out = subprocess.run(['taskset', '-c', '4', f'{d}/l{j}', pat, '9', *keep], capture_output=True, text=True, check=True).stdout
        for l in out.splitlines():
            t, m, a, ns = l.split('\t')
            if int(a) in IDX: V.setdefault((t, IDX[int(a)]), {}).setdefault(j, []).append(float(ns))
    for t in dict.fromkeys(k[0] for k in V):
        print('\n%s %s   ns a text, the lowest of 9 rounds in each of 17 placements' % (n, t))
        for a in ARMS:
            x = [min(V[t, a][j]) for j in range(17)]; print('  %-6s night\'s order %7.0f | median %7.0f  least %7.0f  most %7.0f' % (a, x[0], st.median(x), min(x), max(x)))
