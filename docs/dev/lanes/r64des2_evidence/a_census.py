#!/usr/bin/env python3
"""r64des2 (r390 F1): placement (A)'s SIMD-OFF effect, counted (no timing).

For each of the 143 byte-loop patterns (rev 0's stopsets.tsv, compiled as rev 0
did), splice.py writes the variants off / a0 / b / c. Counted per pattern:
  src_delta  bytes (A) adds to the SIMD-off artifact (a0 minus off): the
             "one-time measured byte move" of D155 item 6's amendment
  mc_same    1 if gcc-16 -O2's machine code of a0 equals off's (objdump -d,
             addresses stripped), else 0: D201 add. 2's census question
             ("the function goes inline so it's just code organization?")
  answers    off/a0/b/c answer-identical over the iterator on four texts
             (prose, dense, gap24, none; 64 KiB): a check of THIS splice,
             not a soundness proof (r390's soundness lens holds that: 0
             mismatches over ~107M calls for (B)/(C))
Usage: a_census.py PCREC SPLICE_PY STOPSETS_TSV OUTDIR WORKTREE"""
import ctypes, os, random, re, subprocess, sys

PC, SPL, SS, OUT, W = sys.argv[1:6]
N = 65536
def git(p): return subprocess.run(['git', '-C', W, 'show', 'HEAD:' + p], capture_output=True).stdout
prose = git('docs/dev/dev_journal.md')[:N]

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

def main():
    os.makedirs(OUT, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in open(SS)][1:]
    print('id\td\tsrc_delta\tmc_same\tanswers\tpattern_esc')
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
        sp = subprocess.run([sys.executable, '-I', SPL, f'{d}/p.c', d], capture_output=True, text=True)
        if sp.returncode: print(f'{i}\tSHAPE'); continue
        dd = int(sp.stdout.split()[1])
        vs = ['off', 'a0', 'b'] + (['c'] if os.path.exists(f'{d}/p.c.c') else [])
        ok = True
        for v in vs:
            if subprocess.run(['gcc-16', '-O2', '-w', '-I', d, '-c', '-o', f'{d}/{v}.o', f'{d}/p.{v}.c']).returncode or \
               subprocess.run(['gcc-16', '-O2', '-w', '-I', d, '-shared', '-fPIC', '-o', f'{d}/{v}.so', f'{d}/p.{v}.c']).returncode:
                ok = False
        if not ok: print(f'{i}\tBUILD'); continue
        delta = os.path.getsize(f'{d}/p.a0.c') - os.path.getsize(f'{d}/p.off.c')
        same = int(dis(f'{d}/off.o') == dis(f'{d}/a0.o'))
        # texts: the stop set is read back by splice's own member test via the off artifact's answers only
        rs = random.Random(i)
        dense = bytes(rs.choice(b'0123456789abcdefghijABCDEFGH .,!?_-\n') for _ in range(N))
        gap = bytes((b'0123456789Aa.!_'[k // 24 % 15] if k % 24 == 23 else b' xyz~'[k % 5]) for k in range(N))
        tx = {'prose': prose, 'dense': dense, 'gap24': gap, 'none': b'~' * N}
        bad = []
        for name, s in tx.items():
            ref = run(f'{d}/off.so', s)
            for v in vs[1:]:
                if run(f'{d}/{v}.so', s) != ref: bad.append(f'{v}:{name}')
        print(f'{i}\t{dd}\t{delta}\t{same}\t{"ok" if not bad else ",".join(bad)}\t{pe}')
        sys.stdout.flush()

main()
