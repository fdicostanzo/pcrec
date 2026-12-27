#!/usr/bin/env python3
"""r64des: the stop sets of the window search's byte loop, and which vector
membership test covers each EXACTLY.

Population: the 143 patterns findwhy found whose window search finds its stop
by a byte loop (docs/dev/lanes/findwhy_evidence/pop.tsv, stop == walk),
compiled as findwhy compiled them (--features all,bool-ops --no-captures, -i,
--ucp, -e utf8 by the row's flags). The stop's set is READ FROM THE EMITTED C
(the B-walk `while (C < N && !(TEST)) C++;` line, its TEST parsed back into a
byte set by evaluating it for all 256 bytes), never from the kit's own tables,
so this census shares no source with the kit's classifier.

For each set it prints: written compares (the findwhy/R-62 count: a range is 2,
a range touching 0 or 255 or a single byte is 1), the ranges, the shufti
buckets (distinct non-empty high-nibble rows), and an EXACTNESS SIMULATION of
three block tests, lane by lane over all 256 byte values, with pshufb / tbl
semantics emulated:
  bitmap   NEON vqtbl2q over the 32-byte bitmap by x>>3, vqtbl1q bit by x&7
           (the kit's vs_tbl_b); exact for every set by construction
  truffle  x86 two pshufb over low nibble (x, and x^0x80) + high-nibble bit
           (the kit's vs_nib_b); exact for every set by construction
  shufti8  two 16-entry nibble tables, one 8-bit bucket each, AND, nonzero;
           exact iff buckets <= 8 (checked, not assumed)
  ranges   up to R=4 range compares (sub, unsigned compare, or)
Usage: stopsets.py PCREC POP_TSV OUTDIR > table.tsv
"""
import os, re, subprocess, sys, collections

PC, POP, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)

def compile_one(i, pat, fl, enc):
    out = f'{OUT}/{i}.c'
    a = [PC, '-p', 'rx', '--features', 'all,bool-ops', '--no-captures', '-o', out]
    if 'i' in fl: a.append('-i')
    if 'u' in fl: a.append('--ucp')
    if enc.startswith('utf'): a += ['-e', 'utf8']
    r = subprocess.run(a + [b'--pattern', pat], capture_output=True, timeout=120)
    return out if r.returncode == 0 else None

LOOP = re.compile(r'while \((rx_mf\d+_c(?: \+ \d+)?) < rx_mf\d+_n && !\((.*?)\)\) rx_mf\d+_c\+\+;')

def stop_test(src):
    m = LOOP.search(src)
    if not m: return None, None
    return m.group(1), m.group(2)

def eval_set(test):
    # the TEST is C over one byte expression s[c(+d)]; replace it by x
    t = re.sub(r'rx_mf\d+_s\[[^\]]*\]', 'x', test)
    t = t.replace('&&', ' and ').replace('||', ' or ').replace('!', ' not ')
    t = re.sub(r'\(unsigned\)', '', t).replace('9u', '9').replace('u)', ')')
    t = re.sub(r'(\d+)u\b', r'\1', t)
    return frozenset(x for x in range(256) if eval(t, {}, {'x': x}))

def ranges(s):
    r, x = [], 0
    while x < 256:
        if x in s:
            y = x
            while y + 1 < 256 and y + 1 in s: y += 1
            r.append((x, y)); x = y + 1
        else: x += 1
    return r

def written(rs):
    return sum(1 if (a == b or a == 0 or b == 255) else 2 for a, b in rs)

def pshufb(tbl, idx):           # x86: bit 7 of the index zeroes the lane
    return 0 if idx & 0x80 else tbl[idx & 15]

def tbl(tbl_, idx):             # NEON: an index past the table zeroes the lane
    return tbl_[idx] if idx < len(tbl_) else 0

def bitmap_ok(s):
    bm = [0] * 32
    for x in s: bm[x >> 3] |= 1 << (x & 7)
    bb = [1 << (i & 7) for i in range(16)]
    return all(((tbl(bm, x >> 3) & tbl(bb, x & 7)) != 0) == (x in s) for x in range(256))

def truffle_ok(s):              # the kit's vs_nib_b, table for table
    lo, hi = [0] * 16, [0] * 16
    for x in s:
        if x >> 4 < 8: lo[x & 15] |= 1 << (x >> 4)
        else:          hi[x & 15] |= 1 << ((x >> 4) - 8)
    bit = [0x80, 64, 32, 16, 8, 4, 2, 1][::-1] * 2      # lane i: 1 << (i & 7)
    for x in range(256):
        b0 = pshufb(lo, x); b1 = pshufb(hi, x ^ 0x80)
        hn = (x >> 4) & 15
        if (((b0 | b1) & pshufb(bit, hn)) != 0) != (x in s): return False
    return True

def shufti(s):
    rows = collections.OrderedDict()
    for h in range(16):
        r = frozenset(l for l in range(16) if (h << 4 | l) in s)
        if r: rows.setdefault(r, len(rows))
    nb = len(rows)
    if nb > 8: return nb, False
    hi, lo = [0] * 16, [0] * 16
    for h in range(16):
        r = frozenset(l for l in range(16) if (h << 4 | l) in s)
        if r: hi[h] = 1 << rows[r]
    for r, k in rows.items():
        for l in r: lo[l] |= 1 << k
    ok = all(((hi[x >> 4] & lo[x & 15]) != 0) == (x in s) for x in range(256))
    return nb, ok

def main():
    rows = [l.rstrip('\n').split('\t') for l in open(POP)]
    hd, rows = rows[0], rows[1:]
    ix = {k: i for i, k in enumerate(hd)}
    print('id\tflags\tenc\tcmps_pop\tstop_at\twritten\tnranges\tbuckets\tbitmap\ttruffle\tshufti8\tsize\tpattern_esc')
    for r in rows:
        if r[ix['stop']] != 'walk': continue
        i, fl, enc, pe = r[ix['id']], r[ix['flags']], r[ix['enc']], r[ix['pattern_esc']]
        pat = pe.encode().decode('unicode_escape').encode('latin-1')
        out = compile_one(i, pat, fl, enc)
        if not out: print(f'{i}\t{fl}\t{enc}\t{r[ix["cmps"]]}\tREFUSED'); continue
        at, test = stop_test(open(out, encoding='latin-1').read())
        if test is None: print(f'{i}\t{fl}\t{enc}\t{r[ix["cmps"]]}\tNO_LOOP\t\t\t\t\t\t\t\t{pe}'); continue
        s = eval_set(test)
        rs = ranges(s)
        nb, sok = shufti(s)
        print('\t'.join(map(str, [i, fl, enc, r[ix['cmps']], at, written(rs), len(rs), nb,
              int(bitmap_ok(s)), int(truffle_ok(s)), int(sok), len(s), pe])))

main()
