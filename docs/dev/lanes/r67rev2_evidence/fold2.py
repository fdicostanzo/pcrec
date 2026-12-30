"""r67rev2 (THROWAWAY; LOOP-12): does the one loop keep ONE taken jump a byte? Static, after the r425 critic's fold.py:
in the smallest backward loop holding a byte load, a FORWARD conditional branch whose target lies inside the loop (the
not-a-stop path jumping forward to the back edge: two taken jumps a byte) flags the site.
Cells: gcc-16 -O2 / -O3 arm64 (the real gcc arm), and clang -target x86_64 -U__clang__ -O2 (clang compiling the gcc
arm: an x86 SHAPE proxy only; x86 gcc is not on the Mac). Variant V (env FOLD_V): '' = the text as written;
'neg' = the stop's hint written as `if (__builtin_expect(STOP, 0)) { .. }` (no continue).
python3 -I fold2.py POPDIR OUT [id..]   (POPDIR: census2's output; every row holding _WL( unless ids are named)"""
import os, sys, json, shutil, subprocess, re
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
POP, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
V = os.environ.get('FOLD_V', '')
CELLS = {'g2': ['gcc-16', '-O2'], 'g3': ['gcc-16', '-O3'], 'x2': ['/usr/bin/clang', '-target', 'x86_64-apple-macos', '-U__clang__', '-O2']}
ARMBR = re.compile(r'^(b\.\w+|cbz|cbnz|tbz|tbnz)$')
X86BR = re.compile(r'^j(?!mp)\w+$')


def scan(obj, x86):
    out = subprocess.run(['objdump', '-d', '--no-show-raw-insn', obj], capture_output=True, text=True).stdout
    fn = None; I = []
    for l in out.splitlines():
        m = re.match(r'^[0-9a-f]+ <(.*)>:$', l)
        if m: fn = m[1]; continue
        m = re.match(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$', l)
        if m: I.append((fn, int(m[1], 16), m[2], m[3]))
    br = X86BR if x86 else ARMBR
    isload = (lambda op, arg: op.startswith(('movzb', 'movzx', 'movb', 'cmpb')) and '(' in arg) if x86 else (lambda op, arg: op in ('ldrb', 'ldurb'))
    best = None
    for (fn, a, op, arg) in I:
        if not (br.match(op) or (x86 and op == 'jmp')): continue
        t = re.search(r'(?:0x)?([0-9a-f]+) <', arg)
        if not t: continue
        t = int(t[1], 16)
        if t >= a: continue
        rng = [x for x in I if x[0] == fn and t <= x[1] <= a]
        if not any(isload(x[2], x[3]) for x in rng): continue
        n = len([x for x in rng if x[2] != 'nop'])
        if best is None or n < best[0]: best = (n, rng, a)
    if not best: return None
    n, rng, back = best
    fwd = []
    for (fn, a, op, arg) in rng:
        if br.match(op):
            t = re.search(r'(?:0x)?([0-9a-f]+) <', arg)
            if t and a < int(t[1], 16) <= back: fwd.append(op)
    return n, fwd


def bitform(stop):
    """the stop as ONE branch-free bit test the kit would spell: members within 64 values of the least"""
    m = re.search(r'\*(\w+_p)|(\w+_p)\[(-?\d+)\]', stop); ref = m[0]
    e = stop.replace(ref, 'x').replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ').replace(' not =', '!=')
    f = eval('lambda x:' + e)
    mem = [x for x in range(256) if f(x)]
    lo = min(mem); assert max(mem) - lo <= 63, (stop, mem)
    mask = sum(1 << (x - lo) for x in mem)
    return '((0x%xull >> ((unsigned)(%s - %d) & 63u)) & ((unsigned)(%s - %d) <= %du))' % (mask, ref, lo, ref, lo, max(mem) - lo)


def variant(t):
    if V == 'bit':
        def sub(z):
            try: return 'if (__builtin_expect(!(%s), 1)) continue;' % bitform(z[1])
            except AssertionError: return z[0]
        return re.sub(r'if \(__builtin_expect\(!\((.*?)\), 1\)\) continue;', sub, t)
    if V == 'neg':
        return re.sub(r'if \(__builtin_expect\(!\((.*?)\), 1\)\) continue; (\w+ = \(size_t\)\(\w+ - \w+\); if \w+_WT\(\w+, \w+, \w+\) \{ \w+ = 1; break; \}) ',
                      r'if (__builtin_expect((\1), 0)) { \2 } ', t)
    return t


def one(i):
    d = os.path.join(OUT, i); os.makedirs(d, exist_ok=True)
    for f in ('a.h', 'a.c'): shutil.copy(os.path.join(POP, i, f), d)
    open(d + '/r.c', 'w', encoding='latin-1').write(variant(open(os.path.join(POP, i, 'r.c'), encoding='latin-1').read()))
    r = {'id': i}
    for c, cc in CELLS.items():
        for f in ('r', 'a'):
            o = '%s/%s_%s.o' % (d, f, c)
            p = subprocess.run(cc + ['-w', '-c', '-o', o, f + '.c'], cwd=d, capture_output=True)
            r['%s_%s' % (f, c)] = scan(o, c.startswith('x')) if p.returncode == 0 else 'NOBUILD'
    return r


if __name__ == '__main__':
    S1 = json.load(open(POP + '/stage1.json'))
    meta = {x['id']: x for x in S1 if x.get('state') == 'ok'}
    ids = sys.argv[3:] or [x['id'] for x in S1 if x.get('rewritten')]
    with ThreadPoolExecutor(8) as P: out = list(P.map(one, ids))
    json.dump(out, open(OUT + '/fold.json', 'w'), default=str)
    print('variant', repr(V), 'rows', len(out))
    for c in CELLS:
        fl = [o['id'] for o in out if isinstance(o['r_' + c], tuple) and o['r_' + c][1]]
        fa = [o['id'] for o in out if isinstance(o['a_' + c], tuple) and o['a_' + c][1]]
        nb = sum(1 for o in out if o['r_' + c] in (None, 'NOBUILD'))
        print('%s: R flagged %d %s | today flagged %d | no loop found/no build %d' % (c, len(fl), fl, len(fa), nb))
        byb = Counter()
        for o in out:
            s = [s for s in meta[o['id']]['sites'] if s['kind'] == 'walk']
            if s and isinstance(o['r_' + c], tuple): byb[(s[0]['cmps'], s[0]['why'], bool(o['r_' + c][1]))] += 1
        print('   by (cmps, class, flagged):', dict(sorted(byb.items())))
