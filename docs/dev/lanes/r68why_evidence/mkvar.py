"""r68why mkvar.py C_DIR OUT_DIR: the one-change variants of the r68a bundle's H/W texts (C_DIR = a leg's c/ dir).
  W.<id>.c2walk.c  W with its walk moved to the SECOND window position's class (stop when s[k+1] in C2), then the
                   first position tested by table (C1, and the lookbehind as before). ids 009 025 043.
  W.009.cmp.c      W with its walk's table lookup st[s[k]] spelled as range compares (same stop set).
  H.<id>.vol.c     H with the skip load sh[b] read through a volatile pointer (no constant folding). ids 040 026 009.
Each variant includes its arm's own .h: compile with -I C_DIR/W or -I C_DIR/H."""
import os, re, sys

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
R = lambda a, b: set(range(ord(a), ord(b) + 1))
S = lambda s: set(s.encode())
CL = {'009': (R('0', '9') | R('A', 'F') | R('a', 'f'), S('etaoin')),
      '025': (S('etaoin'), R('A', 'Z') | R('a', 'z')),
      '043': (R('a', 'f'), R('a', 'z') | R('0', '9'))}
tab = lambda name, s: 'static const unsigned char %s[256] = { %s };' % (name, ', '.join('1' if b in s else '0' for b in range(256)))


def groups(x):
    """top-level parenthesised groups of x, as (start, end)"""
    d = 0; st = None; g = []
    for j, ch in enumerate(x):
        if ch == '(':
            if d == 0:
                st = j
            d += 1
        elif ch == ')':
            d -= 1
            if d == 0:
                g.append((st, j + 1))
    return g


def put(name, text):
    open(f'{out}/{name}', 'w', encoding='latin-1').write(text)


for i, (c1, c2) in CL.items():
    t = open(f'{src}/W/r68a_{i}.c', encoding='latin-1').read()
    lines = t.split('\n')
    k = [j for j, l in enumerate(lines) if l.startswith('#define RX_MF1_WV(')]
    assert len(k) == 1, i
    lines[k[0]] = (tab('rx_v_c1', c1) + '\n' + tab('rx_v_c2', c2) + '\n#define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) { size_t rx_mf1_k = rx_mf1_c; '
                   'while (rx_mf1_k + 1 < rx_mf1_n && !rx_v_c2[rx_mf1_s[rx_mf1_k + 1]]) rx_mf1_k++; rx_mf1_c = rx_mf1_k; } ')
    t = '\n'.join(lines)
    m = re.search(r'RX_MF1_WV\(rx_mf1_s, rx_mf1_n, rx_mf1_c\) if \(!\(rx_mf1_c \+ 1 < rx_mf1_n\)\) break; if \((.*?)\) \{ rx_mf1_f = 1', t)
    x = m.group(1)
    g = [(a, b) for a, b in groups(x) if 'rx_mf1_c + 1]' in x[a:b]]
    assert len(g) == 1, (i, x)
    a, b = g[0]
    x2 = x[:a] + '(rx_v_c1[rx_mf1_s[rx_mf1_c]])' + x[b:]
    assert 'rx_mf1_c + 1]' not in x2
    t = t[:m.start(1)] + x2 + t[m.end(1):]
    put(f'W.{i}.c2walk.c', t)

t = open(f'{src}/W/r68a_009.c', encoding='latin-1').read()
old = '!rx_mf1_st[rx_mf1_s[rx_mf1_k]]'
assert t.count(old) == 1
v = 'rx_mf1_s[rx_mf1_k]'
put('W.009.cmp.c', t.replace(old, f'!(({v} >= 48 && {v} <= 57) || ({v} >= 65 && {v} <= 70) || ({v} >= 97 && {v} <= 102))'))

for i in ('040', '026', '009'):
    t = open(f'{src}/H/r68a_{i}.c', encoding='latin-1').read()
    old = 'rx_mf1_c += rx_mf1_sh[rx_mf1_b];'
    assert t.count(old) == 2, i
    put(f'H.{i}.vol.c', t.replace(old, 'rx_mf1_c += ((const volatile unsigned char *)rx_mf1_sh)[rx_mf1_b];'))
print('mkvar OK', len(os.listdir(out)), 'files in', out)
