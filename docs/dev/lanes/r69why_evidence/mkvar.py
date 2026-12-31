"""r69why: the one-change variants of R-67's texts (N = 40810e1a3, O = a8c7020f0), for reading and hand timing only.
  python3 -I mkvar.py CDIR OUTDIR      CDIR holds N/ and O/ (ID.c, ID.h); writes OUTDIR/ID.ARM.VAR.c (#include "ID.h", so compile
  with -I CDIR/ARM). Each variant changes ONE thing in the byte walk's text and nothing else; a substitution that does not hit
  exactly once stops the script.
  N.noexp   N's gcc one-loop (RX_MF1_WL) without its __builtin_expect(.., 1) on the stop test.
  O.exp     O's walk (RX_MF1_WV) with __builtin_expect(.., 1) round its stay-in-the-walk condition.
"""
import os, re, sys

C, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
IDS = sorted(f[:-2] for f in os.listdir(C + '/N') if f.endswith('.c'))


def one(src, pat, rep, what):
    n = len(re.findall(pat, src))
    if n != 1:
        sys.exit('mkvar: %s: %d hits, want 1' % (what, n))
    return re.sub(pat, rep, src)


def noexp(s):
    # the WL macro line only: `if (__builtin_expect(!(STOP), 1)) continue;` -> `if (!(STOP)) continue;`
    line = [l for l in s.split('\n') if l.startswith('#define RX_MF1_WL(') and '__builtin_expect' in l]
    if len(line) != 1:
        sys.exit('mkvar noexp: %d WL lines with expect' % len(line))
    new = one(line[0], r'if \(__builtin_expect\((!.*?), 1\)\) continue;', r'if (\1) continue;', 'noexp')
    return s.replace(line[0], new)


def exp(s):
    line = [l for l in s.split('\n') if l.startswith('#define RX_MF1_WV(')]
    if len(line) != 1:
        sys.exit('mkvar exp: %d WV lines' % len(line))
    new = one(line[0], r'while \((rx_mf1_c < rx_mf1_n && .*)\) rx_mf1_c\+\+; $', r'while (__builtin_expect(\1, 1)) rx_mf1_c++; ', 'exp')
    return s.replace(line[0], new)


for i in IDS:
    n = open('%s/N/%s.c' % (C, i), encoding='latin-1').read()
    o = open('%s/O/%s.c' % (C, i), encoding='latin-1').read()
    for arm, var, src, f in (('N', 'noexp', n, noexp), ('O', 'exp', o, exp)):
        open('%s/%s.%s.%s.c' % (OUT, i, arm, var), 'w', encoding='latin-1').write(f(src))
print('mkvar: %d ids x 2 variants -> %s' % (len(IDS), OUT))
