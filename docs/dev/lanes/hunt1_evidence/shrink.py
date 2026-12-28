#!/usr/bin/env python3
"""shrink.py HUNT_RULE PATTERN FLAGS ALPHABET [KIND]: smallest pattern (by
deleting stretches) that hunt_rule -p still calls DIFFERENT with KIND."""
import subprocess, sys
exe, pat, fl, al = sys.argv[1:5]
kind = sys.argv[5] if len(sys.argv) > 5 else ''
def bad(p):
    r = subprocess.run([exe, '-p', p, fl, al], capture_output=True, timeout=60)
    out = r.stdout.decode('latin-1')
    return 'DIFFERENT' in out and ('\n' + kind in out)
assert bad(pat), 'not different to begin with'
ch = True
while ch:
    ch = False
    for n in range(len(pat) - 1, 0, -1):
        i = 0
        while i + n <= len(pat):
            q = pat[:i] + pat[i + n:]
            # drop a stretch, or a stretch and one closing paren further on
            c = [q] + ([q[:j] + q[j + 1:] for j in range(i, len(q)) if q[j] == ')'] if n <= 5 else [])
            for x in c:
                if x and bad(x):
                    pat = x; ch = True; break
            else:
                i += 1
r = subprocess.run([exe, '-p', pat, fl, al], capture_output=True)
print(pat); print(r.stdout.decode('latin-1')[-400:])
