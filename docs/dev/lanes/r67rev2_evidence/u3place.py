"""r67rev2 (THROWAWAY; walk_loop.md rev 2 §4, LOOP-4/LOOP-9): R-67 rev 2 over U3's REAL ON text (the r425 round's U3 tree,
lane/memfn-r64u3 f3584b24e, read-only), the WL pair written by rev 2's PLACE clause, and a prototype of the clause as a
text lint that works BOTH WAYS, with its in-script controls.
THE CLAUSE (general form): let a COMPILER BLOCK be OFF's file-scope `#if defined(__GNUC__) && !defined(__clang__)` /
`#define X(..) A` / `#else` / `#define X(..) B` / `#endif`. For an admitted WV pair of site <UP>_MF<h> in ON, let
NEED = every X of a compiler block whose B names `<UP>_MF<h>_WV(` and whose A does not, in OFF's order (today: that
site's `_WL`, when R-67 wrote it). Then (1) the inserted records DIRECTLY after the WV pair are, for each X in NEED,
`#undef X` and a byte copy of B, and nothing else; (2) no other inserted `#undef`/`#define` exists (EXCLUSIVITY: a
pair whose name has no compiler block, or that is not a byte copy of B, or stands anywhere else, is refused);
(3) no `#define`/`#undef` of any name inside a function body (leg (d), general form).
python3 -I u3place.py OUT 'pattern' [pcrec opts..]"""
import os, re, sys, subprocess, difflib
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, KIT)
import census2
U = '/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-design/u3tree'
OUT = sys.argv[1]; PAT = sys.argv[2]; OPTS = sys.argv[3:]
os.makedirs(OUT, exist_ok=True)
BLOCK = re.compile(r'^#if defined\(__GNUC__\) && !defined\(__clang__\)\n#define (\w+)\(.*\) (.*)\n#else\n(#define \1\(.*)\n#endif\n', re.M)
REDEF = re.compile(r'^#define (\w+_MF\d+_WV)\((\w+), (\w+), (\w+)\) \4 = \w+wv\(\2, \3, \4\);$', re.M)
DIRECTIVE = re.compile(r'^\s*#\s*(define|undef)\s+(\w+)')


def sh(a, cwd=OUT, t=60):
    r = subprocess.run(a, cwd=cwd, capture_output=True, timeout=t)
    return r.returncode, r.stdout.decode('latin-1'), r.stderr.decode('latin-1')


def emit(flag, name):
    p = os.path.join(OUT, name + '.c')
    rc, o, e = sh([U + '/build/pcrec', '-p', 'rx', '--features', 'all', flag] + OPTS + ['-o', p, '--pattern', PAT])
    if rc: raise SystemExit('refused: ' + e)
    return open(p, encoding='latin-1').read()


def inserted(off, on):
    """ON line indexes that are inserted relative to OFF (difflib records, positional)"""
    a, b = off.split('\n'), on.split('\n'); ins = set()
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ('insert', 'replace'): ins.update(range(j1, j2))
    return b, ins


def bodies(lines):
    """line indexes inside function bodies: a column-0 `{` after a non-directive line, to the matching column-0 `}`"""
    inb = set(); depth = 0
    for i, l in enumerate(lines):
        if depth == 0 and l == '{': depth = 1; continue
        if depth:
            if l == '}': depth = 0; continue
            inb.add(i)
    return inb


def place_lint(off, on):
    need = {}
    for m in BLOCK.finditer(off):
        x, a, b = m[1], m[2], m[3]
        for wv in set(re.findall(r'(\w+_MF\d+_WV)\(', b)):
            if wv + '(' not in a: need.setdefault(wv, []).append((x, b))
    L, ins = inserted(off, on); issues = []; ok = set()
    for j in sorted(ins):
        mm = REDEF.match(L[j])
        if not (mm and j - 1 in ins and L[j - 1] == '#undef ' + mm[1]): continue
        ok.update((j - 1, j)); k = j + 1
        for x, b in need.get(mm[1], []):
            if k in ins and k + 1 in ins and L[k] == '#undef ' + x and L[k + 1] == b: ok.update((k, k + 1)); k += 2
            else: issues.append('PLACE: the %s pair must stand directly after the %s pair, a byte copy of OFF\'s #else line' % (x, mm[1]))
    for j in sorted(ins):
        if j not in ok and DIRECTIVE.match(L[j]) and re.search(r'_MF\d+_W[VLT]\b', L[j]):
            issues.append('EXCLUSIVITY: %s' % L[j][:70])
    for j in bodies(L):
        if DIRECTIVE.match(L[j]): issues.append('LEG(d): a #define/#undef in a function body: %s' % L[j][:60])
    return issues


def r67_on(ton, roff):
    reds = REDEF.findall(ton)
    prot = REDEF.sub(lambda m: '#define PROTECT_%s' % m.group(1), ton)
    t, sites, skip = census2.r67(prot)
    for (name, s, n, c) in reds:
        line = [m.group(0) for m in REDEF.finditer(ton) if m.group(1) == name][0]
        add = ''
        for m in BLOCK.finditer(roff):
            if name + '(' in m[3] and name + '(' not in m[2]: add += '\n#undef %s\n%s' % (m[1], m[3])
        t = t.replace('#define PROTECT_%s' % name, line + add, 1)
        nb = len(add.encode('latin-1'))
        if nb:
            t = re.sub(r'(#define RX_SIMD_GUARDED_BYTES 0x)([0-9a-f]+)ULL', lambda q: q.group(1) + '%016x' % (int(q.group(2), 16) + nb) + 'ULL', t, count=1)
    return t


def pp(text, name, cc):
    p = os.path.join(OUT, name + '.c'); open(p, 'w', encoding='latin-1').write(text)
    rc, o, e = sh(list(cc) + ['-E', '-P', '-I', OUT, p])
    return o if rc == 0 else None


def answers(text, name, cc):
    p = os.path.join(OUT, name + '.c'); open(p, 'w', encoding='latin-1').write(text)
    rc, o, e = sh(list(cc) + ['-O2', '-Wall', '-Wextra', '-Werror', '-I', OUT, '-o', os.path.join(OUT, 'x_' + name), KIT + '/gdriver.c', p])
    if rc: return 'NOBUILD ' + e[:200]
    rc, o, e = sh([os.path.join(OUT, 'x_' + name), os.path.join(OUT, 'subj.bin'), 'end'])
    return o.strip() if rc == 0 else 'RC%d' % rc


sys.argv = [sys.argv[0], OUT]
import stage2b
stage2b.subjects(PAT.encode('latin-1'), PAT, os.path.join(OUT, 'subj.bin'))
fix = lambda s: re.sub(r'#include "[^"]*\.h"', '#include "a.h"', s, count=1)
res = ['%s %s' % (PAT, ' '.join(OPTS))]
for tg in ('armv8-a', 'x86-64-v3', 'x86-64'):
    nm = tg.replace('-', '')
    toff = emit('-fno-memfn-simd', 'off_' + nm); ton = emit('-fmemfn-simd=' + tg, 'on_' + nm)
    subprocess.run(['cp', os.path.join(OUT, 'off_%s.h' % nm), os.path.join(OUT, 'a.h')])
    toff, ton = fix(toff), fix(ton)
    roff = census2.r67(toff)[0]; ron = r67_on(ton, roff)
    nwv = len(REDEF.findall(ton)); nwl = len(BLOCK.findall(roff)); npair = ron.count('#undef RX_MF1_WL')
    r = ['[%s] WV pairs %d, OFF WL blocks %d, WL pairs written %d' % (tg, nwv, nwl, npair), 'clean: %d issues %s' % (len(place_lint(roff, ron)), place_lint(roff, ron)[:2])]
    if tg == 'armv8-a':
        g, c = pp(ron, 'ron_g', ('gcc-16',)), pp(ron, 'ron_c', ('/usr/bin/clang',))
        r.append('gcc-16 / clang statement calls <H>wv: %d / %d; the one loop left in gcc: %s' % (
            g.count('rx_mf1_c = rx_mf1_wv('), c.count('rx_mf1_c = rx_mf1_wv('), 'rx_mf1_l' in g.split('rx__search')[-1]))
        ref = answers(toff, 'ref', ('gcc-16',))
        r.append('answers gcc-16 %s clang %s (ref %s)' % ('eq' if answers(ron, 'ag', ('gcc-16',)) == ref else 'DIFF',
                                                         'eq' if answers(ron, 'ac', ('/usr/bin/clang',)) == ref else 'DIFF', ref))
        wl = re.search(r'^#undef (\w+_WL)\n(#define .*)$', ron, re.M)
        near = {}
        if wl:
            pair = wl.group(0) + '\n'
            near['after_use'] = ron.replace(pair, '', 1).rstrip('\n') + '\n' + pair
            near['missing'] = ron.replace(pair, '', 1)
            near['byte_off'] = ron.replace(wl.group(2), wl.group(2).replace('for (;;) {', 'for (;;){', 1), 1)
            near['gcc_line'] = ron.replace(wl.group(2), BLOCK.search(roff)[0].split('\n')[1], 1)
            near['undef_only'] = ron.replace(pair, '#undef %s\n' % wl.group(1), 1)
            near['split'] = ron.replace(pair, '#undef %s\n\n%s\n' % (wl.group(1), wl.group(2)), 1)
            near['twice'] = ron.replace(pair, pair + pair, 1)
            near['in_body'] = re.sub(r'(size_t rx_mf1_wv\(const unsigned char \*rx_mf1_s, size_t rx_mf1_n, size_t rx_mf1_c\)\n\{\n)',
                                     lambda m: m.group(1) + pair, ron.replace(pair, '', 1), count=1)
        else:
            m = REDEF.search(ron)
            if m:   # a site OFF holds no WL for (a table or five-compare walk): a WL pair must be refused
                near['no_wl_site'] = ron.replace(m.group(0), m.group(0) + '\n#undef RX_MF1_WL\n#define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) for (;;) { }', 1)
        for k, t in near.items():
            iss = place_lint(roff, t)
            gp = pp(t, 'n_' + k, ('gcc-16',))
            r.append('CONTROL %s: %s (%d issues: %s); gcc-16 calls <H>wv: %s' % (
                k, 'RED' if iss else 'CLEAN (control FAILED)', len(iss), iss[0][:60] if iss else '', gp.count('rx_mf1_c = rx_mf1_wv(') if gp else 'pp-fail'))
    res += r
print('\n  '.join(res), flush=True)
