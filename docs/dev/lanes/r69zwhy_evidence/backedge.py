"""r69zwhy backedge.py LIST CDIR SDIR: per row of fresh69z.tsv and arm (O, N), compile CDIR/ARM/ID.c with gcc-16 -O2 -S (arm64) into
SDIR, take the search function (rx__search if gcc kept it, else rx_search), and report the shape of its BYTE LOOP's back edge:
  cond  = the backward jump that closes the loop is conditional (b.cond/cbz/cbnz/tbz/tbnz): the common byte can take ONE jump;
  uncond = it is an unconditional `b` back to an earlier label: the byte path ends in a jump to a block that jumps back (two taken).
A back edge is a jump to an earlier label with a `ldrb` (a byte load) between the label and the jump; a set of both shapes prints `cond+uncond`. A READING of static shape only,
no counts of execution; gcc-16 arm64, DIRECTIONAL for gcc 15.2 x86. Prints one TSV line per row: id wt bits O-shape N-shape."""
import os, re, subprocess, sys
LIST, C, S = sys.argv[1:4]
def fn(s):
    for name in ('_rx__search:', '_rx_search:'):
        if name in s.split('\n'):
            L = s.split('\n'); i = L.index(name); out = []
            for l in L[i + 1:]:
                if l.startswith('LFE') or l.startswith('_'): break
                out.append(l)
            return out
    return []
def shape(body):
    labels = {}; ins = []
    for l in body:
        m = re.match(r'^(L\w+):', l)
        if m: labels[m[1]] = len(ins); continue
        if l.startswith('\t') and not l.startswith('\t.'): ins.append(l.split())
    loads = [k for k, x in enumerate(ins) if x[0] == 'ldrb']
    if not loads: return 'noload'
    back = []
    for k, x in enumerate(ins):
        tgt = x[-1].rstrip(',')
        if tgt in labels and labels[tgt] <= k and any(labels[tgt] <= j <= k for j in loads):
            back.append('uncond' if x[0] == 'b' else 'cond')
    return '+'.join(sorted(set(back))) or 'none'
os.makedirs(S, exist_ok=True)
for l in open(LIST, encoding='latin-1'):
    f = l.rstrip('\n').split('\t'); i = f[0]; r = [i, f[11], f[10]]
    for a in ('O', 'N'):
        o = f'{S}/{i}.{a}.s'
        subprocess.run(['gcc-16', '-O2', '-w', '-fPIC', '-S', '-I', f'{C}/{a}', '-o', o, f'{C}/{a}/{i}.c'], check=True)
        r.append(shape(fn(open(o).read())))
    print('\t'.join(r))
