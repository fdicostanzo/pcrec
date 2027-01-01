"""r69why: the one-change variants of R-67's texts (N = 40810e1a3, O = a8c7020f0), for reading and hand timing only.
  python3 -I mkvar.py CDIR OUTDIR      CDIR holds N/ and O/ (ID.c, ID.h); writes OUTDIR/ID.ARM.VAR.c (#include "ID.h", so compile
  with -I CDIR/ARM). Each variant changes ONE thing in the byte walk's text and nothing else; a substitution that does not hit
  exactly once stops the script.
  N.noexp   N's gcc one-loop (RX_MF1_WL) without its __builtin_expect(.., 1) on the stop test.
  O.exp     O's walk (RX_MF1_WV) with __builtin_expect(.., 1) round its stay-in-the-walk condition.
  N.bnd     N's one loop with O's BOUND: it walks to n (not n-K) and tests `c + K < n` on the stop path before TEST, as O does.
            (Added after reading the x86 asm, before any timing: O's stop path has that never-taken compare and branch, N's has not.)
  O.n2      O's walk bounded at `c + K < n` (not `c < n`), so gcc can drop O's stop-path bound test (the reverse check).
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


def bnd(s):
    line = [l for l in s.split('\n') if l.startswith('#define RX_MF1_WL(') and '__builtin_expect' in l]
    if len(line) != 1:
        sys.exit('mkvar bnd: %d WL lines' % len(line))
    k = re.findall(r'rx_mf1_n > (\d+) \? rx_mf1_n - (\d+) : 0', line[0])
    if len(k) != 1 or k[0][0] != k[0][1]:
        sys.exit('mkvar bnd: limit form %r' % k)
    k = k[0][0]
    new = one(line[0], r'\(rx_mf1_n > %s \? rx_mf1_n - %s : 0\)' % (k, k), 'rx_mf1_n', 'bnd limit')
    new = one(new, r'rx_mf1_c = \(size_t\)\(rx_mf1_p - rx_mf1_s\); ',
              'rx_mf1_c = (size_t)(rx_mf1_p - rx_mf1_s); if (!(rx_mf1_c + %s < rx_mf1_n)) break; ' % k, 'bnd test')
    return s.replace(line[0], new)


def n2(s):
    k = re.findall(r'if \(!\(rx_mf1_c \+ (\d+) < rx_mf1_n\)\) break;', s)
    if len(set(k)) != 1:
        sys.exit('mkvar n2: bound %r' % k)
    line = [l for l in s.split('\n') if l.startswith('#define RX_MF1_WV(')]
    if len(line) != 1:
        sys.exit('mkvar n2: %d WV lines' % len(line))
    new = one(line[0], r'while \(rx_mf1_c < rx_mf1_n && ', 'while (rx_mf1_c + %s < rx_mf1_n && ' % k[0], 'n2')
    return s.replace(line[0], new)


for i in IDS:
    n = open('%s/N/%s.c' % (C, i), encoding='latin-1').read()
    o = open('%s/O/%s.c' % (C, i), encoding='latin-1').read()
    for arm, var, src, f in (('N', 'noexp', n, noexp), ('O', 'exp', o, exp), ('N', 'bnd', n, bnd), ('O', 'n2', o, n2)):
        open('%s/%s.%s.%s.c' % (OUT, i, arm, var), 'w', encoding='latin-1').write(f(src))
print('mkvar: %d ids x 4 variants -> %s' % (len(IDS), OUT))
