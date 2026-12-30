"""r68design prototype (THROWAWAY, design evidence only; COUNTS, never times): limit (b), the compare count from which
the window search's byte walk reads a table, read from the machine code of real artifacts.

Per class pattern `C\\b` (the stop alone in its window, a boundary test after it), four texts, all from pcrec's own
output at this worktree's base:
  OC  today's loop, the walk by compares   (`--memfn=no-byte-table`: B-walk's text)
  OT  today's loop, the walk by a table     (OC with WV's body replaced by B-walk-table's, its `st[256]` from the
                                             stop test; at 6+ compares checked equal to pcrec's own default text)
  QC, QT  R-67's one loop (form Qs, r67design's census.py `r67()`, copied from lane/memfn-r67) over OC and OT
Compiled: gcc-16 -O2 arm64 (the `#if` takes R-67's arm: QC, QT; and OC, OT for the old loop), Apple clang -O2 arm64 and
-target x86_64-apple-macos (the `#else` arm: today's loop, OC and OT). Read: the smallest backward conditional branch
loop that holds a byte load (the hot walk), its instructions and its conditional branches.

python3 -I -B kern.py PCREC LIBDIR OUTDIR
"""
import os, re, subprocess, sys
PCREC, LIB, OUT = (sys.argv[1:4] + [''] * 3)[:3]
TREE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
sys.path[:0] = [LIB, TREE + '/tests/memfn/timing', TREE + '/docs/dev/lanes/loopwhy_evidence']

CLASSES = [  # (compares as kit_set_cmps counts them, class)
    (1, r'[\x80-\xff]'), (2, '[0-9]'), (3, '[.!?]'), (4, r'[ \t\r\n]'), (4, '[A-Za-z]'), (5, '[aeiou]'),
    (6, '[0-9a-fA-F]'), (7, r'\w'), (8, '[aeiouy0-9]'),
]
WV = re.compile(r'^#define (?P<up>\w+)_MF(?P<k>\d+)_WV\((?P<s>\w+), (?P<n>\w+), (?P<c>\w+)\) while \((?P=c)(?P<d>(?: [+-] \d+)?) < (?P=n) && !\((?P<e>.*?)\)\) (?P=c)\+\+; \n', re.M)


def table_form(src):
    m = WV.search(src)
    if not m: return None
    h = m['c'][:-1]; S, N, C, d = m['s'], m['n'], m['c'], m['d']
    e = m['e'].replace('%s[%s%s]' % (S, C, d), 'B').replace('&&', ' and ').replace('||', ' or ')
    st = [1 if eval(e, {}, {'B': b}) else 0 for b in range(256)]
    tab = 'static const unsigned char %sst[256] = { %s };\n' % (h, ', '.join(map(str, st)))
    body = '{ size_t %sk = %s; while (%sk%s < %s && !%sst[%s[%sk%s]]) %sk++; %s = %sk; } ' % (h, C, h, d, N, h, S, h, d, h, C, h)
    line = '#define %s_MF%s_WV(%s, %s, %s) %s\n' % (m['up'], m['k'], S, N, C, body)
    return src[:m.start()] + tab + line + src[m.end():]


def hot(obj, arch):
    dis = subprocess.run(['objdump', '-d', '--no-show-raw-insn', obj], capture_output=True, text=True).stdout
    I, fn = [], None
    for l in dis.splitlines():
        mm = re.match(r'^[0-9a-f]+ <(.*)>:$', l)
        if mm: fn = mm[1]; continue
        mm = re.match(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$', l)
        if mm: I.append((fn, int(mm[1], 16), mm[2], mm[3]))
    if arch == 'arm64':
        isbr = lambda op: op.startswith('b.') or op in ('cbz', 'cbnz', 'tbz', 'tbnz')
        isld = lambda op, a: op in ('ldrb', 'ldurb', 'ldrsb')
        anybr = lambda op: isbr(op) or op in ('b', 'br', 'ret')
    else:
        isbr = lambda op: op.startswith('j') and op != 'jmp' and op != 'jmpq'
        isld = lambda op, a: ('(' in a) and (op.startswith('movzb') or op.endswith('b') and op.startswith('cmp') or op.startswith('movsb'))
        anybr = lambda op: op.startswith('j')
    best = None
    for fn, a, op, arg in I:
        if not isbr(op): continue
        t = re.search(r'(?:0x)?([0-9a-f]+) <', arg)
        if not t: continue
        t = int(t[1], 16)
        if t >= a: continue
        rng = [x for x in I if x[0] == fn and t <= x[1] <= a and x[2] != 'nop']
        if not any(isld(x[2], x[3]) for x in rng): continue
        n = len(rng); br = sum(1 for x in rng if anybr(x[2]))
        if best is None or n < best[0]: best = (n, br)
    return best


def compile_(cc, extra, src, obj):
    r = subprocess.run([cc, '-O2', '-c', '-w', *extra, '-o', obj, src], capture_output=True, text=True)
    return r.returncode == 0


if __name__ == '__main__':
    import r67census as R
    os.makedirs(OUT, exist_ok=True)
    CELLS = [('gcc-16 arm64', 'gcc-16', [], 'arm64'), ('clang arm64', 'clang', [], 'arm64'),
             ('clang x86-64', 'clang', ['-target', 'x86_64-apple-macos'], 'x86')]
    print('cmps\tclass\tform\t' + '\t'.join(c[0] for c in CELLS) + '\t(hot loop: instructions/branches)')
    for k, cls in CLASSES:
        pat = cls + r'\b'
        base = os.path.join(OUT, 'k%d_%s' % (k, re.sub(r'\W', '_', cls)))
        subprocess.run([PCREC, '-p', 'rx', '--features', 'all', '--no-captures', '--memfn=no-byte-table', '-o', base + '_OC.c', '--pattern', pat], check=True)
        subprocess.run([PCREC, '-p', 'rx', '--features', 'all', '--no-captures', '-o', base + '_DEF.c', '--pattern', pat], check=True)
        oc = open(base + '_OC.c', encoding='latin-1').read()
        ot = table_form(oc)
        if ot is None: print(k, cls, 'no walk'); continue
        open(base + '_OT.c', 'w', encoding='latin-1').write(ot)
        if k >= 6:
            assert ot.replace('_OC.h"', '_DEF.h"') == open(base + '_DEF.c', encoding='latin-1').read(), 'OT transform differs from pcrec default at %s' % cls
        texts = {'OC': oc, 'OT': ot}
        for f in ('OC', 'OT'):
            q, sites, skip = R.r67(texts[f], 'Qs')
            assert sites and not skip, (cls, f, skip)
            texts['Q' + f[1]] = q
        for f, t in texts.items():
            open('%s_%s.c' % (base, f), 'w', encoding='latin-1').write(t)
        for f in ('OC', 'OT', 'QC', 'QT'):
            row = []
            for name, cc, extra, arch in CELLS:
                if f.startswith('Q') and cc == 'clang':
                    row.append('=O' + f[1]); continue  # clang preprocesses the #else arm: today's loop
                obj = '%s_%s_%s.o' % (base, f, name.replace(' ', '_'))
                row.append('%s/%s' % hot(obj, arch) if compile_(cc, extra, '%s_%s.c' % (base, f), obj) and hot(obj, arch) else 'ERR')
            print('%d\t%s\t%s\t%s' % (k, cls, f, '\t'.join(row)))
