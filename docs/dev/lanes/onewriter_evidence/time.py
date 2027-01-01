"""onewriter step 1: time every program of a pop.py directory, pinned.   time.py OUTDIR PLACEMENT ROUNDS NS   (appends to OUTDIR/time.<placement>.tsv)"""
import sys, os, json, subprocess
O, j, R, NS = sys.argv[1:5]; X = json.load(open(O + '/pop.json'))
print('load before', os.getloadavg())
with open('%s/time.%s.tsv' % (O, j), 'a') as w:
    for x in X:
        if 'bad' in x: continue
        a = []
        for z in x['len']: a += [z, '%s/%d/%s' % (O, x['n'], z)]
        if not a: continue
        r = subprocess.run(['setarch', '-R', 'taskset', '-c', '4', '%s/%d/x%s' % (O, x['n'], j), 'time', j, R, NS, *a], capture_output=True, text=True, timeout=120); assert r.returncode == 0, r.stderr
        for l in r.stdout.splitlines(): w.write('%d\t%s\n' % (x['n'], l))
print('load after', os.getloadavg())
