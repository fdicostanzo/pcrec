#!/usr/bin/env python3
"""r69pl place.py: where a timed walk loop SITS under the two padding schemes of the earlier timing jobs, read from
x86 gcc 15.2 assembly made on the Linux box (the lanes' committed Linux .s tarballs; no compile here).

  python3 -I place.py A  SFILE [PREFIX]   mkso's scheme (R-67 / R-68a / R-69 / R-69z job, r69why): the TU's own .text
                                          starts with `.p2align 6; .skip Z` (gcc writes a top-level asm first), Z = 0 16 32 48
  python3 -I place.py B  SFILE [PREFIX]   R-66 / R-70 / R-71's scheme: a separate pad object `.p2align 6; .skip Z + 64r`
                                          linked in front of the arm's whole .o; the linker aligns the arm's .text to its
                                          own alignment (the largest .p2align in it), so only Z mod that alignment survives

For each Z: every loop of PREFIX__search (a backward jump's target = its head; its end = the end of that jump), printed as
head%64 and whether head..end crosses a 64-byte line. A row whose heads are equal for all four Z is PINNED.
The assembler is Apple clang's (-target x86_64-linux-gnu; `.base64` data rewritten as `.byte`): DIRECTIONAL, its
encodings can differ from GNU as by a byte in places; check it against a Linux objdump where one exists (the report does).
Writes only under $TMPDIR (a mkdtemp dir)."""
import base64, os, re, struct, subprocess, sys, tempfile

def prep(src):
    out = []; dbg = False
    for ln in src.splitlines():
        t = ln.strip()
        if t.startswith('.section'): dbg = t.split()[1].startswith('.debug')
        elif t.startswith('.text') or t.startswith('.data') or t.startswith('.bss'): dbg = False
        if dbg or t.startswith('.loc ') or t.startswith('.loc\t') or re.match(r'\.file\s+\d', t): continue   # -g's debug lines: no code bytes
        m = re.match(r'\s*\.base64\s+"([^"]*)"', ln)
        if m:
            b = base64.b64decode(m.group(1))
            for i in range(0, len(b), 32):
                out.append('\t.byte ' + ','.join(str(x) for x in b[i:i + 32]))
            continue
        out.append(ln)
    return out

def asm(lines, d, name):
    s = os.path.join(d, name + '.s'); o = os.path.join(d, name + '.o')
    open(s, 'w').write('\n'.join(lines) + '\n')
    subprocess.run(['clang', '-target', 'x86_64-linux-gnu', '-c', '-x', 'assembler', s, '-o', o], check=True,
                   capture_output=True)
    return o

def elf_text_align(o):
    # R-4: the object's SECTION ALIGNMENT, read from its ELF section header (sh_addralign of .text), not from the listing
    b = open(o, 'rb').read()
    shoff, = struct.unpack_from('<Q', b, 0x28); shentsize, shnum, shstrndx = struct.unpack_from('<HHH', b, 0x3A)
    sh = [struct.unpack_from('<IIQQQQIIQQ', b, shoff + i * shentsize) for i in range(shnum)]
    stro = sh[shstrndx][4]
    nm = lambda x: b[stro + x:b.index(0, stro + x)].decode()
    return {nm(h[0]): h[8] for h in sh if nm(h[0]).startswith('.text')}

def loops(o, fn):
    dis = subprocess.run(['objdump', '-d', '--no-show-raw-insn', o], capture_output=True, text=True, check=True).stdout
    on = False; ins = []
    for ln in dis.splitlines():
        if re.match(r'^[0-9a-f]+ <%s>:' % re.escape(fn), ln): on = True; continue
        if on and (ln.strip() == '' or re.match(r'^[0-9a-f]+ <', ln)):
            if ins: break
            continue
        if on:
            m = re.match(r'\s*([0-9a-f]+):\s*(\S+)\s*(.*)', ln)
            if m: ins.append((int(m.group(1), 16), m.group(2), m.group(3)))
    res = []
    for k, (a, op, arg) in enumerate(ins):
        m = re.match(r'(?:0x)?([0-9a-f]+)\s*<', arg)
        if op.startswith('j') and m:
            t = int(m.group(1), 16)
            if t <= a:
                end = ins[k + 1][0] if k + 1 < len(ins) else a + 2
                res.append((t, end))
    return sorted(set(res))

def main():
    mode, sf = sys.argv[1], sys.argv[2]
    pre = sys.argv[3] if len(sys.argv) > 3 else None
    lines = prep(open(sf, encoding='latin-1').read())
    if pre is None:
        m = re.search(r'^(\w+)__search:', '\n'.join(lines), re.M); pre = m.group(1) if m else 'rx'
    fn = pre + '__search'
    if not re.search(r'^%s:' % fn, '\n'.join(lines), re.M): fn = pre + '_search'
    d = tempfile.mkdtemp(prefix='place.', dir=os.environ.get('TMPDIR'))
    # the .text alignment of the arm's own object (scheme B) = the largest .p2align N in .text sections
    sec = 'text'; mx = 0; first_tight = None; fnseen = False
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith('.text'): sec = 'text'
        elif s.startswith('.section'): sec = s.split()[1].rstrip(',')
        elif s.startswith('.data') or s.startswith('.bss'): sec = s
        if re.match(r'^%s:' % re.escape(fn), ln): fnseen = True
        m = re.match(r'\.p2align\s+(\d+)\s*$', s)
        if m and sec in ('text', '.text'):
            mx = max(mx, int(m.group(1)))
            if int(m.group(1)) >= 5 and first_tight is None: first_tight = (int(m.group(1)), 'before' if not fnseen else 'in-or-after', i + 1)
        m = re.match(r'\.p2align\s+(\d+)', s)
        if m and sec in ('text', '.text'): mx = max(mx, int(m.group(1)))
    print('%s %s fn=%s text_align=2**%d first_unskipped_p2align>=5: %s' % (os.path.basename(sf), mode, fn, mx, first_tight))
    print('  ELF .text sh_addralign of the arm alone:', elf_text_align(asm(lines, d, 'E')))
    for z in (0, 16, 32, 48):
        if mode == 'A':
            k = next(i for i, ln in enumerate(lines) if ln.strip().startswith('.text'))
            L = lines[:k + 1] + ['.p2align 6', '.skip %d,0x90' % z] + lines[k + 1:]
            o = asm(L, d, 'A%d' % z); base = 0
        else:
            o = asm(lines, d, 'B'); al = elf_text_align(o)['.text']
            if al != 1 << mx: print('  NOTE: ELF sh_addralign %d, listing says %d' % (al, 1 << mx))
            base = ((z + al - 1) // al * al) % 64   # the pad ends at a 64-line + z; the arm's .text starts at the next multiple of its alignment
        lp = loops(o, fn)
        print('  Z=%2d ' % z + ' '.join('head%%64=%d%s' % ((base + h) % 64, '/X' if (base + h) // 64 != (base + e - 1) // 64 else '')
                                        for h, e in lp))

if __name__ == '__main__':
    main()
