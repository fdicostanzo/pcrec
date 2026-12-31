"""covchoice sibling: does a busy sibling thread explain main's 1.8 times?  python3 -I sibling.py OUT  -> cycles a byte of ONE program, sibling core idle against spinning.
Core 6, sibling 14. The box is shared: each sample is kept with the sibling's measured busy share."""
import subprocess, sys, time, statistics as st
D = sys.argv[1]
def busy():
    v = [int(x) for l in open('/proc/stat') if l.startswith('cpu14 ') for x in l.split()[1:9]]; return sum(v) - v[3] - v[4], sum(v)
for n, so in (('OFF \\b(\\d{4})\\b', 'n1.OFF.0'), ('COV \\b\\d{4}\\b', 'n0.COV.0'), ('UNA \\b\\d{4}\\b', 'n0.UNA.0')):
    S = []
    for k in range(40):
        p = subprocess.Popen(['taskset', '-c', '14', 'python3', '-I', '-c', 'while 1: pass']) if k % 2 else None
        if p: time.sleep(.02)
        a = busy(); q = subprocess.run(['taskset', '-c', '6', D + '/drv', f'{D}/so.gcc/{so}.so', '9', '2000000', D + '/t/prose'], capture_output=True, text=True); b = busy()
        if p: p.kill(); p.wait()
        S.append(((b[0] - a[0]) / max(1, b[1] - a[1]), float(q.stdout.split('\t')[6])))
    lo = [c for s, c in S if s < .1]; hi = [c for s, c in S if s > .9]; print(n, 'prose, cycles a byte: sibling idle n %d %s | sibling busy n %d %s' % (len(lo), '%.2f [%.2f..%.2f]' % (st.median(lo), min(lo), max(lo)) if lo else '-', len(hi), '%.2f [%.2f..%.2f]' % (st.median(hi), min(hi), max(hi)) if hi else '-'))
