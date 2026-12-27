#!/usr/bin/env python3
"""r64cut: placement (A) AS REV 2 STATES IT, spliced into each real artifact of
rev 1's 143-pattern population (r64des_evidence/stopsets.tsv), counted at
SIMD-off. No timing. Throwaway text, never kit text.

The (A) text (walk_vector.md rev 2 §3.4): the B-walk piece
`while (P < N && !(T)) C++; ` moves BYTE FOR BYTE into a file-scope function
whose parameters keep the site's own names S, N, C; it is followed by
`return C;`. The selector of the same signature calls `__body`. The piece in
the statement becomes `C = <fn>(S, N, C); `. (Rev 1's splice.py a0 instead
rewrote the test to `s[i]` over positions; that text is NOT rev 2's.)

Per pattern: d (the stop's offset), src_delta (a1 minus off, bytes),
gcc_same / clang_same (1 if gcc-16 -O2 / clang -O2 machine code of a1 equals
off's: objdump -d, addresses stripped), rev1_same (1 if gcc-16 -O2 a1 equals
rev 1's a0), answers (a1 against off over the iterator on prose, dense, gap24,
none; 64 KiB).
Usage: a1_census.py PCREC SPLICE_PY STOPSETS_TSV OUTDIR WORKTREE"""
import ctypes, os, random, re, subprocess, sys

PC, SPL, SS, OUT, W = sys.argv[1:6]
N = 65536
def git(p): return subprocess.run(['git', '-C', W, 'show', 'HEAD:' + p], capture_output=True).stdout
prose = git('docs/dev/dev_journal.md')[:N]
LOOP = re.compile(r'while \((rx_mf\d+)_c( \+ \d+)? < rx_mf\d+_n && !\(.*?\)\) rx_mf\d+_c\+\+; ')

def dis(o):
    t = subprocess.run(['objdump', '-d', '--no-show-raw-insn', o], capture_output=True, text=True).stdout
    return [re.sub(r'^\s*[0-9a-f]+:\s*', '', l) for l in t.splitlines()[2:]]

def run(so, s):
    L = ctypes.CDLL(so); f = L.rx_search
    f.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
    sp = (ctypes.c_ssize_t * 256)(); out = []; p = 0
    while p <= len(s) and len(out) < 100000:
        if f(s, len(s), p, sp) != 1: break
        out.append((sp[0], sp[1])); p = sp[1] if sp[1] > sp[0] else sp[0] + 1
    return out

def a1(src):
    m = LOOP.search(src)
    assert m and src.count('for (;;) { while (') == 1
    h = m.group(1)
    S, Nn, C, fn = h + '_s', h + '_n', h + '_c', h + '_wv'
    sig = f'(const unsigned char *{S}, size_t {Nn}, size_t {C})'
    text = (f'static inline __attribute__((always_inline, unused)) size_t {fn}__body{sig}\n'
            f'{{\n    {m.group(0)}\n    return {C};\n}}\n\n'
            f'static inline __attribute__((always_inline)) size_t {fn}{sig}\n'
            f'{{\n    return {fn}__body({S}, {Nn}, {C});\n}}\n\n')
    inc = [k.end() for k in re.finditer(r'^#include [^\n]*\n', src, re.M)][-1]
    call = f'{C} = {fn}({S}, {Nn}, {C}); '
    return src[:inc] + text + src[inc:m.start()] + call + src[m.end():], (m.group(2) or '').strip(' +') or '0'

def build(cc, d, v):
    return subprocess.run([cc, '-O2', '-w', '-I', d, '-c', '-o', f'{d}/{v}.{cc}.o', f'{d}/p.{v}.c']).returncode == 0

def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in open(SS)][1:]
    print('id\td\tsrc_delta\tgcc_same\tclang_same\trev1_same\tanswers\tpattern_esc')
    for r in rows:
        if len(r) < 13 or r[4] in ('REFUSED', 'NO_LOOP'): continue
        i, fl, enc, pe = r[0], r[1], r[2], r[12]
        pat = pe.encode().decode('unicode_escape').encode('latin-1')
        d = f'{OUT}/{i}'; os.makedirs(d, exist_ok=True)
        a = [PC, '-p', 'rx', '--features', 'all,bool-ops', '--no-captures', '-o', f'{d}/p.c']
        if 'i' in fl: a.append('-i')
        if 'u' in fl: a.append('--ucp')
        if enc.startswith('utf'): a += ['-e', 'utf8']
        if subprocess.run(a + [b'--pattern', pat], capture_output=True).returncode: print(f'{i}\tCOMPILE'); continue
        src = open(f'{d}/p.c', encoding='latin-1').read()
        try: t, dd = a1(src)
        except AssertionError: print(f'{i}\tSHAPE'); continue
        open(f'{d}/p.off.c', 'w', encoding='latin-1').write(src)
        open(f'{d}/p.a1.c', 'w', encoding='latin-1').write(t)
        if subprocess.run([sys.executable, '-I', SPL, f'{d}/p.c', d], capture_output=True).returncode: print(f'{i}\tSPLICE'); continue
        ok = all(build(cc, d, v) for cc in ('gcc-16', 'clang') for v in ('off', 'a1')) and build('gcc-16', d, 'a0')
        for v in ('off', 'a1'):
            ok = ok and subprocess.run(['gcc-16', '-O2', '-w', '-I', d, '-shared', '-fPIC', '-o', f'{d}/{v}.so', f'{d}/p.{v}.c']).returncode == 0
        if not ok: print(f'{i}\tBUILD'); continue
        delta = os.path.getsize(f'{d}/p.a1.c') - os.path.getsize(f'{d}/p.off.c')
        gs = int(dis(f'{d}/off.gcc-16.o') == dis(f'{d}/a1.gcc-16.o'))
        cs = int(dis(f'{d}/off.clang.o') == dis(f'{d}/a1.clang.o'))
        r1 = int(dis(f'{d}/a0.gcc-16.o') == dis(f'{d}/a1.gcc-16.o'))
        rs = random.Random(i)
        dense = bytes(rs.choice(b'0123456789abcdefghijABCDEFGH .,!?_-\n') for _ in range(N))
        gap = bytes((b'0123456789Aa.!_'[k // 24 % 15] if k % 24 == 23 else b' xyz~'[k % 5]) for k in range(N))
        bad = [n for n, s in {'prose': prose, 'dense': dense, 'gap24': gap, 'none': b'~' * N}.items()
               if run(f'{d}/a1.so', s) != run(f'{d}/off.so', s)]
        print(f'{i}\t{dd}\t{delta}\t{gs}\t{cs}\t{r1}\t{"ok" if not bad else ",".join(bad)}\t{pe}')
        sys.stdout.flush()

main()
