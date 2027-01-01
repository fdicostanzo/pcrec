#!/usr/bin/env python3
"""endback.py IN.s OUT.s CTEXT.c: R-0 item (1) of lane r69br's rulings, ONE CHANGE to a walk loop's gcc -S text: the loop's back
edge becomes the END test (the bound) instead of the BYTE test, everything else the same (the same instructions in the same
order on a non-stop byte's path; registers, the test chain and the function around it untouched).

THE SHAPE IT TAKES (N's one-arm walk as gcc lays it out, R-0: z0071's `ja 11b0`): the loop's one backward conditional jump J is
a byte test; its target T starts the STEP block A (the increment, the end compare and ONE conditional exit out of the loop),
which falls into the HEAD H (the byte load and the class tests), which ends in J:
        T:  A = step ; cmp ; jEXIT .LOUT
        H:  load ; tests ... ; jCC T            <- taken on every non-stop byte (BYTE)
THE ONE CHANGE:
        T:  A (kept, unchanged: it is still the entry when the preheader jumps to T)
        H:  load ; tests ... ; jNOT-CC .Lr69br_stop
            step ; cmp ; jNOT-EXIT H ; jmp .LOUT    <- A copied, its exit inverted: the END test is the back edge (END)
        .Lr69br_stop: (J's old fall-through, the stop path)
A non-stop byte then runs the same instructions (the load, the tests, A's three) and takes ONE jump, the end test; a stop byte
takes the inverted test forward instead of falling through (one taken, not zero: the rare path).

CHECK (built in, the reason the tool is safe to hand over unseen): the input and the output are both read by jumps_all.py
(same directory; its simulator, stop sets from CTEXT.c): the input must read j=1 with the taken-branch shape BYTE, the output
j=1 with shape END and the same instructions a byte; anything else refuses (exit 1, no OUT written). x86 (AT&T, gcc -S) and
arm64 (gcc -S, Darwin or ELF) branch mnemonics are both inverted. Prints `endback: DONE IN ... OUT ...` with both figures."""
import os, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumps_all as JA  # noqa: E402

X86INV = {'a': 'be', 'be': 'a', 'ae': 'b', 'b': 'ae', 'nb': 'b', 'nae': 'ae', 'c': 'nc', 'nc': 'c', 'e': 'ne', 'ne': 'e', 'z': 'nz',
          'nz': 'z', 'g': 'le', 'le': 'g', 'ge': 'l', 'l': 'ge', 'nbe': 'be', 'na': 'a', 'nle': 'le', 'ng': 'g', 'nl': 'l',
          'nge': 'ge', 's': 'ns', 'ns': 's', 'o': 'no', 'no': 'o', 'p': 'np', 'np': 'p'}
ARMINV = {'eq': 'ne', 'ne': 'eq', 'cs': 'cc', 'hs': 'lo', 'cc': 'cs', 'lo': 'hs', 'mi': 'pl', 'pl': 'mi', 'vs': 'vc', 'vc': 'vs',
          'hi': 'ls', 'ls': 'hi', 'ge': 'lt', 'lt': 'ge', 'gt': 'le', 'le': 'gt'}
LABEL = re.compile(r'^([.\w$]+):\s*(?:[#;@].*)?$')
INS = re.compile(r'^\s+([a-z][\w.]*)\s*(.*?)\s*$')


def branch(line):
    """(mnemonic, target, rebuild(newmn, newtarget)) for a conditional branch line, else None"""
    m = INS.match(line)
    if not m:
        return None
    mn, a = m.group(1), m.group(2)
    args = [x.strip() for x in a.split(',')]
    if mn.startswith('j') and mn[1:] in X86INV:
        return mn, args[0], lambda n, t: '\t%s\t%s' % (n, t), 'x86'
    cc = mn[2:] if mn.startswith('b.') else (mn[1:] if mn.startswith('b') and mn[1:] in ARMINV else None)
    if cc in ARMINV:
        return mn, args[0], lambda n, t: '\t%s\t%s' % (n, t), 'arm'
    if mn in ('cbz', 'cbnz'):
        return mn, args[1], lambda n, t, r=args[0]: '\t%s\t%s, %s' % (n, r, t), 'arm'
    if mn in ('tbz', 'tbnz'):
        return mn, args[2], lambda n, t, r=args[0], b=args[1]: '\t%s\t%s, %s, %s' % (n, r, b, t), 'arm'
    return None


def invert(mn):
    if mn.startswith('j'):
        return 'j' + X86INV[mn[1:]]
    if mn in ('cbz', 'cbnz', 'tbz', 'tbnz'):
        return {'cbz': 'cbnz', 'cbnz': 'cbz', 'tbz': 'tbnz', 'tbnz': 'tbz'}[mn]
    if mn.startswith('b.'):
        return 'b.' + ARMINV[mn[2:]]
    return 'b' + ARMINV[mn[1:]]


def is_ins(line):
    m = INS.match(line)
    return bool(m) and not m.group(1).startswith('.')


def read(text, ctext):
    fns = JA.parse_asm(text)
    isa = JA.isa_of(fns)
    st, tabs = JA.stop_sets(ctext)
    res, _ = JA.read_fns(fns, isa, False, st, tabs)
    out = {}
    for k, d in res.items():
        out[k] = (JA.fig(d), JA.tkfig(d))
    return out


def transform(lines, fname):
    start = next(i for i, l in enumerate(lines) if re.match(r'^_?%s:' % fname, l))
    end = next((i for i in range(start + 1, len(lines)) if re.match(r'^\s+\.size\s+_?%s\b' % fname, lines[i]) or
                re.match(r'^_?\w+:\s*$', lines[i]) and not lines[i].startswith(('.', 'L'))), len(lines))
    labels = {}
    for i in range(start, end):
        m = LABEL.match(lines[i])
        if m:
            labels[m.group(1)] = i
    back = []
    for i in range(start, end):
        b = branch(lines[i])
        if b and b[1] in labels and labels[b[1]] < i:
            back.append(i)
    if len(back) != 1:
        raise SystemExit('endback: %d backward conditional jumps in %s (want exactly 1): refused' % (len(back), fname))
    j = back[0]
    jmn, T, jre, _ = branch(lines[j])
    t = labels[T]
    # A: from T to the first conditional jump leaving [t, j]
    a_end = None
    for i in range(t + 1, j):
        b = branch(lines[i])
        if b and (b[1] not in labels or not t <= labels[b[1]] <= j):
            a_end = i
            break
    if a_end is None:
        raise SystemExit('endback: no exit test between %s and the back edge: refused (not the step-before-head shape)' % T)
    A = [l for l in lines[t + 1:a_end] if is_ins(l)]
    if not A or any(branch(l) for l in A):
        raise SystemExit('endback: the step block holds a branch before its exit: refused')
    emn, eout, ere, _ = branch(lines[a_end])
    # H: the first instruction after A's exit; its label (reuse one, or add ours)
    h = a_end + 1
    while h < j and not is_ins(lines[h]):
        h += 1
    hl = None
    for i in range(a_end + 1, h):
        m = LABEL.match(lines[i])
        if m:
            hl = m.group(1)
    new = list(lines)
    if hl is None:
        hl = 'Lr69br_head' if lines[start].startswith('_') else '.Lr69br_head'
        new.insert(h, hl + ':')
        j += 1
    stop = hl.replace('head', 'stop') if 'r69br' in hl else ('Lr69br_stop' if lines[start].startswith('_') else '.Lr69br_stop')
    new[j] = jre(invert(jmn), stop)
    jmp = '\tjmp\t%s' % eout if jmn.startswith('j') else '\tb\t%s' % eout
    new[j + 1:j + 1] = A + [ere(invert(emn), hl), jmp, stop + ':']
    return new, dict(back=lines[back[0]].strip(), stop=stop, T=T, A=[x.strip() for x in A], exit=lines[a_end].strip(), head=hl)


def main(argv):
    if len(argv) != 3:
        sys.exit(__doc__)
    src, dst, cfile = argv
    text = open(src, encoding='latin-1').read()
    ctext = open(cfile, encoding='latin-1').read()
    fname = 'rx__search' if re.search(r'(?m)^_?rx__search:', text) else 'rx_search'
    before = read(text, ctext)
    lines = text.split('\n')
    new, info = transform(lines, fname)
    out = '\n'.join(new)
    after = read(out, ctext)
    if len(before) != 1 or len(after) != 1:
        raise SystemExit('endback: sites read before %s after %s (want one each): refused' % (sorted(before), sorted(after)))
    (fb, (tb, hb)), (fa, (ta, ha)) = list(before.values())[0], list(after.values())[0]
    print('endback: IN  j=%d i=%d b=%s tk=%s %s' % (fb[0], fb[2], fb[3], hb, tb))
    print('endback: OUT j=%d i=%d b=%s tk=%s %s' % (fa[0], fa[2], fa[3], ha, ta))
    print('endback: changed: back edge %s -> %s inverted; step block %s (exit %s) copied after it, exit inverted to %s' % (
        info['back'], info['stop'], ' ; '.join(info['A']), info['exit'], info['head']))
    if hb != 'BYTE' or ha != 'END' or fb[0] != 1 or fa[0] != 1 or fa[2] != fb[2]:
        raise SystemExit('endback: want IN j=1 BYTE and OUT j=1 END with the same instructions a byte: refused, %s not written' % dst)
    open(dst, 'w').write(out)
    print('endback: DONE IN %s OUT %s' % (src, dst))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
