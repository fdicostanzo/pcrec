#!/usr/bin/env python3
"""r64des2 (r390 F4): the BYTES the byte loop walks, by trip, per call (a COUNT,
no timing). Rev 0's finds_per_call.py counted FINDS; r390 F4 asked for the unit
of work a vector saves: bytes skipped by the B piece, split by the trip they
lie in, with the trip-length histogram.

For each of the 143 byte-loop patterns (rev 0's stopsets.tsv), compiled as rev
0 did, the emitted B piece `while (P < N && !(T)) C++;` is wrapped (the only
edit to the emitted C) as `{ size_t b0 = C; while (...) C++; trip(C - b0); }`:
a TRIP is one execution of the piece, its LENGTH L the bytes it stepped over
(non-stops); L bytes is what a vector find could take in blocks. The first trip
of a call is what placement (C) vectorizes; every later trip (after a near
miss) is what (B) adds over (C). A later trip with L < VW is one where (B) pays
the helper's entry test and gains nothing (r390 F4's ~95 %).

Texts: rev 0's five (prose, csrc, csv, none, dense; 64 KiB, the iterator from
the end of each match), plus three spaced texts (gap8, gap24, gap100: one stop
byte every k bytes among non-stops: r390 F4's "intermediate spacings"), plus
SHORT calls (r390 F4/F20): 3000 fresh calls at position 0 on random prose
slices of length 0-15, 16-63 and 64-255 bytes (seed 11), first trip only.

Output TSV, one row per (pattern, text):
  id text calls trips first_bytes later_bytes later_ge16 later_ge32
  h0 h1_15 h16_31 h32_63 h64 (later trips by L) first_lt16 (first trips with L < 16)
  first_ge16 (bytes in first trips with L >= 16)
Usage: bytes_per_call.py PCREC WORKTREE STOPSETS_TSV OUTDIR"""
import ctypes, os, random, re, subprocess, sys

PC, W, SS, OUT = sys.argv[1:5]
N = 65536
def git(p): return subprocess.run(['git', '-C', W, 'show', 'HEAD:' + p], capture_output=True).stdout
def texts():
    t = {'prose': git('docs/dev/dev_journal.md')[:N],
         'csrc': b''.join(git(f) for f in ('src/ir/dfa.c', 'src/ir/nfa.c', 'src/gen/emit_dfa.c'))[:N]}
    r = random.Random(7); nm = ['Smith', 'Garcia', 'Okafor', 'Lindqvist', 'Tanaka', 'Moreau']
    c = ['Boston', 'Lyon', 'Osaka', 'Lagos', 'Malmo', 'Austin']; o = [b'id,date,name,city,amount,change,mail\n']
    for i in range(6000):
        o.append(b'%d,2026-%02d-%02d,%s,%s,%d.%02d,%+.1f,%s%d@example.com\n' % (10000 + i, r.randint(1, 12), r.randint(1, 28),
                 r.choice(nm).encode(), r.choice(c).encode(), r.randint(1, 9999), r.randint(0, 99), r.uniform(-9, 9),
                 r.choice(nm).lower().encode(), r.randint(1, 99)))
    t['csv'] = b''.join(o)[:N]
    return t

LOOP = re.compile(r'(while \((rx_mf\d+_c)(?: \+ \d+)? < rx_mf\d+_n && !\(.*?\)\) rx_mf\d+_c\+\+;)')
def member_fn(test):
    t = re.sub(r'rx_mf\d+_s\[[^\]]*\]', 'x', test).replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ')
    t = re.sub(r'\(unsigned\)', '', t); t = re.sub(r'(\d+)u\b', r'\1', t)
    return {x for x in range(256) if eval(t, {}, {'x': x})}
TEST = re.compile(r'while \(rx_mf\d+_c(?: \+ \d+)? < rx_mf\d+_n && !\((.*?)\)\) rx_mf\d+_c\+\+;')

INSTR = r'''
unsigned long long rx_r64_v[13]; int rx_r64_first;
/* v: 0 trips, 1 first_bytes, 2 later_bytes, 3 later_ge16, 4 later_ge32, 5..9 hist, 10 first_lt16, 11 first_ge16 bytes */
static void rx_r64_trip(unsigned long long L)
{
    rx_r64_v[0]++;
    if (rx_r64_first) { rx_r64_first = 0; rx_r64_v[1] += L; rx_r64_v[10] += L < 16; if (L >= 16) rx_r64_v[11] += L; return; }
    rx_r64_v[2] += L; if (L >= 16) rx_r64_v[3] += L; if (L >= 32) rx_r64_v[4] += L;
    rx_r64_v[L == 0 ? 5 : L < 16 ? 6 : L < 32 ? 7 : L < 64 ? 8 : 9]++;
}
'''

def main():
    os.makedirs(OUT, exist_ok=True)
    T = texts()
    rows = [l.rstrip('\n').split('\t') for l in open(SS)][1:]
    print('id\ttext\tcalls\ttrips\tfirst_bytes\tlater_bytes\tlater_ge16\tlater_ge32\th0\th1_15\th16_31\th32_63\th64\tfirst_lt16\tfirst_ge16\tpattern_esc')
    for r in rows:
        if len(r) < 13 or r[4] in ('REFUSED', 'NO_LOOP'): continue
        i, fl, enc, pe = r[0], r[1], r[2], r[12]
        pat = pe.encode().decode('unicode_escape').encode('latin-1')
        c = f'{OUT}/{i}.c'
        a = [PC, '-p', 'rx', '--features', 'all,bool-ops', '--no-captures', '-o', c]
        if 'i' in fl: a.append('-i')
        if 'u' in fl: a.append('--ucp')
        if enc.startswith('utf'): a += ['-e', 'utf8']
        if subprocess.run(a + [b'--pattern', pat], capture_output=True).returncode: continue
        src = open(c, encoding='latin-1').read()
        m = LOOP.search(src)
        if not m or src.count('for (;;) { while (') != 1: print(f'{i}\tSHAPE'); continue
        stop = member_fn(TEST.search(src).group(1))
        cv = m.group(2)
        src = INSTR + src.replace(m.group(1), '{ size_t rx_r64_b0 = %s; %s rx_r64_trip(%s - rx_r64_b0); }' % (cv, m.group(1), cv), 1)
        open(c, 'w', encoding='latin-1').write(src)
        so = f'{OUT}/{i}.so'
        if subprocess.run(['gcc-16', '-O1', '-w', '-shared', '-fPIC', '-o', so, c]).returncode: print(f'{i}\tBUILD'); continue
        L = ctypes.CDLL(so); f = L.rx_search
        f.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
        v = (ctypes.c_ulonglong * 13).in_dll(L, 'rx_r64_v')
        first = ctypes.c_int.in_dll(L, 'rx_r64_first')
        non = bytes(x for x in range(256) if x not in stop) or b'\0'
        mem = bytes(sorted(stop)) or b'\0'
        tt = dict(T)
        tt['none'] = bytes(non[k % len(non)] for k in range(N))
        tt['dense'] = bytes((mem if k % 2 else non)[(k // 2) % len(mem if k % 2 else non)] for k in range(N))
        for g in (8, 24, 100):
            tt[f'gap{g}'] = bytes((mem[(k // g) % len(mem)] if k % g == g - 1 else non[k % len(non)]) for k in range(N))
        spans = (ctypes.c_ssize_t * 256)()
        def reset():
            for k in range(13): v[k] = 0
        for name, s in tt.items():
            reset(); p = calls = 0
            while p <= len(s) and calls < 200000:
                first.value = 1
                rc = f(s, len(s), p, spans); calls += 1
                if rc != 1: break
                p = spans[1] if spans[1] > spans[0] else spans[0] + 1
            print('\t'.join([i, name, str(calls)] + [str(v[k]) for k in range(12)] + [pe]))
        rs = random.Random(11); pr = T['prose']
        for lo, hi in ((0, 15), (16, 63), (64, 255)):
            reset(); calls = 0
            for _ in range(3000):
                n = rs.randint(lo, hi); at = rs.randint(0, len(pr) - n); s = pr[at:at + n]
                first.value = 1; f(s, n, 0, spans); calls += 1
            print('\t'.join([i, f'short{lo}_{hi}', str(calls)] + [str(v[k]) for k in range(12)] + [pe]))
        sys.stdout.flush()

main()
