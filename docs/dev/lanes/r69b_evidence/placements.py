#!/usr/bin/env python3
"""placements.py: R-69 v2's code placements (r69b_rulings.md R-3 (b), (c), (d); lane r69b). A LISTING; nothing is timed.

R-3 item 2: the jobs' `mkso` put `.p2align 6` + `.skip Z` at the TOP of the file, and a `.p2align 6` later in the assembly took
the padding up again, so N's walk loop sat at ONE offset in all four placements. This tool pads RIGHT BEFORE the function that
holds the walk, in the compiler's own assembly, and PROVES by listing, before any cycle, that the walk loop's head takes four
offsets.

    placements.py build CC CDIR ARM SODIR J ID...     texts CDIR/ARM/ID.c -> SODIR/ID.ARM.Z.so, Z = 0 16 32 48, then the proof
    placements.py read OBJDUMP CDIR ARM SODIR ID...   (8 processes) the proof alone over objects already built (an earlier job's so/)
    placements.py --selftest

build, per ID: `CC -O2 -w -fPIC -S -I CDIR/ARM` the text (the jobs' flags, less -shared) into SODIR/ID.ARM.s. It reads that
text's walk loop (jumps_all.py's reader, beside this file, over the Z = 0 object) to name the function that holds it
(rx__search, or rx_search where gcc kept the walk there; the first in the file where both do). Then, at each Z, it writes
SODIR/ID.ARM.Z.s, the same assembly with `.p2align 6` and `.skip Z` (fill 0x90 on x86, zero on arm64) DIRECTLY BEFORE that
function's label, and `CC -O2 -w -shared -fPIC` it into SODIR/ID.ARM.Z.so.
THE PROOF (both modes), per ID and arm: OBJDUMP each of the four objects (`objdump`, or OBJDUMP=... in build mode) and read the
walk loops that realize the text's walk site (jumps_all.py read_fns), one per HOT CYCLE (the path a non-stop byte runs, load
to load; several backward branches may close one cycle). Per cycle it gives its first instruction's offset in its 64-byte line
(the "head"; gcc's own `.p2align 5,,15` inside the function can make it move by more or less than Z),
the hot instructions' span (what a non-stop byte runs), and the 64-byte lines the hot instructions touch.
  - `PROVED`: every site's loop heads take four DISTINCT offsets over the four placements.
  - `PINNED k`: they take only k < 4.
  - `NOLOOP`: no realized loop was read at some Z (no walk site, or one the reader cannot follow: the row's figures say which).
  - CROSSING: the number of placements at which the hot instructions touch more than one 64-byte line (R-3 (c): printed per
    arm, never equalized).
Output per row and arm: `ID ARM fn VERDICT heads=a/b/c/d lines=l0/l16/l32/l48 crossing=K`. Last line:
`placements: COMPLETE rows R proved P pinned Q noloop N | crossing per arm: ARM=k0,k1,k2,k3,k4 (rows with 0..4 crossings)`.
--selftest: a planted objdump text (no compiler; jumps_all's X86_O): its loop head at 0x1110 + Z reads PROVED, the same head
at every Z reads PINNED 1, and its 28-byte hot span (offsets 16..43 at Z = 0) crosses a line at Z = 32 only."""
import os, re, subprocess, sys, threading
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumps_all as J  # noqa: E402

ZS = (0, 16, 32, 48)
READ_LOCK = threading.Lock()    # jumps_all's LOOPS_SEEN is one module global: ONE read at a time per process (the pool is of
                                # processes; a thread pool raced on it and read other rows' loops, lane r69b 2027-01-01)


def loops_of(text, ctext):
    """[(fn, site, head, lo, hi, lines)] of an objdump text, for the walk sites of ctext"""
    # alignment padding (nop, and x86's multi-byte `nopw`/`xchg %ax,%ax`/`data16`) is dropped before reading: the reader
    # measures a bound's side by instruction distance, and padding that moves with Z must not move what is read
    text = '\n'.join(l for l in text.split('\n') if not re.search(r':\s+(nop\w*|xchg\s+%ax,%ax|data16|cs nopw)\b', l))
    fns = J.parse_objdump(text)
    st, tabs = J.stop_sets(ctext)
    with READ_LOCK:
        J.read_fns(fns, J.isa_of(fns), True, st, tabs)
        seen = list(J.LOOPS_SEEN)
    # one entry per HOT CYCLE: several backward branches (T) can close the same cycle; its place is its first hot
    # instruction (field 2 rewritten to lo), not any one branch target
    out = {}
    for fn, site, _t, lo, hi, lines in seen:
        out[(fn, site, lo, hi)] = (fn, site, lo, lo, hi, lines)
    return sorted(out.values(), key=lambda x: (x[1], x[2]))


def objdump(od, f):
    return subprocess.run([od, '-d', '--no-show-raw-insn', f], capture_output=True, text=True).stdout


def prove(i, arm, per_z):
    """per_z: {Z: [(fn, site, head, lo, hi, lines)]} -> (line, verdict, crossing)"""
    if any(not per_z.get(z) for z in ZS):
        return '%s\t%s\t-\tNOLOOP\tat Z=%s' % (i, arm, ','.join(str(z) for z in ZS if not per_z.get(z))), 'noloop', None
    sites = sorted({x[1] for z in ZS for x in per_z[z]})
    worst, fn = 4, per_z[0][0][0]
    heads, lines, crossing = [], [], 0
    for z in ZS:
        hs = sorted({x[2] % 64 for x in per_z[z]})
        heads.append('+'.join(str(h) for h in hs))
        nl = max(len(x[5]) for x in per_z[z])
        lines.append(str(nl))
        crossing += nl > 1
    for s in sites:
        # the k-th loop of site s at each Z (loops of one site in address order); distinct offsets over Z
        rows = [sorted(x[2] for x in per_z[z] if x[1] == s) for z in ZS]
        n = min(len(r) for r in rows)
        for k in range(n):
            worst = min(worst, len({r[k] % 64 for r in rows}))
    v = 'PROVED' if worst == 4 else 'PINNED %d' % worst
    return '%s\t%s\t%s\t%s\theads=%s\tlines=%s\tcrossing=%d' % (i, arm, fn, v, '/'.join(heads), '/'.join(lines), crossing), \
        ('proved' if worst == 4 else 'pinned'), crossing


def pad_asm(s, fn, z, isa):
    """the assembly s with `.p2align 6` + `.skip z` directly before function fn's label line"""
    lab = re.compile(r'^(_?%s):' % re.escape(fn), re.M)
    m = lab.search(s)
    if not m:
        return None
    fill = ',0x90' if isa == 'x86' else ''
    return s[:m.start()] + '\t.p2align 6\n\t.skip %d%s\n' % (z, fill) + s[m.start():]


def build_one(args):
    cc, cdir, arm, sodir, od, i = args
    c = os.path.join(cdir, arm, i + '.c')
    if not os.path.exists(c):
        return i, None, 'no text'
    inc = ['-I', os.path.join(cdir, arm)]
    s_path = os.path.join(sodir, '%s.%s.s' % (i, arm))
    r = subprocess.run(cc.split() + ['-O2', '-w', '-fPIC', '-S'] + inc + ['-o', s_path, c], capture_output=True, text=True)
    if r.returncode:
        return i, None, 'compile failed: ' + r.stderr[-200:]
    asm = open(s_path, encoding='latin-1').read()
    ctext = open(c, encoding='latin-1').read()
    o0 = os.path.join(sodir, '%s.%s.probe.so' % (i, arm))
    subprocess.run(cc.split() + ['-O2', '-w', '-shared', '-fPIC', '-o', o0, s_path], check=True)
    seen = loops_of(objdump(od, o0), ctext)
    os.remove(o0)
    names = [x[0].lstrip('_').split('.')[0] for x in seen]
    if not names:
        fn = None
    else:   # the first in the file of the functions holding a realized walk loop
        pos = {n: (re.search(r'^_?%s:' % re.escape(n), asm, re.M) or re.search('$', asm)).start() for n in set(names)}
        fn = min(pos, key=pos.get)
    per_z = {}
    isa = 'x86' if '%' in asm else 'arm64'
    for z in ZS:
        so = os.path.join(sodir, '%s.%s.%d.so' % (i, arm, z))
        sz = os.path.join(sodir, '%s.%s.%d.s' % (i, arm, z))
        padded = pad_asm(asm, fn or 'rx__search', z, isa) or pad_asm(asm, 'rx_search', z, isa)
        if padded is None:
            return i, None, 'no function label to pad before'
        open(sz, 'w', encoding='latin-1').write(padded)
        r = subprocess.run(cc.split() + ['-O2', '-w', '-shared', '-fPIC', '-o', so, sz], capture_output=True, text=True)
        if r.returncode:
            return i, None, 'assemble failed: ' + r.stderr[-200:]
        per_z[z] = loops_of(objdump(od, so), ctext)
    return i, per_z, fn


def read_one(args):
    od, cdir, arm, sodir, i = args
    c = os.path.join(cdir, arm, i + '.c')
    if not os.path.exists(c):
        return i, None, 'no text'
    ctext = open(c, encoding='latin-1').read()
    per_z = {}
    for z in ZS:
        so = os.path.join(sodir, '%s.%s.%d.so' % (i, arm, z))
        if not os.path.exists(so):
            return i, None, 'no object ' + so
        per_z[z] = loops_of(objdump(od, so), ctext)
    return i, per_z, None


def report(arm, results):
    tot = dict(rows=0, proved=0, pinned=0, noloop=0)
    cross = [0] * 5
    for i, per_z, why in results:
        tot['rows'] += 1
        if per_z is None:
            print('%s\t%s\t-\tNOLOOP\t%s' % (i, arm, why))
            tot['noloop'] += 1
            continue
        line, v, c = prove(i, arm, per_z)
        print(line)
        tot[v] += 1
        if c is not None:
            cross[c] += 1
    return tot, cross


def main(a):
    if a[:1] == ['--selftest']:
        return selftest()
    if a[:1] == ['build'] and len(a) >= 7:
        cc, cdir, arm, sodir, j, ids = a[1], a[2], a[3], a[4], int(a[5]), a[6:]
        od = os.environ.get('OBJDUMP', 'objdump')
        os.makedirs(sodir, exist_ok=True)
        with ProcessPoolExecutor(j) as ex:
            res = list(ex.map(build_one, [(cc, cdir, arm, sodir, od, i) for i in ids]))
    elif a[:1] == ['read'] and len(a) >= 5:
        od, cdir, arm, sodir, ids = a[1], a[2], a[3], a[4], a[5:]
        with ProcessPoolExecutor(8) as ex:
            res = list(ex.map(read_one, [(od, cdir, arm, sodir, i) for i in ids]))
    else:
        sys.exit(__doc__)
    tot, cross = report(arm, res)
    print('placements: COMPLETE rows %(rows)d proved %(proved)d pinned %(pinned)d noloop %(noloop)d' % tot +
          ' | crossing per arm: %s=%s (rows with 0..4 crossings)' % (arm, ','.join(map(str, cross))))
    return 0


def selftest():
    c = J.PLANT_C
    def shifted(z):
        # X86_O's loop, its function moved by z bytes (every address + z)
        out = []
        for l in J.X86_O.split('\n'):
            l = re.sub(r'^(\s*)([0-9a-f]+):', lambda m: '%s%x:' % (m.group(1), int(m.group(2), 16) + z), l)
            l = re.sub(r'^([0-9a-f]+) <', lambda m: '%016x <' % (int(m.group(1), 16) + z), l)
            l = re.sub(r'(j\w+\s+)([0-9a-f]+)( <)', lambda m: '%s%x%s' % (m.group(1), int(m.group(2), 16) + z, m.group(3)), l)
            out.append(l)
        return '\n'.join(out)
    n = bad = 0
    def chk(name, got, want):
        nonlocal n, bad
        n += 1; ok = got == want; bad += not ok
        print('selftest %-40s want %-12s got %-12s %s' % (name, want, got, 'ok' if ok else 'FAIL'))
    moved = {z: loops_of(shifted(z), c) for z in ZS}
    pinned = {z: loops_of(shifted(0), c) for z in ZS}
    chk('function moved by Z: PROVED', prove('p', 'N', moved)[1], 'proved')
    chk('the same place at every Z: PINNED', prove('p', 'N', pinned)[0].split('\t')[3], 'PINNED 1')
    x = moved[0][0] if moved[0] else None
    chk('head of the planted loop', x and hex(x[2]), '0x1110')
    chk('crossings over the four Z (only Z=32)', prove('p', 'N', moved)[2], 1)
    print('selftest: %d of %d %s' % (n - bad, n, 'PASS' if not bad else 'FAIL'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
