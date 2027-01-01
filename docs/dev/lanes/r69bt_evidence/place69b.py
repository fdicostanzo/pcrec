"""place69b.py: R-69 v2's code placements (main's R-3 (b) and (c), r69bt_rulings.md; lane r69bt). A LISTING and a PROOF; no time is read.
WHY: the earlier jobs' mkso put `.p2align 6; .skip Z` at the TOP of the file. A `.p2align 6` later in N's assembly took that padding up
again, so N's loop sat at ONE offset in all four placements (main's R-3 2). Here the padding goes RIGHT BEFORE the searching
functions, in gcc's own .s, and the placement is PROVED before any cycle.
  pad Z IN.s OUT.s    insert `\t.p2align 6` and `\t.skip Z,0x90` right before the FIRST of rx__search and rx_search in IN.s: before
                      that function's `.type NAME, @function` line (ELF, gcc's x86 output). Exit 1 unless exactly one such line holds
                      the first of them. The walk is in rx_search, or in rx__search when gcc keeps it apart (rx_search calls it);
                      gcc emits them in one .text, the first of them first.
  prove SODIR ID..    for every ID and arm (O N O2): (i) each padded .s (SODIR/ID.ARM.Z.s) holds, from the padding to the `.size` of
                      the LAST of the two functions and OUTSIDE their bodies, no alignment directive above 16 bytes (`.p2align K`
                      K >= 5, `.align`/`.balign` N > 16), so both functions move with the padding; one INSIDE a body pins the loop
                      whatever the padding (main's R-4: a real property of the text): the row is TEXT-PINNED, counted apart, and
                      not a failure; (i') each .so's .text section is aligned to 64 or more (objdump -h's Algn, read from the ELF headers; R-4), so the link keeps
                      the padding's offset in its 64-byte line; (ii) in each .so (objdump -t), every one
                      of rx_search and rx__search present starts at (Z + the same base) mod 64 for Z = 0, 16, 32, 48: four offsets,
                      16 apart; (iii) PRINTED (R-3 (c)): every byte loop of the two functions (a backward jump over a byte load,
                      r69zwhy's loopplace.py reading), its head's offset in its 64-byte line and whether it crosses into a second
                      line, per placement, and per arm the count of (row, placement) cells whose loop crosses. A row and arm PASSES
                      when (i) and (ii) hold; a byte loop read in (iii) must then take four head offsets too (a second check).
                      Last line `PLACE PROOF PASS rows R` or `PLACE PROOF FAIL n of R`.
  --selftest          a made .s: the padding lands once, a second candidate line is refused, a `.p2align 6` inside the span fails (i).
Env: OBJDUMP (default objdump)."""
import collections, os, re, subprocess, sys

ARMS, LAY = ('O', 'N', 'O2'), (0, 16, 32, 48)
FN = ('rx__search', 'rx_search')
TYPE = re.compile(r'^\s*\.type[ \t]+(rx__search|rx_search), *@function$', re.M)
SIZE = re.compile(r'^\s*\.size[ \t]+(rx__search|rx_search), *', re.M)
ALIGN = re.compile(r"^\s*\.(p2align|balign|align)[ \t]+(\d+)", re.M)


def pad(z, text):
    m = list(TYPE.finditer(text))
    if not m:
        return None
    first = m[0]
    if sum(x[1] == first[1] for x in m) != 1:
        return None
    return text[:first.start()] + '\t.p2align 6\n\t.skip %d,0x90\n' % z + text[first.start():]


LABEL = re.compile(r'^(rx__search|rx_search):', re.M)


def span_align(text):
    """(the largest alignment in bytes from the padding to the .size of the last search function OUTSIDE the two functions' bodies,
    the largest INSIDE them); the padding's own 64 is excluded. Inside = from a function's label to its .size (main's R-4: an
    alignment there pins the loop whatever the padding, a real property of the text, counted apart and never a failure)."""
    i = text.index('\t.skip ')
    ends = [m.end() for m in SIZE.finditer(text, i)]
    if not ends:
        return None, None
    body = [(m.start(), next(e for e in ends if e > m.start())) for m in LABEL.finditer(text, i, max(ends))]
    out = ins = 0
    for m in ALIGN.finditer(text, i, max(ends)):
        n = int(m[2])
        n = 1 << n if m[1] == 'p2align' else n
        if any(a <= m.start() < b for a, b in body):
            ins = max(ins, n)
        else:
            out = max(out, n)
    return out, ins


def text_align(so):
    """the .so's .text section alignment in bytes (main's R-4: `objdump -h`'s Algn column), read from the ELF section headers
    themselves (sh_addralign; ELF64 little-endian, the x86-64 objects), so the Mac's llvm objdump, which prints no alignment, reads
    it too; None if the file is no ELF64 or holds no .text"""
    import struct
    b = open(so, 'rb').read()
    if b[:4] != b'\x7fELF' or b[4] != 2 or b[5] != 1:
        return None
    shoff, = struct.unpack_from('<Q', b, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from('<HHH', b, 0x3A)
    sh = [struct.unpack_from('<IIQQQQIIQQ', b, shoff + k * shentsize) for k in range(shnum)]
    stro = sh[shstrndx][4]
    for h in sh:
        if b[stro + h[0]:b.index(b'\0', stro + h[0])] == b'.text':
            return h[8]
    return None


def syms(so):
    t = subprocess.run([os.environ.get('OBJDUMP', 'objdump'), '-t', so], capture_output=True, text=True).stdout
    out = {}
    for l in t.split('\n'):
        f = l.split()
        if len(f) >= 6 and f[-1] in FN and 'F' in f[1:-3]:
            out[f[-1]] = int(f[0], 16)
    return out


INS = re.compile(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$')


def loops(so):
    """r69zwhy's loopplace.py reading, over BOTH search functions: (fn, head offset in its line, crosses a 64-byte line)"""
    t = subprocess.run([os.environ.get('OBJDUMP', 'objdump'), '-d', '--no-show-raw-insn', so], capture_output=True, text=True).stdout
    fns, cur = {}, None
    for l in t.split('\n'):
        m = re.match(r'^[0-9a-f]+ <_?(\w+)>:', l)
        if m:
            cur = m[1]
            fns[cur] = []
            continue
        m = INS.match(l)
        if m and cur:
            fns[cur].append((int(m[1], 16), m[2], m[3]))
    out = []
    for name in FN:
        ins = fns.get(name, [])
        for k, (a, op, args) in enumerate(ins):
            if not op.startswith('j'):
                continue
            m = re.match(r'(?:0x)?([0-9a-f]+)\b', args)
            if not m or int(m[1], 16) > a:
                continue
            tgt = int(m[1], 16)
            body = [x for x in ins if tgt <= x[0] <= a]
            if not any((o.startswith(('movzb', 'movzx')) or o in ('cmpb', 'testb')) and '(' in r for _, o, r in body):
                continue
            end = ins[k + 1][0] if k + 1 < len(ins) else a + 2
            out.append((name, tgt % 64, (end - 1) // 64 != tgt // 64))
    return out


def prove(sodir, ids):
    bad, cross, nloop, pinned, talign = 0, collections.Counter(), collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    for i in ids:
        for a in ARMS:
            why, S, L, tp = [], [], [], 0
            for z in LAY:
                t = open('%s/%s.%s.%d.s' % (sodir, i, a, z), encoding='latin-1').read()
                w, wi = span_align(t)
                if w is None or w > 16:
                    why.append('z%d align %s between the padding and the functions' % (z, w))
                tp |= bool(wi and wi > 16)
                ta = text_align('%s/%s.%s.%d.so' % (sodir, i, a, z))
                talign[a][ta] += 1
                if ta is None or ta < 64:
                    why.append('z%d .text aligned to %s, under 64' % (z, ta))
                S.append(syms('%s/%s.%s.%d.so' % (sodir, i, a, z)))
                L.append(loops('%s/%s.%s.%d.so' % (sodir, i, a, z)))
            for fn in FN:
                if any(fn in s for s in S):
                    off = [s.get(fn, -1) % 64 if fn in s else None for s in S]
                    if None in off or len({(o - z) % 64 for o, z in zip(off, LAY)}) != 1:
                        why.append('%s starts at %s' % (fn, off))
            heads = [tuple(h for _, h, _ in l) for l in L]
            if len({len(h) for h in heads}) != 1:
                why.append('loop count differs by placement %s' % [len(h) for h in heads])
            elif heads[0] and not tp:
                for j in range(len(heads[0])):
                    if len({heads[k][j] for k in range(4)}) != 4:
                        why.append('loop %d heads %s' % (j, [heads[k][j] for k in range(4)]))
            pinned[a] += tp
            c = sum(any(x for _, _, x in l) for l in L)
            cross[a] += c
            nloop[a] += sum(bool(l) for l in L)
            print('%s %-2s %s | loops %s | crossing in %d of 4%s%s' % (
                i, a, ' '.join('%s@%s' % (fn[:5], '/'.join(str(s[fn] % 64) for s in S)) for fn in FN if all(fn in s for s in S)),
                ' '.join('/'.join('%d%s' % (h, '*' if x else '') for _, h, x in l) or '-' for l in L), c + 0,
                ' | TEXT-PINNED (an alignment above 16 inside a search function)' if tp else '', ' | FAIL: ' + '; '.join(why) if why else ''))
            bad += bool(why)
    print('crossing cells (a byte loop crossing a 64-byte line; row x placement; * above): ' + ', '.join(
        '%s %d of %d placements with a loop read' % (a, cross[a], nloop[a]) for a in ARMS))
    print('text-pinned rows (an alignment above 16 INSIDE a search function: it pins the loop whatever the padding; counted, not a failure; R-4): '
          + ', '.join('%s %d' % (a, pinned[a]) for a in ARMS) + ' | .text alignment of the objects: ' + '; '.join(
              '%s %s' % (a, dict(talign[a])) for a in ARMS))
    print('PLACE PROOF %s' % ('PASS rows %d' % len(ids) if not bad else 'FAIL %d of %d' % (bad, len(ids) * len(ARMS))))
    return 1 if bad else 0


def selftest():
    s = ('\t.text\n\t.p2align 6\n\t.type\tlm_x, @function\nlm_x:\n\tret\n\t.size\tlm_x, .-lm_x\n\t.p2align 4\n'
         '\t.type\trx__search, @function\nrx__search:\n\t.p2align 4,,10\n\tret\n\t.size\trx__search, .-rx__search\n'
         '\t.p2align 4\n\t.globl\trx_search\n\t.type\trx_search, @function\nrx_search:\n\tret\n\t.size\trx_search, .-rx_search\n')
    p = pad(32, s)
    ok = [p is not None and p.count('\t.skip 32,0x90\n') == 1 and p.index('.skip') < p.index('rx__search:') and p.index('.skip') > p.index('lm_x:'),
          span_align(p) == (16, 16),
          pad(0, s + '\t.type\trx__search, @function\n') is None,
          span_align(pad(0, s.replace('\t.p2align 4,,10\n', '\t.p2align 6\n'))) == (16, 64),   # inside a function: text-pinned, counted
          span_align(pad(0, s.replace('\t.p2align 4\n\t.globl', '\t.p2align 6\n\t.globl'))) == (64, 16),   # between them: a failure
          pad(0, s.replace('rx__search', 'zz').replace('rx_search', 'yy')) is None]
    print('place selftest', sum(ok), 'of', len(ok))
    return not all(ok)


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        sys.exit(selftest())
    if sys.argv[1] == 'pad':
        o = pad(int(sys.argv[2]), open(sys.argv[3], encoding='latin-1').read())
        if o is None:
            sys.exit('place69b: no single .type line for the first of rx__search/rx_search in ' + sys.argv[3])
        open(sys.argv[4], 'w', encoding='latin-1').write(o)
        sys.exit(0)
    sys.exit(prove(sys.argv[2], sys.argv[3:]))
