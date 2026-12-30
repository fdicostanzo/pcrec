"""r67rev2 (THROWAWAY; LOOP-10): do the 12 `cover` patterns emit a walk at main (pcrec -p rx --features all, default
flags), and does rev 2's text write a WL there? python3 -I cover.py PCREC OUTDIR"""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import census2
P = [r"(?'n'a)", r"\b(\w\w)\b", r"(\bcat\b)+", r"(?<nnn>a)", r"(\d{4})-(\d{2})-(\d{2})", r"((?!a)z)", r"(ab)", r"a(\Qb+c\E)d",
     r"(a){2,2}c", r"((?<!a)z)", r"(a)(b)", r"(a)(?:b)(c)"]
PC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True); w = n = 0
for i, p in enumerate(P):
    o = '%s/c%d.c' % (OUT, i)
    r = subprocess.run([PC, '-p', 'rx', '--features', 'all', '-o', o, '--pattern', p], capture_output=True)
    if r.returncode: print('refused', p); continue
    t = open(o, encoding='latin-1').read(); rt = census2.r67(t)[0]
    w += t.count('_WV('); n += rt.count('_WL(')
    print(p, 'walk macro uses', t.count('_WV('), '| _WL( in the rev 2 text', rt.count('_WL('))
print('cover cells (12): walk macro uses', w, 'WL', n)
