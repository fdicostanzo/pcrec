#!/usr/bin/env python3
"""r64des: how many byte-loop FINDS one call of the search makes (a COUNT, no
timing). Decides between Q-1's (B) and (C): (C) vectorizes only the first find
of a call (the pre-advance line runs once, before the expression), (B) every
find. A find is one trip of E-find's `for (;;)` (the B piece at its head).

For each of the 143 byte-loop patterns of findwhy (pop.tsv, stop == walk),
compiled as findwhy did, the emitted C gets ONE counter added at the head of
E-find's `for (;;) {` (a hand edit of the emitted text, the only change), is
built with gcc-16 -O1 as a shared object, and is called as an iterator
(findwhy's `matches`: each call from the end of the last match) over five
texts of 64 KiB: prose (docs/dev/dev_journal.md), csrc (src/ir/dfa.c and
friends), csv (findwhy's generator, same seed), none (bytes outside the stop
set: a text without a stop), and dense (alternating stop / non-stop bytes).
Prints per pattern and text: calls, finds, calls with more than one find, and
the share of finds that are not the first of their call (what (C) leaves
scalar). Usage: finds_per_call.py PCREC WORKTREE STOPSETS_TSV OUTDIR"""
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

LOOP = re.compile(r'while \((rx_mf\d+_c(?: \+ \d+)?) < rx_mf\d+_n && !\((.*?)\)\) rx_mf\d+_c\+\+;')
def member_fn(test):
    t = re.sub(r'rx_mf\d+_s\[[^\]]*\]', 'x', test).replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ')
    t = re.sub(r'\(unsigned\)', '', t); t = re.sub(r'(\d+)u\b', r'\1', t)
    return {x for x in range(256) if eval(t, {}, {'x': x})}

def main():
    os.makedirs(OUT, exist_ok=True)
    T = texts()
    rows = [l.rstrip('\n').split('\t') for l in open(SS)][1:]
    print('id\ttext\tcalls\tfinds\tcalls_gt1\tlater_share\tpattern_esc')
    for r in rows:
        i, fl, enc, pe = r[0], r[1], r[2], r[12] if len(r) > 12 else ''
        if len(r) < 13 or r[4] in ('REFUSED', 'NO_LOOP'): continue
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
        stop = member_fn(m.group(2))
        src = 'unsigned long rx_r64_finds;\n' + src.replace('for (;;) { while (', 'for (;;) { rx_r64_finds++; while (', 1)
        open(c, 'w', encoding='latin-1').write(src)
        so = f'{OUT}/{i}.so'
        if subprocess.run(['gcc-16', '-O1', '-w', '-shared', '-fPIC', '-o', so, c]).returncode: print(f'{i}\tBUILD'); continue
        L = ctypes.CDLL(so); f = L.rx_search
        f.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_void_p]
        cnt = ctypes.c_ulong.in_dll(L, 'rx_r64_finds')
        non = bytes(x for x in range(256) if x not in stop) or b'\0'
        mem = bytes(sorted(stop)) or b'\0'
        tt = dict(T)
        tt['none'] = bytes(non[k % len(non)] for k in range(N))
        tt['dense'] = bytes((mem if k % 2 else non)[(k // 2) % len(mem if k % 2 else non)] for k in range(N))
        for name, s in tt.items():
            spans = (ctypes.c_ssize_t * 256)()
            p = calls = gt1 = 0; cnt.value = 0; finds = 0
            while p <= len(s) and calls < 200000:
                before = cnt.value
                rc = f(s, len(s), p, spans); calls += 1
                k = cnt.value - before; finds += k; gt1 += k > 1
                if rc != 1: break
                p = spans[1] if spans[1] > spans[0] else spans[0] + 1
            later = (finds - calls) / finds if finds else 0.0
            print(f'{i}\t{name}\t{calls}\t{finds}\t{gt1}\t{later:.4f}\t{pe}')
        sys.stdout.flush()

main()
