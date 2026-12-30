# usage: run.py OUT PROCESSES ROUNDS   (times every program, one at a time, pinned to core 6)
import subprocess, sys, os, json, glob
D = os.path.dirname(os.path.abspath(__file__)); out, P, R = sys.argv[1], int(sys.argv[2]), sys.argv[3]; n = 0
with open(out, 'w') as w:
    for q in range(P):
        for f in sorted(glob.glob(D + '/w/*/args.json')):
            name, pat, a = json.load(open(f))
            r = subprocess.run(['taskset', '-c', '6', os.path.dirname(f) + '/prog', pat, R, *a], capture_output=True, text=True)
            if r.returncode: sys.exit('RED program %s rc %d %s' % (name, r.returncode, r.stdout[-200:]))
            n += 1; w.write(''.join('%d\t%s\t%s\n' % (q, name, l) for l in r.stdout.splitlines()))
print('groups1 COMPLETE programs %d bad 0' % n)
