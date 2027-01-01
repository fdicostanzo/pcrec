"""r69zwhy loopplace.py OBJDUMP FILE..: where each byte loop sits in each code placement (a LISTING; no time is read).
FILE = an object or .so of the timing (`so/ID.ARM.Z.so`, Z = the placement 0/16/32/48), disassembled by OBJDUMP (GNU objdump on
Linux, llvm objdump on the Mac) with `-d --no-show-raw-insn`. In the search function (rx__search if present, else rx_search) a
BYTE LOOP is a backward jump whose target is at or before a byte load (movzbl/movzx/cmpb/testb from memory) that lies between
target and jump. For each: the head's offset in its 64-byte line, the loop's bytes (head to the end of the jump), the number of
64-byte lines and 32-byte blocks it touches, and the jumps (taken or not) inside. Output TSV:
  file fn head_hex head%64 bytes lines64 blocks32 njumps kind(jmp|jcc)
A row whose lines64 or blocks32 changes across its four placements has a loop that crosses a fetch or op-cache line in some
placements only (the placement-dependence candidate); a row whose four lines agree does not, by this reading."""
import re, subprocess, sys
OBJ = sys.argv[1]
INS = re.compile(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$')
def dis(f):
    t = subprocess.run([OBJ, '-d', '--no-show-raw-insn', f], capture_output=True, text=True).stdout
    fns, cur = {}, None
    for l in t.split('\n'):
        m = re.match(r'^[0-9a-f]+ <_?(\w+)>:', l)
        if m: cur = m[1]; fns[cur] = []; continue
        m = INS.match(l)
        if m and cur: fns[cur].append((int(m[1], 16), m[2], m[3]))
    return fns
def isload(op, args):
    return (op.startswith('movzb') or op.startswith('movzx') or op in ('cmpb', 'testb')) and '(' in args
for f in sys.argv[2:]:
    fns = dis(f)
    name = 'rx__search' if 'rx__search' in fns else 'rx_search'
    ins = fns.get(name, [])
    for k, (a, op, args) in enumerate(ins):
        if not op.startswith('j'): continue
        m = re.match(r'(?:0x)?([0-9a-f]+)\b', args)
        if not m: continue
        tgt = int(m[1], 16)
        if tgt > a: continue
        body = [x for x in ins if tgt <= x[0] <= a]
        if not any(isload(o, r) for _, o, r in body): continue
        end = ins[k + 1][0] if k + 1 < len(ins) else a + 2
        nb = end - tgt
        print('\t'.join(map(str, (f.split('/')[-1], name, hex(tgt), tgt % 64, nb, (end - 1) // 64 - tgt // 64 + 1,
                                  (end - 1) // 32 - tgt // 32 + 1, sum(o.startswith('j') for _, o, _ in body),
                                  'jmp' if op == 'jmp' else 'jcc'))))
