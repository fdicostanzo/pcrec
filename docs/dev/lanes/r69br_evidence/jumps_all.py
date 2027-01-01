#!/usr/bin/env python3
"""jumps_all.py: R-69 v2's BAR BY LISTING (lane r69b; r69b_rulings.md item 2). For EVERY row of the populations, in an O and an N
build, the walk's byte loop in rx__search / rx_search: the TAKEN jumps a non-stop byte, the instructions a byte, and the kind of
the edge that closes the byte's cycle (cond / uncond / fall). A LISTING read by a small simulator; nothing is timed or run.

    jumps_all.py --selftest
    jumps_all.py [-j JOBS] [--mode s|obj|so] [--cc 'CC ARGS'] [--objdump OBJDUMP] [--cflags-O F] [--cflags-N F] [--work DIR]
                 ODIR[:ARM] NDIR[:ARM] TSV...
      ODIR, NDIR = build dirs laid out as the R-69 jobs lay them out (r69job_evidence/r69run.sh): DIR/c/ARM/ID.c (+ ID.h) and
        DIR/so/ID.ARM.0.so (placement 0, the timed object). ARM defaults to O and N. The Linux jobs keep both arms in ONE dir.
      --mode so  : disassemble DIR/so/ID.ARM.0.so with OBJDUMP (GNU objdump on Linux, x86; the default when so/ exists)
      --mode s   : compile DIR/c/ARM/ID.c with CC -O2 -w -fPIC -S (gcc-16 on the Mac, arm64) and read the assembly
      --mode obj : compile with CC -O2 -w -fPIC -c, disassemble with OBJDUMP (clang -target x86_64-apple-macos on the Mac)
      --cflags-N '-D__clang__' reads N's text through its #else branch (r69zwhy's `Nelse`, the one-change check).
      TSV = fresh69.tsv / fresh69z.tsv (id first; ids only are read). Rows with no text or object in a dir print UNREAD.

THE READING (per row, per arm):
  1. The STOP set of each walk site k, from the TEXT (DIR/c/ARM/ID.c): the C expression of `#define RX_MFk_WV(...) while (c < n &&
     !(EXPR)) c++;` evaluated for every byte 0..255 (or the table `rx_mfk_st[256]` when the walk reads one).
  2. The byte loops: every backward branch whose target T starts a natural loop (the instructions that reach the branch without
     passing T) holding a byte load.
  3. For each byte value v, a path is SIMULATED from T: registers start unknown, except those the function writes ONLY with
     constants (mov/movk/movabs: the bit-test masks gcc hoists out); the subject byte load (the first byte load whose address is
     not derived from v, and its reloads) yields v; a byte load whose address IS derived from v reads the site's stop table when
     there is one; every other load is unknown. A branch on known flags goes its way; a branch on unknown flags (the bound
     `p < l`, `c == n`) takes the side that stays in the loop, or forks when both stay. The path ends when it reaches T again
     (the byte went AROUND), leaves the loop, calls or returns (EXIT), or runs 400 instructions (LOST).
  4. A loop REALIZES site k when every v not in STOP_k goes around on every path and no stop byte's path is the same
     instruction sequence as a non-stop byte's. Its figures for k: per non-stop v, the taken jumps (a jcc/b.cond that jumps, a
     jmp/b), the instructions, and the last edge into T. Several loops realizing k (copies): per v the largest.
  5. Per row and site: `j` = the most taken jumps any non-stop byte pays (with how many of the non-stop bytes pay it), `i` =
     the instructions of that byte, `b` = the closing edge kinds. VERDICT: `BAR FAIL` when N's j exceeds O's; `FAILV` when the
     maxima agree but some non-stop byte pays more in N than in O (a trade the maximum hides); `ok` otherwise; `UNMATCHED` when
     a site is realized in one arm only; `UNREAD` when an arm has no listing; `NOWALK` when the text has no walk site.
The last line: `jumps_all: COMPLETE rows R read D fail F failv V ok K unmatched U unread X nowalk W | wt-test rows N-uncond E`.
Exit 0 when it could read its input, whatever it read (a LISTING, not a gate).

BORROWED (r69zwhy_evidence, documented diff): backedge.py's idea of the byte loop (a backward jump with a byte load between its
target and it) and its cond/uncond split, read here from the simulated path instead of the static jump (a path can close by a
fall-through into T: O's step-before-head shape; backedge.py called every loop holding a `b` back `uncond` whether or not the
common byte used it); loopplace.py's objdump reading (function headers `<name>:`, `ADDR: MNEMONIC ARGS` lines, `-d
--no-show-raw-insn`), extended to arm64 objdump and to gcc -S text (labels), and restricted to rx__search/rx_search (with gcc's
.constprop/.isra/.part clones; `.cold` parts are outside the loop). New: the per-byte simulation and the site matching (neither
tool counted taken jumps; both counted by hand).

--selftest: PLANTED listings (literals, no compiler): an O loop with its step before the head (1 taken a non-stop byte) and an
N loop with its step after the test, whose "not a stop" branch jumps forward to the step (2 taken on those bytes), in x86
objdump text and in arm64 gcc -S text; each pair must read BAR FAIL, the O/O pair ok, and the stop set must come out of the
planted C text. It also plants a table walk and a bit-test mask."""
import os, re, shlex, subprocess, sys, tempfile

sys.dont_write_bytecode = True
MAXSTEP, MAXPATHS = 400, 64
M64 = (1 << 64) - 1


# ------------------------------------------------------------------------------------------------ the stop sets (from the text)
def c_expr_to_py(e, s, c):
    e = re.sub(re.escape(s) + r'\s*\[\s*' + re.escape(c) + r'(?:\s*\+\s*\d+)?\s*\]', ' v ', e)
    e = re.sub(r'\*\s*rx_mf\d+_p\b', ' v ', e)
    e = re.sub(r'\(\s*(?:const\s+)?(?:unsigned\s+char|unsigned\s+int|unsigned|uint8_t|uint32_t|uint64_t|size_t|int)\s*\)', ' ', e)
    e = re.sub(r'\b(0x[0-9a-fA-F]+|\d+)[uUlL]+\b', r'\1', e)
    e = e.replace('&&', ' and ').replace('||', ' or ')
    e = re.sub(r'!(?!=)', ' not ', e)
    return e


def stop_sets(ctext):
    """{k: frozenset(stop bytes)} for every walk site of the text; None values for a site whose expression could not be read"""
    out = {}
    tabs = {}
    for m in re.finditer(r'static const unsigned char (rx_mf(\d+)_st)\[256\]\s*=\s*\{([^}]*)\}', ctext):
        vals = [int(x, 0) for x in m.group(3).replace('\n', ' ').split(',') if x.strip()]
        if len(vals) == 256:
            tabs[m.group(2)] = vals
    for m in re.finditer(r'#define RX_MF(\d+)_WV\((\w+), (\w+), (\w+)\)(.*)', ctext):
        k, s, n, c, body = m.groups()
        t = re.search(r'while \(\w+(?: \+ \d+)? < ' + re.escape(n) + r' && !(\w+)\[' + re.escape(s) + r'\[(\w+)(?: \+ \d+)?\]\]\)',
                      body)
        if t and k in tabs:
            out[k] = frozenset(v for v in range(256) if tabs[k][v])
            continue
        w = re.match(r'\s*while \(' + re.escape(c) + r'(?: \+ \d+)? < ' + re.escape(n) + r' && !(.*)\) ' + re.escape(c) +
                     r'\+\+;\s*$', body)
        if not w:
            out[k] = None
            continue
        py = c_expr_to_py(w.group(1), s, c)
        try:
            code = compile(py, 'stop', 'eval')
            out[k] = frozenset(v for v in range(256) if eval(code, {'__builtins__': {}}, {'v': v}))
        except Exception:
            out[k] = None
    return out, tabs


def wt_kind(ctext):
    ts = re.findall(r'#define RX_MF\d+_WT\([^)]*\)\s*(.*)', ctext)
    if not ts:
        return '-'
    return 'one' if all(t.strip() == '(1)' for t in ts) else 'test'


# ------------------------------------------------------------------------------------------------------------ the listing reader
FN_OK = re.compile(r'^_?(rx__search|rx_search)(\.(?:constprop|isra|part)\.\d+)*$')


def parse_objdump(text):
    """{fn: [(addr, mnem, args, labels)]} from `objdump -d --no-show-raw-insn` (GNU or llvm); branch targets are hex addresses"""
    fns, cur = {}, None
    for l in text.split('\n'):
        m = re.match(r'^([0-9a-f]+) <([^>]+)>:\s*$', l)
        if m:
            name = m.group(2)
            cur = name if FN_OK.match(name) else None
            if cur:
                fns[cur] = []
            continue
        if cur is None:
            continue
        m = re.match(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$', l)
        if m:
            a = int(m.group(1), 16)
            mn, args = m.group(2), m.group(3)
            # GNU objdump prefixes (`bnd jmp`, `notrack jmp`, `rep ret`, `data16 cs nopw`)
            while mn in ('bnd', 'notrack', 'rep', 'repz', 'data16', 'cs', 'ds', 'lock') and args:
                p = args.split(None, 1)
                mn, args = p[0], (p[1] if len(p) > 1 else '')
            args = re.sub(r'\s+;.*$', '', args)                       # llvm's comment (arm64: `; =-64`)
            if '%' in args or not re.search(r'\b[wx]\d+\b', args):
                args = re.sub(r'\s+#.*$', '', args)                   # x86 comments; an arm64 `#imm` is kept
            args = re.sub(r'\s*<[^>]*>', '', args).strip()
            fns[cur].append((a, mn, args, ()))
    return fns


def parse_asm(text):
    """{fn: [(index, mnem, args, labels)]} from gcc -S text (x86 AT&T `.L5:` or arm64 Darwin `L5:` labels)"""
    fns, cur, pend = {}, None, []
    for l in text.split('\n'):
        if re.match(r'^\s*\.(cfi_endproc|size)\b', l) and cur:
            cur = None
            continue
        m = re.match(r'^([A-Za-z_.$][\w.$]*):', l)
        if m:
            name = m.group(1)
            if FN_OK.match(name):
                cur = name.lstrip('_') if name.startswith('_rx') else name
                fns[cur] = []
                pend = []
                continue
            if re.match(r'^\.?L\w+$', name) or re.match(r'^L\w+$', name):
                pend.append(name)
                continue
            if cur and not name.startswith('.') and not name.startswith('L'):
                cur = None
            continue
        if cur is None:
            continue
        s = l.split(';')[0] if not l.lstrip().startswith(';') else ''
        s = re.sub(r'\s+//.*$', '', s).strip()
        if not s or s.startswith('.') or s.startswith('#'):
            continue
        p = s.split(None, 1)
        fns[cur].append((len(fns[cur]), p[0], p[1] if len(p) > 1 else '', tuple(pend)))
        pend = []
    return fns


def isa_of(fns):
    for ins in fns.values():
        for _, mn, args, _ in ins:
            if '%' in args or mn in ('movzbl', 'movq', 'movl', 'leaq', 'endbr64', 'retq', 'ret') and '%' in args:
                return 'x86'
            if re.match(r'^[wx]\d+\b', args) or mn in ('ldrb', 'cbz', 'cbnz', 'tbz', 'tbnz', 'movk', 'ccmp', 'csel'):
                return 'arm64'
    return 'x86'


# ----------------------------------------------------------------------------------------------------------------- the machine
class Val:
    __slots__ = ('v', 't')       # v: int (64-bit) or None; t: derived from the subject byte

    def __init__(self, v=None, t=False):
        self.v, self.t = v, t


UNK = Val()
X86REG = {}
for b in ('ax', 'bx', 'cx', 'dx', 'si', 'di', 'bp', 'sp'):
    X86REG['r' + b] = ('r' + b, 64); X86REG['e' + b] = ('r' + b, 32); X86REG[b] = ('r' + b, 16)
for b, lo in (('ax', 'al'), ('bx', 'bl'), ('cx', 'cl'), ('dx', 'dl'), ('si', 'sil'), ('di', 'dil'), ('bp', 'bpl'), ('sp', 'spl')):
    X86REG[lo] = ('r' + b, 8)
for b, hi in (('ax', 'ah'), ('bx', 'bh'), ('cx', 'ch'), ('dx', 'dh')):
    X86REG[hi] = ('r' + b, 'h')
for i in range(8, 16):
    X86REG['r%d' % i] = ('r%d' % i, 64); X86REG['r%dd' % i] = ('r%d' % i, 32)
    X86REG['r%dw' % i] = ('r%d' % i, 16); X86REG['r%db' % i] = ('r%d' % i, 8)
X86REG['rip'] = ('rip', 64)


def sx(v, w):
    v &= (1 << w) - 1
    return v - (1 << w) if v >> (w - 1) & 1 else v


def sub_flags(a, b, w, carry_in=0):
    """flags of a - b at width w: dict Z N C(borrow, x86 sense) V; arm64 C is the inverse of the borrow"""
    m = (1 << w) - 1
    a &= m; b &= m
    r = (a - b - carry_in) & m
    return dict(Z=r == 0, N=bool(r >> (w - 1) & 1), B=a < b + carry_in,
                V=(sx(a, w) - sx(b, w) - carry_in) != sx(r, w)), r


def add_flags(a, b, w):
    m = (1 << w) - 1
    a &= m; b &= m
    r = (a + b) & m
    return dict(Z=r == 0, N=bool(r >> (w - 1) & 1), Cy=a + b > m, V=(sx(a, w) + sx(b, w)) != sx(r, w)), r


def logic_flags(r, w):
    r &= (1 << w) - 1
    return dict(Z=r == 0, N=bool(r >> (w - 1) & 1), B=False, Cy=False, V=False)


# x86 flags kept as Z N CF OF; arm64 as Z N C V (C = no borrow for subtract)
def x86_cc(cc, f):
    if not isinstance(f, dict):
        return None
    Z, N, C, O = f.get('Z'), f.get('N'), f.get('CF'), f.get('OF')
    T = {'e': lambda: Z, 'z': lambda: Z, 'ne': lambda: None if Z is None else not Z, 'nz': lambda: None if Z is None else not Z,
         'b': lambda: C, 'c': lambda: C, 'nae': lambda: C, 'ae': lambda: None if C is None else not C,
         'nb': lambda: None if C is None else not C, 'nc': lambda: None if C is None else not C,
         'be': lambda: None if C is None or Z is None else C or Z, 'na': lambda: None if C is None or Z is None else C or Z,
         'a': lambda: None if C is None or Z is None else not (C or Z), 'nbe': lambda: None if C is None or Z is None else not (C or Z),
         's': lambda: N, 'ns': lambda: None if N is None else not N, 'o': lambda: O, 'no': lambda: None if O is None else not O,
         'l': lambda: None if N is None or O is None else N != O, 'nge': lambda: None if N is None or O is None else N != O,
         'ge': lambda: None if N is None or O is None else N == O, 'nl': lambda: None if N is None or O is None else N == O,
         'le': lambda: None if N is None or O is None or Z is None else Z or N != O,
         'ng': lambda: None if N is None or O is None or Z is None else Z or N != O,
         'g': lambda: None if N is None or O is None or Z is None else not Z and N == O,
         'nle': lambda: None if N is None or O is None or Z is None else not Z and N == O}
    return T[cc]() if cc in T else None


def arm_cc(cc, f):
    if not isinstance(f, dict):
        return None
    Z, N, C, V = f.get('Z'), f.get('N'), f.get('C'), f.get('V')
    if None in (Z, N, C, V):
        return None
    T = {'eq': Z, 'ne': not Z, 'cs': C, 'hs': C, 'cc': not C, 'lo': not C, 'mi': N, 'pl': not N, 'vs': V, 'vc': not V,
         'hi': C and not Z, 'ls': not C or Z, 'ge': N == V, 'lt': N != V, 'gt': not Z and N == V, 'le': Z or N != V,
         'al': True, 'nv': True}
    return T.get(cc)


ARMCC = ('eq', 'ne', 'cs', 'hs', 'cc', 'lo', 'mi', 'pl', 'vs', 'vc', 'hi', 'ls', 'ge', 'lt', 'gt', 'le', 'al')
X86CC = ('o', 'no', 'b', 'c', 'nae', 'ae', 'nb', 'nc', 'e', 'z', 'ne', 'nz', 'be', 'na', 'a', 'nbe', 's', 'ns', 'p', 'pe', 'np',
         'po', 'l', 'nge', 'ge', 'nl', 'le', 'ng', 'g', 'nle')


class Prog:
    """one function's instructions, with successor and branch facts per instruction index"""

    def __init__(self, ins, isa, addressed):
        self.ins, self.isa = ins, isa
        self.at = {}
        if addressed:
            for k, x in enumerate(ins):
                self.at[x[0]] = k
        else:
            for k, x in enumerate(ins):
                for lab in x[3]:
                    self.at[lab] = k
        self.addressed = addressed
        self.kind = [self.classify(k) for k in range(len(ins))]

    def target(self, s):
        s = s.strip()
        if self.addressed:
            m = re.match(r'^(?:0x)?([0-9a-f]+)$', s)
            return self.at.get(int(m.group(1), 16), -1) if m else -1
        return self.at.get(s, -1)

    def classify(self, k):
        """(kind, cond, target_index): kind jcc/jmp/exit/ind/none; target -1 = outside the function"""
        _, mn, args, _ = self.ins[k]
        if self.isa == 'x86':
            m = mn.rstrip('q') if mn in ('retq', 'callq', 'jmpq') else mn
            if m in ('ret', 'call', 'ud2', 'hlt') or m.startswith('call'):
                return ('exit', None, -1)
            if m == 'jmp':
                if args.startswith('*'):
                    return ('ind', None, -1)
                return ('jmp', None, self.target(args))
            if m.startswith('j') and m[1:] in X86CC:
                return ('jcc', m[1:], self.target(args))
            return ('none', None, -1)
        a = [x.strip() for x in split_args(args)]
        if mn in ('ret', 'bl', 'blr', 'brk', 'udf') or mn.startswith('bl') and mn[2:] == '':
            return ('exit', None, -1)
        if mn == 'br':
            return ('ind', None, -1)
        if mn == 'b':
            return ('jmp', None, self.target(a[0]))
        cc = mn[2:] if mn.startswith('b.') else (mn[1:] if mn.startswith('b') and mn[1:] in ARMCC else None)
        if cc:
            return ('jcc', cc, self.target(a[0]))
        if mn in ('cbz', 'cbnz'):
            return ('jcc', mn, self.target(a[1]))
        if mn in ('tbz', 'tbnz'):
            return ('jcc', mn, self.target(a[2]))
        return ('none', None, -1)

    def succ(self, k):
        kd, _, t = self.kind[k]
        nx = k + 1 if k + 1 < len(self.ins) else -1
        if kd == 'exit' or kd == 'ind':
            return []
        if kd == 'jmp':
            return [t] if t >= 0 else []
        if kd == 'jcc':
            return [x for x in (t, nx) if x >= 0]
        return [nx] if nx >= 0 else []


def split_args(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch in '[(':
            depth += 1
        elif ch in '])':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return [x.strip() for x in out]


def is_byte_load(p, k):
    _, mn, args, _ = p.ins[k]
    if p.isa == 'x86':
        a = split_args(args)
        if mn.startswith('movzb') or mn.startswith('movsb') or mn == 'movb':
            return bool(a) and '(' in a[0]
        if mn in ('cmpb', 'testb'):
            return len(a) == 2 and '(' in a[1]
        return False
    return mn in ('ldrb', 'ldrsb', 'ldurb', 'ldursb')


def loops(p):
    """[(T, body set)]: per backward-branch target T holding a byte load in its natural loop"""
    preds = {}
    for k in range(len(p.ins)):
        for s in p.succ(k):
            preds.setdefault(s, []).append(k)
    res = {}
    for k in range(len(p.ins)):
        kd, _, t = p.kind[k]
        if kd in ('jcc', 'jmp') and 0 <= t <= k:
            body, st = {t}, [k]
            while st:
                x = st.pop()
                if x in body:
                    continue
                body.add(x)
                st.extend(preds.get(x, []))
            res.setdefault(t, set()).update(body)
    return [(t, b) for t, b in sorted(res.items()) if any(is_byte_load(p, x) for x in b)]


class Sim:
    """the per-byte path simulation of one function (p) for one byte value v"""

    def __init__(self, p, consts, table):
        self.p, self.consts, self.table = p, consts, table

    # ---- registers
    def rd(self, regs, name, w=None):
        if self.p.isa == 'x86':
            name = name.lstrip('%')
            if name not in X86REG:
                return Val()
            base, rw = X86REG[name]
            x = regs.get(base) or self.consts.get(base) or UNK
            if x.v is None:
                return Val(None, x.t)
            if rw == 'h':
                return Val((x.v >> 8) & 0xff, x.t)
            return Val(x.v & ((1 << rw) - 1), x.t)
        if name in ('xzr', 'wzr'):
            return Val(0)
        m = re.match(r'^([wx])(\d+|sp)$', name)
        if not m:
            return Val()
        x = regs.get(m.group(2)) or self.consts.get(m.group(2)) or UNK
        if x.v is None:
            return Val(None, x.t)
        return Val(x.v & (0xffffffff if m.group(1) == 'w' else M64), x.t)

    def wr(self, regs, name, val):
        if self.p.isa == 'x86':
            name = name.lstrip('%')
            if name not in X86REG:
                return
            base, rw = X86REG[name]
            if rw in (32, 64):
                regs[base] = Val(None if val.v is None else val.v & ((1 << rw) - 1), val.t)
                return
            old = regs.get(base) or self.consts.get(base) or UNK
            if old.v is None or val.v is None:
                regs[base] = Val(None, old.t or val.t)
                return
            if rw == 'h':
                regs[base] = Val((old.v & ~0xff00) | ((val.v & 0xff) << 8), old.t or val.t)
            else:
                m = (1 << rw) - 1
                regs[base] = Val((old.v & ~m) | (val.v & m), old.t or val.t)
            return
        if name in ('xzr', 'wzr'):
            return
        m = re.match(r'^([wx])(\d+|sp)$', name)
        if m:
            regs[m.group(2)] = Val(None if val.v is None else val.v & (0xffffffff if m.group(1) == 'w' else M64), val.t)


def imm(s):
    s = s.strip().lstrip('#$')
    try:
        return int(s, 0)
    except ValueError:
        return None


def x86_width(mn, args):
    a = split_args(args)
    for x in a:
        x = x.strip()
        if x.startswith('%') and x[1:] in X86REG:
            rw = X86REG[x[1:]][1]
            return 8 if rw == 'h' else rw
    suf = mn[-1]
    return {'b': 8, 'w': 16, 'l': 32, 'q': 64}.get(suf, 64)


TAINT = 'TAINT'      # flags unknown AND derived from the byte or from another load: a test, not a bound; forks


def reg_taint(p, sim, regs, k):
    """does instruction k read a register holding a byte-derived or loaded value"""
    _, mn, args, _ = p.ins[k]
    names = re.findall(r'%(\w+)', args) if p.isa == 'x86' else re.findall(r'\b([wx]\d+)\b', args)
    return any(sim.rd(regs, ('%' + r) if p.isa == 'x86' else r).t for r in names)


def addr_taint(p, sim, regs, k):
    """is the address of load k derived from the byte (a table lookup, not the next byte)"""
    _, mn, args, _ = p.ins[k]
    if p.isa == 'x86':
        m = re.search(r'\(([^)]*)\)', args)
        names = ['%' + r for r in re.findall(r'%(\w+)', m.group(1))] if m else []
    else:
        m = re.search(r'\[([^\]]*)\]', args)
        names = re.findall(r'\b([wx]\d+)\b', m.group(1)) if m else []
    return any(sim.rd(regs, r).t for r in names)


def mem_read(p, k):
    _, mn, args, _ = p.ins[k]
    return p.isa == 'x86' and '(' in args and not mn.startswith('lea') and not mn.startswith('nop')


def distances(p, body, T):
    """({k: instructions to the nearest byte load}, {k: instructions to T}) inside the loop body"""
    def bfs(targets):
        preds = {}
        for k in body:
            for x in p.succ(k):
                if x in body:
                    preds.setdefault(x, []).append(k)
        d = {x: 0 for x in targets}
        q = list(targets)
        while q:
            y = q.pop(0)
            for x in preds.get(y, []):
                if x not in d:
                    d[x] = d[y] + 1
                    q.append(x)
        return d
    return bfs([k for k in body if is_byte_load(p, k)]), bfs([T])


def run_paths(p, sim, L, body, v, ends, dist):
    """[(end, taken, instrs, backedges, path tuple, forks, tk)] for byte v: from its load L to the next byte load (ends).
    tk (lane r69br, R-0 item 2) = the KIND of each taken jump in path order, joined by '+' ('-' = none): E = the END test (a
    jcc on flags not derived from the byte: the bound), B = the BYTE test (a jcc the simulator decides from v), T = a jcc on
    byte-derived flags it cannot decide, U = an unconditional jmp/b."""
    out, stack = [], [(L, {}, None, 0, 0, (), (), 0, {}, 0, ())]
    while stack and len(out) < MAXPATHS:
        k, regs, flags, taken, n, back, path, forks, loadkeys, steps, tk = stack.pop()
        while True:
            last = '+'.join(sorted(set(back))) or 'none'
            tks = '+'.join(tk) or '-'
            if steps and k == L and not addr_taint(p, sim, regs, k):
                out.append(('around', taken, n, last, path + (k,), forks, tks)); break
            if k < 0 or k not in body:
                out.append(('exit', taken, n, last, path + (k, -9), forks, tks)); break
            if steps > MAXSTEP:
                out.append(('lost', taken, n, last, path + (-8,), forks, tks)); break
            steps += 1
            path = path + (k,)
            n += 1
            kd, cc, t = p.kind[k]
            if kd == 'exit' or kd == 'ind':
                out.append(('exit', taken, n, last, path + (k, -9), forks, tks)); break
            if kd == 'jmp':
                if 0 <= t <= k:
                    back = back + ('uncond',)
                k, taken, tk = t, taken + 1, tk + ('U',)
                continue
            if kd == 'jcc':
                c = branch_cond(p, sim, regs, flags, k, cc)
                nx = k + 1
                why = 'B'
                if c is None:
                    why = 'T' if (flags == TAINT or reg_taint(p, sim, regs, k)) else 'E'
                    ins_t, ins_n = t in body, nx in body
                    if ins_t and ins_n and not (flags == TAINT or reg_taint(p, sim, regs, k)):
                        # a bound check (unknown, not derived from the byte) with both sides in the loop: the side nearer the
                        # next byte load; a tie forks
                        dt, dn = dist.get(t, 10 ** 6), dist.get(nx, 10 ** 6)
                        if dt != dn:
                            c = dt < dn
                    if c is None and ins_t and ins_n:
                        stack.append((t, dict(regs), flags, taken + 1, n, back + (('cond',) if t <= k else ()), path,
                                      forks + 1, dict(loadkeys), steps, tk + (why,)))
                        k, forks = nx, forks + 1
                        continue
                    if c is None:
                        c = ins_t
                if c:
                    if t <= k:
                        back = back + ('cond',)
                    k, taken, tk = t, taken + 1, tk + (why,)
                else:
                    k = nx
                continue
            pre_t = reg_taint(p, sim, regs, k)
            flags = execute(p, sim, regs, flags, k, v, loadkeys)
            if flags is None and (pre_t or mem_read(p, k)):
                flags = TAINT
            k = k + 1
    return out


def branch_cond(p, sim, regs, flags, k, cc):
    _, mn, args, _ = p.ins[k]
    if p.isa == 'x86':
        return x86_cc(cc, flags)
    a = split_args(args)
    if mn in ('cbz', 'cbnz'):
        x = sim.rd(regs, a[0])
        return None if x.v is None else ((x.v == 0) == (mn == 'cbz'))
    if mn in ('tbz', 'tbnz'):
        x = sim.rd(regs, a[0]); b = imm(a[1])
        return None if x.v is None or b is None else (((x.v >> b) & 1 == 0) == (mn == 'tbz'))
    return arm_cc(cc, flags)


# ---- x86 execution
def x86_mem_addr(sim, regs, s):
    m = re.match(r'^(-?(?:0x)?[0-9a-f]*)\((%\w+)?(?:,(%\w+)(?:,(\d))?)?\)$', s.strip())
    if not m:
        return None, False, None
    d = int(m.group(1), 16) if m.group(1) not in ('', '-') and m.group(1).lstrip('-').startswith('0x') else (
        int(m.group(1)) if m.group(1) not in ('', '-') else 0)
    if m.group(1).startswith('-0x'):
        d = -int(m.group(1)[3:], 16)
    base = sim.rd(regs, m.group(2)) if m.group(2) else Val(0)
    idx = sim.rd(regs, m.group(3)) if m.group(3) else Val(0)
    sc = int(m.group(4) or 1)
    t = base.t or idx.t
    key = (m.group(2), m.group(3), d)
    v = None if base.v is None or idx.v is None else (base.v + idx.v * sc + d) & M64
    return v, t, (key, idx.v if idx.t else None)


def byte_from(sim, regs, addr_t, key, v, loadkeys, regs_key):
    """the value a byte load yields: v for the subject byte (first untainted load, or its reload); the stop table for a
    v-derived address; unknown otherwise"""
    if addr_t:
        idx = key[1]
        if sim.table is not None and idx is not None and 0 <= idx < 256:
            return Val(sim.table[idx], True)
        return Val(None, True)
    if 'subj' not in loadkeys:
        loadkeys['subj'] = regs_key
        return Val(v, True)
    if loadkeys['subj'] == regs_key:
        return Val(v, True)
    return Val(None, True)


def x86_src(sim, regs, s, w, v, loadkeys):
    s = s.strip()
    if s.startswith('$'):
        x = imm(s)
        return Val(None if x is None else x & ((1 << w) - 1))
    if s.startswith('%'):
        return sim.rd(regs, s)
    if '(' in s:
        if w == 8:
            a, t, key = x86_mem_addr(sim, regs, s)
            return byte_from(sim, regs, t, key, v, loadkeys, (key[0], sim_regsnap(sim, regs, key[0])))
        return Val()
    return Val()


def sim_regsnap(sim, regs, key):
    b, i, d = key
    return (d, b and sim.rd(regs, b).v, i and sim.rd(regs, i).v)


def execute(p, sim, regs, flags, k, v, loadkeys):
    return x86_exec(p, sim, regs, flags, k, v, loadkeys) if p.isa == 'x86' else arm_exec(p, sim, regs, flags, k, v, loadkeys)


def x86_exec(p, sim, regs, flags, k, v, loadkeys):
    _, mn, args, _ = p.ins[k]
    a = split_args(args)
    base = mn
    if mn.startswith('nop') or mn in ('endbr64', 'xchg') and a == ['%ax', '%ax'] or mn == 'endbr64' or mn.startswith('prefetch'):
        return flags
    if mn.startswith('movz') or mn.startswith('movs') and mn not in ('movsd', 'movss'):
        sw = 8 if mn[4] == 'b' else 16 if mn[4] == 'w' else 32
        src = x86_src(sim, regs, a[0], sw, v, loadkeys) if '(' in a[0] else sim.rd(regs, a[0])
        if src.v is not None and mn.startswith('movs'):
            src = Val(sx(src.v, sw) & M64, src.t)
        elif src.v is not None:
            src = Val(src.v & ((1 << sw) - 1), src.t)
        sim.wr(regs, a[1], src)
        return flags
    if base in ('mov', 'movb', 'movw', 'movl', 'movq', 'movabs', 'movabsq'):
        w = x86_width(mn, args)
        if '(' in a[1]:
            return flags     # a store
        sim.wr(regs, a[1], x86_src(sim, regs, a[0], w, v, loadkeys))
        return flags
    if base in ('lea', 'leal', 'leaq'):
        addr, t, _ = x86_mem_addr(sim, regs, a[0])
        sim.wr(regs, a[1], Val(addr, t))
        return flags
    w = x86_width(mn, args)
    op = mn[:-1] if mn[-1] in 'bwlq' and mn[:-1] in ('cmp', 'test', 'add', 'sub', 'and', 'or', 'xor', 'inc', 'dec', 'neg', 'not',
                                                       'shr', 'shl', 'sar', 'sal', 'bt', 'rol', 'ror', 'imul', 'adc', 'sbb') else mn
    if op in ('cmp', 'sub', 'add', 'and', 'or', 'xor', 'test', 'adc', 'sbb'):
        s = x86_src(sim, regs, a[0], w, v, loadkeys)
        d = x86_src(sim, regs, a[1], w, v, loadkeys)
        t = s.t or d.t
        if op in ('xor', 'sub', 'sbb') and a[0] == a[1] and op != 'sbb':
            if op in ('xor', 'sub'):
                sim.wr(regs, a[1], Val(0))
                return dict(Z=True, N=False, CF=False, OF=False)
        if s.v is None or d.v is None:
            if op not in ('cmp', 'test') and '(' not in a[1]:
                sim.wr(regs, a[1], Val(None, t))
            return None
        if op in ('cmp', 'sub'):
            f, r = sub_flags(d.v, s.v, w)
            fl = dict(Z=f['Z'], N=f['N'], CF=f['B'], OF=f['V'])
        elif op == 'sbb':
            if not isinstance(flags, dict) or flags.get('CF') is None:
                sim.wr(regs, a[1], Val(None, t)); return None
            f, r = sub_flags(d.v, s.v, w, int(flags['CF']))
            fl = dict(Z=f['Z'], N=f['N'], CF=f['B'], OF=f['V'])
        elif op in ('add', 'adc'):
            ci = 0
            if op == 'adc':
                if not isinstance(flags, dict) or flags.get('CF') is None:
                    sim.wr(regs, a[1], Val(None, t)); return None
                ci = int(flags['CF'])
            f, r = add_flags(d.v, s.v + ci, w)
            fl = dict(Z=f['Z'], N=f['N'], CF=f['Cy'], OF=f['V'])
        else:
            r = (d.v & s.v) if op in ('and', 'test') else (d.v | s.v) if op == 'or' else (d.v ^ s.v)
            r &= (1 << w) - 1
            lf = logic_flags(r, w)
            fl = dict(Z=lf['Z'], N=lf['N'], CF=False, OF=False)
        if op not in ('cmp', 'test') and '(' not in a[1]:
            sim.wr(regs, a[1], Val(r, t))
        return fl
    if op in ('inc', 'dec', 'neg', 'not'):
        d = sim.rd(regs, a[0])
        if d.v is None:
            sim.wr(regs, a[0], Val(None, d.t))
            return None if op != 'not' else flags
        if op == 'inc':
            f, r = add_flags(d.v, 1, w); fl = dict(Z=f['Z'], N=f['N'], CF=(flags if isinstance(flags, dict) else {}).get('CF'), OF=f['V'])
        elif op == 'dec':
            f, r = sub_flags(d.v, 1, w); fl = dict(Z=f['Z'], N=f['N'], CF=(flags if isinstance(flags, dict) else {}).get('CF'), OF=f['V'])
        elif op == 'neg':
            f, r = sub_flags(0, d.v, w); fl = dict(Z=f['Z'], N=f['N'], CF=d.v & ((1 << w) - 1) != 0, OF=f['V'])
        else:
            r, fl = ~d.v & ((1 << w) - 1), flags
        sim.wr(regs, a[0], Val(r, d.t))
        return fl
    if op in ('shr', 'shl', 'sar', 'sal', 'rol', 'ror'):
        if len(a) == 1:
            a = ['$1', a[0]]
        c = x86_src(sim, regs, a[0], 8, v, loadkeys)
        d = sim.rd(regs, a[1])
        if c.v is None or d.v is None:
            sim.wr(regs, a[1], Val(None, c.t or d.t))
            return None
        n = c.v & (63 if w == 64 else 31)
        m = (1 << w) - 1
        x = d.v & m
        if n == 0:
            return flags
        if op == 'shr':
            r, cf = x >> n, (x >> (n - 1)) & 1
        elif op in ('shl', 'sal'):
            r, cf = (x << n) & m, (x >> (w - n)) & 1 if n <= w else 0
        elif op == 'sar':
            r, cf = (sx(x, w) >> n) & m, (sx(x, w) >> (n - 1)) & 1
        elif op == 'rol':
            n %= w; r = ((x << n) | (x >> (w - n))) & m; cf = r & 1
        else:
            n %= w; r = ((x >> n) | (x << (w - n))) & m; cf = (r >> (w - 1)) & 1
        sim.wr(regs, a[1], Val(r, c.t or d.t))
        if op in ('rol', 'ror'):
            return dict(flags if isinstance(flags, dict) else {}, CF=bool(cf))
        lf = logic_flags(r, w)
        return dict(Z=lf['Z'], N=lf['N'], CF=bool(cf), OF=None)
    if op in ('bt',):
        b = x86_src(sim, regs, a[0], w, v, loadkeys)
        d = sim.rd(regs, a[1])
        if b.v is None or d.v is None:
            return None
        return dict(Z=None, N=None, CF=bool((d.v >> (b.v % w)) & 1), OF=None)
    if op in ('imul',) and len(a) >= 2:
        s = x86_src(sim, regs, a[0], w, v, loadkeys)
        if len(a) == 3:
            d = sim.rd(regs, a[1]); dst = a[2]
            s, d = d, s
        else:
            d = sim.rd(regs, a[1]); dst = a[1]
        sim.wr(regs, dst, Val(None if s.v is None or d.v is None else (s.v * d.v) & ((1 << w) - 1), s.t or d.t))
        return None
    if mn.startswith('set') and mn[3:] in X86CC:
        c = x86_cc(mn[3:], flags)
        sim.wr(regs, a[0], Val(None if c is None else int(c), bool(flags is not None)))
        return flags
    if mn.startswith('cmov') and mn[4:].rstrip('lq') in X86CC:
        cc = mn[4:] if mn[4:] in X86CC else mn[4:-1]
        c = x86_cc(cc, flags)
        if c is None:
            sim.wr(regs, a[1], Val(None, True))
        elif c:
            sim.wr(regs, a[1], x86_src(sim, regs, a[0], w, v, loadkeys))
        return flags
    if mn in ('cltq', 'cdqe'):
        x = sim.rd(regs, '%eax')
        sim.wr(regs, '%rax', Val(None if x.v is None else sx(x.v, 32) & M64, x.t))
        return flags
    # anything else: its destination (last operand, a register) becomes unknown, flags unknown
    if a and a[-1].startswith('%'):
        sim.wr(regs, a[-1], Val(None, True))
    return None


# ---- arm64 execution
def arm_operand(sim, regs, a, w):
    """value of operand list a (register, immediate, or shifted/extended register) at width w"""
    if not a:
        return Val()
    x = a[0]
    if imm(x) is not None:
        val = imm(x)
        if len(a) > 1 and a[1].startswith('lsl'):
            val <<= imm(a[1].split()[1])
        return Val(val & ((1 << w) - 1))
    r = sim.rd(regs, x)
    if r.v is None:
        return r
    val = r.v
    if len(a) > 1:
        mod = a[1].split()
        amt = imm(mod[1]) if len(mod) > 1 else 0
        op = mod[0]
        if op == 'lsl':
            val <<= amt
        elif op == 'lsr':
            val >>= amt
        elif op == 'asr':
            val = sx(val, 64 if x[0] == 'x' else 32) >> amt
        elif op in ('uxtb', 'sxtb', 'uxth', 'sxth', 'uxtw', 'sxtw', 'uxtx', 'sxtx'):
            bw = {'b': 8, 'h': 16, 'w': 32, 'x': 64}[op[3]]
            val &= (1 << bw) - 1
            if op[0] == 's':
                val = sx(val, bw)
            val <<= amt or 0
        else:
            return Val(None, r.t)
    return Val(val & ((1 << w) - 1), r.t)


def arm_w(reg):
    return 32 if reg.startswith('w') else 64


def arm_nzcv(sub, a, b, w):
    if sub:
        f, r = sub_flags(a, b, w)
        return dict(Z=f['Z'], N=f['N'], C=not f['B'], V=f['V']), r
    f, r = add_flags(a, b, w)
    return dict(Z=f['Z'], N=f['N'], C=f['Cy'], V=f['V']), r


def arm_mem(sim, regs, s):
    """the address operand text `[xB, xI, ext]` / `[xB, #d]` / `[xB]` -> (addr value, tainted, key, writeback)"""
    m = re.match(r'^\[([^\]]*)\](!?)(?:,\s*(.*))?$', s.strip())
    if not m:
        return None, False, None, None
    parts = split_args(m.group(1))
    base = sim.rd(regs, parts[0])
    off = Val(0)
    if len(parts) > 1:
        off = arm_operand(sim, regs, parts[1:], 64)
    t = base.t or off.t
    addr = None if base.v is None or off.v is None else (base.v + off.v) & M64
    key = (parts[0], parts[1] if len(parts) > 1 else None)
    wb = None
    if m.group(2) == '!':
        wb = (parts[0], addr, t)
    elif m.group(3):
        po = imm(m.group(3))
        wb = (parts[0], None if base.v is None or po is None else (base.v + po) & M64, base.t)
    idx = off.v if off.t else None
    return addr, t, (key, idx, (base.v, None if off.t else off.v)), wb


def arm_exec(p, sim, regs, flags, k, v, loadkeys):
    _, mn, args, _ = p.ins[k]
    a = split_args(args)
    if mn in ('nop', 'hint', 'prfm') or mn.startswith('str') or mn.startswith('stp') or mn.startswith('stur'):
        if mn.startswith('st') and len(a) >= 2 and a[-1].strip().endswith('!') or (mn.startswith('st') and len(a) > 2 and
                                                                                  imm(a[-1]) is not None):
            pass
        return flags
    if mn in ('ldrb', 'ldrsb', 'ldurb', 'ldursb'):
        memtxt = args[args.index('['):]
        addr, t, key, wb = arm_mem(sim, regs, memtxt)
        if key is None:
            sim.wr(regs, a[0], Val()); return flags
        val = byte_from(sim, regs, t, (key[0], key[1]), v, loadkeys, (key[0], key[2]))
        if val.v is not None and mn in ('ldrsb', 'ldursb'):
            val = Val(sx(val.v, 8) & (0xffffffff if a[0][0] == 'w' else M64), val.t)
        if wb:
            sim.wr(regs, 'x' + wb[0][1:] if wb[0][0] in 'wx' else wb[0], Val(wb[1], wb[2]))
        sim.wr(regs, a[0], val)
        return flags
    if mn.startswith('ld'):
        for r in a:
            if re.match(r'^[wx]\d+$', r):
                sim.wr(regs, r, Val())
            if r.startswith('['):
                break
        return flags
    if mn in ('mov', 'movz', 'movn', 'mvn'):
        w = arm_w(a[0])
        s = arm_operand(sim, regs, a[1:], w)
        if mn == 'movn' or mn == 'mvn':
            s = Val(None if s.v is None else ~s.v & ((1 << w) - 1), s.t)
        sim.wr(regs, a[0], s)
        return flags
    if mn == 'movk':
        w = arm_w(a[0])
        old = sim.rd(regs, a[0])
        val = imm(a[1]); sh = imm(a[2].split()[1]) if len(a) > 2 else 0
        if old.v is None or val is None:
            sim.wr(regs, a[0], Val(None, old.t)); return flags
        sim.wr(regs, a[0], Val((old.v & ~(0xffff << sh)) | (val << sh), old.t))
        return flags
    if mn in ('cmp', 'cmn', 'tst'):
        w = arm_w(a[0])
        x = sim.rd(regs, a[0]); y = arm_operand(sim, regs, a[1:], w)
        if x.v is None or y.v is None:
            return None
        if mn == 'tst':
            lf = logic_flags(x.v & y.v, w)
            return dict(Z=lf['Z'], N=lf['N'], C=False, V=False)
        return arm_nzcv(mn == 'cmp', x.v, y.v, w)[0]
    if mn in ('ccmp', 'ccmn'):
        w = arm_w(a[0])
        c = arm_cc(a[3], flags)
        if c is None:
            return None
        if not c:
            nz = imm(a[2])
            return None if nz is None else dict(N=bool(nz & 8), Z=bool(nz & 4), C=bool(nz & 2), V=bool(nz & 1))
        x = sim.rd(regs, a[0]); y = arm_operand(sim, regs, [a[1]], w)
        if x.v is None or y.v is None:
            return None
        return arm_nzcv(mn == 'ccmp', x.v, y.v, w)[0]
    if mn in ('add', 'adds', 'sub', 'subs', 'and', 'ands', 'orr', 'eor', 'bic', 'bics', 'orn', 'eon'):
        w = arm_w(a[0])
        x = sim.rd(regs, a[1]); y = arm_operand(sim, regs, a[2:], w)
        t = x.t or y.t
        if x.v is None or y.v is None:
            sim.wr(regs, a[0], Val(None, t))
            return None if mn.endswith('s') and mn not in ('bics',) or mn in ('adds', 'subs', 'ands', 'bics') else flags
        fl = flags
        if mn in ('add', 'adds', 'sub', 'subs'):
            f, r = arm_nzcv(mn.startswith('sub'), x.v, y.v, w)
            if mn.endswith('s'):
                fl = f
        else:
            yy = y.v if mn not in ('bic', 'bics', 'orn', 'eon') else ~y.v & ((1 << w) - 1)
            r = (x.v & yy) if mn in ('and', 'ands', 'bic', 'bics') else (x.v | yy) if mn in ('orr', 'orn') else (x.v ^ yy)
            r &= (1 << w) - 1
            if mn in ('ands', 'bics'):
                lf = logic_flags(r, w); fl = dict(Z=lf['Z'], N=lf['N'], C=False, V=False)
        sim.wr(regs, a[0], Val(r, t))
        return fl
    if mn in ('lsl', 'lsr', 'asr', 'ror'):
        w = arm_w(a[0])
        x = sim.rd(regs, a[1]); y = arm_operand(sim, regs, [a[2]], w)
        if x.v is None or y.v is None:
            sim.wr(regs, a[0], Val(None, x.t or y.t)); return flags
        n = y.v % w; m = (1 << w) - 1
        r = (x.v << n) & m if mn == 'lsl' else x.v >> n if mn == 'lsr' else (sx(x.v, w) >> n) & m if mn == 'asr' else \
            ((x.v >> n) | (x.v << (w - n))) & m
        sim.wr(regs, a[0], Val(r, x.t or y.t))
        return flags
    if mn in ('ubfx', 'sbfx', 'ubfiz', 'sbfiz', 'uxtb', 'uxth', 'sxtb', 'sxth', 'sxtw'):
        w = arm_w(a[0])
        x = sim.rd(regs, a[1])
        if x.v is None:
            sim.wr(regs, a[0], Val(None, x.t)); return flags
        if mn in ('uxtb', 'uxth', 'sxtb', 'sxth', 'sxtw'):
            bw = {'b': 8, 'h': 16, 'w': 32}[mn[3]]
            r = x.v & ((1 << bw) - 1)
            if mn[0] == 's':
                r = sx(r, bw)
        else:
            lsb, wid = imm(a[2]), imm(a[3])
            if mn in ('ubfx', 'sbfx'):
                r = (x.v >> lsb) & ((1 << wid) - 1)
                if mn == 'sbfx':
                    r = sx(r, wid)
            else:
                r = (x.v & ((1 << wid) - 1))
                if mn == 'sbfiz':
                    r = sx(r, wid)
                r <<= lsb
        sim.wr(regs, a[0], Val(r & ((1 << w) - 1), x.t))
        return flags
    if mn in ('csel', 'csinc', 'csinv', 'csneg', 'cset', 'csetm', 'cinc', 'cinv', 'cneg'):
        w = arm_w(a[0])
        cc = a[-1]
        c = arm_cc(cc, flags)
        if c is None:
            sim.wr(regs, a[0], Val(None, True)); return flags
        if mn in ('cset', 'csetm'):
            r = Val((1 if mn == 'cset' else (1 << w) - 1) if c else 0, True)
        elif mn in ('cinc', 'cinv', 'cneg'):
            x = sim.rd(regs, a[1])
            r = x if not c or x.v is None else Val({'cinc': x.v + 1, 'cinv': ~x.v, 'cneg': -x.v}[mn] & ((1 << w) - 1), x.t)
        else:
            x = sim.rd(regs, a[1]); y = sim.rd(regs, a[2])
            if c:
                r = x
            elif y.v is None:
                r = y
            else:
                r = Val({'csel': y.v, 'csinc': y.v + 1, 'csinv': ~y.v, 'csneg': -y.v}[mn] & ((1 << w) - 1), y.t)
        sim.wr(regs, a[0], r)
        return flags
    if mn in ('neg', 'negs'):
        w = arm_w(a[0]); y = arm_operand(sim, regs, a[1:], w)
        sim.wr(regs, a[0], Val(None if y.v is None else -y.v & ((1 << w) - 1), y.t))
        return None if mn == 'negs' else flags
    if mn in ('mul', 'madd', 'msub'):
        w = arm_w(a[0]); xs = [sim.rd(regs, r) for r in a[1:]]
        if any(x.v is None for x in xs):
            sim.wr(regs, a[0], Val(None, any(x.t for x in xs))); return flags
        r = xs[0].v * xs[1].v
        if mn == 'madd':
            r += xs[2].v
        elif mn == 'msub':
            r = xs[2].v - r
        sim.wr(regs, a[0], Val(r & ((1 << w) - 1), any(x.t for x in xs)))
        return flags
    if a and re.match(r'^[wx]\d+$', a[0]):
        sim.wr(regs, a[0], Val(None, True))
    return None


def consts_of(p):
    """registers written ONLY by constant instructions (mov/movk/movabs of immediates, in order): their values"""
    wr = {}
    for k, (_, mn, args, _) in enumerate(p.ins):
        a = split_args(args)
        if p.isa == 'x86':
            if not a or mn.startswith('j') or mn.startswith('cmp') or mn.startswith('test') or mn.startswith('bt') \
                    or mn.startswith('call') or mn.startswith('ret') or mn.startswith('nop'):
                continue
            d = a[-1]
            if not d.startswith('%') or d[1:] not in X86REG:
                continue
            base, rw = X86REG[d[1:]]
            ok = mn in ('mov', 'movl', 'movq', 'movabs', 'movabsq') and a[0].startswith('$') and rw in (32, 64)
            wr.setdefault(base, []).append((k, ok, imm(a[0]) if ok else None))
        else:
            if not a or not re.match(r'^[wx](\d+)$', a[0]) or mn.startswith('st') or mn in ('cmp', 'cmn', 'tst', 'ccmp', 'ccmn',
                                                                                       'cbz', 'cbnz', 'tbz', 'tbnz') \
                    or mn in ('b', 'bl', 'br', 'blr', 'ret') or mn.startswith('b.') or mn[:1] == 'b' and mn[1:] in ARMCC:
                continue
            if mn in ('ldp', 'ldnp', 'ldpsw') and len(a) > 1 and re.match(r'^[wx]\d+$', a[1]):
                wr.setdefault(a[1][1:], []).append((k, False, None))
            base = a[0][1:]
            if mn in ('mov', 'movz') and len(a) >= 2 and imm(a[1]) is not None:
                val = imm(a[1]) << (imm(a[2].split()[1]) if len(a) > 2 else 0)
                wr.setdefault(base, []).append((k, 'set', val & (0xffffffff if a[0][0] == 'w' else M64)))
            elif mn == 'movn' and imm(a[1]) is not None:
                wr.setdefault(base, []).append((k, 'set', ~imm(a[1]) & (0xffffffff if a[0][0] == 'w' else M64)))
            elif mn == 'movk' and imm(a[1]) is not None:
                wr.setdefault(base, []).append((k, 'k', (imm(a[1]), imm(a[2].split()[1]) if len(a) > 2 else 0)))
            else:
                wr.setdefault(base, []).append((k, False, None))
            # a post/pre-indexed load writes its base too: treated as non-constant
        if p.isa != 'x86':
            for x in a:
                m = re.match(r'^\[(x\d+)', x)
                if m and (x.endswith('!') or (a.index(x) + 1 < len(a) and imm(a[a.index(x) + 1]) is not None)):
                    wr.setdefault(m.group(1)[1:], []).append((k, False, None))
    out = {}
    for base, ws in wr.items():
        if p.isa == 'x86':
            vals = {v for _, ok, v in ws if ok}
            if all(ok for _, ok, _ in ws) and len(vals) == 1:
                out[base] = Val(vals.pop())
            continue
        if any(ok is False for _, ok, _ in ws):
            continue
        cur, okk = None, True
        for _, kind, val in sorted(ws):
            if kind == 'set':
                if cur is not None and cur != val and okk:
                    okk = False
                cur = val if cur is None else cur
                if cur != val:
                    okk = False
            elif cur is not None:
                imm16, sh = val
                cur = (cur & ~(0xffff << sh)) | (imm16 << sh)
        if okk and cur is not None and sum(1 for _, kd, _ in ws if kd == 'set') == 1:
            out[base] = Val(cur)
    return out


# -------------------------------------------------------------------------------------------------------------- reading one arm
def read_fns(fns, isa, addressed, stops, tabs):
    """{site: {v: (taken, instrs, lastedge)}} over the loops realizing each site, plus loop notes"""
    res, notes = {}, []
    for name, ins in sorted(fns.items()):
        if not ins:
            continue
        p = Prog(ins, isa, addressed)
        cs = consts_of(p)
        for T, body in loops(p):
            per = {}
            for k, st in stops.items():
                if st is None:
                    continue
                sim = Sim(p, cs, tabs.get(k) and [1 if x else 0 for x in tabs[k]])
                ends = sorted(x for x in body if is_byte_load(p, x))
                dist = distances(p, body, T)[0]
                nonstop = [v for v in range(256) if v not in st]
                if not nonstop:
                    continue
                for L in ends:
                    paths = {v: run_paths(p, sim, L, body, v, set(ends), dist) for v in range(256)}
                    if not all(paths[v] and all(e == 'around' for e, *_ in paths[v]) for v in nonstop):
                        continue
                    seqs = {pp[4] for v in nonstop for pp in paths[v]}
                    if any(pp[4] in seqs for v in st for pp in paths[v]):
                        continue
                    break
                else:
                    continue
                per[k] = {v: max((pp[1], pp[2], pp[3], pp[6]) for pp in paths[v]) for v in nonstop}
                per[k]['forks'] = max(pp[5] for v in nonstop for pp in paths[v])
            for k, d in per.items():
                forks = d.pop('forks')
                cur = res.setdefault(k, {})
                for v, x in d.items():
                    cur[v] = max(cur.get(v, x), x)
                notes.append('%s:%s@%s site%s forks%d' % (name, len(ins), T, k, forks))
            if not per:
                notes.append('%s@%s unmatched' % (name, T))
    return res, notes


def listing_of(mode, d, arm, i, cc, objdump, cflags, work):
    """(fns, isa, addressed) or None"""
    cfile = os.path.join(d, 'c', arm, i + '.c')
    if mode == 'so':
        so = os.path.join(d, 'so', '%s.%s.0.so' % (i, arm))
        if not os.path.exists(so):
            return None
        t = subprocess.run([objdump, '-d', '--no-show-raw-insn', so], capture_output=True, text=True).stdout
        fns = parse_objdump(t)
        return fns, isa_of(fns), True
    if not os.path.exists(cfile):
        return None
    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, '%s.%s%s' % (i, arm, '.s' if mode == 's' else '.o'))
    cmd = shlex.split(cc) + ['-O2', '-w', '-fPIC', '-S' if mode == 's' else '-c', '-I', os.path.dirname(cfile)] + \
        shlex.split(cflags) + ['-o', out, cfile]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write('compile failed: %s\n%s' % (' '.join(cmd), r.stderr[-400:]))
        return None
    if mode == 's':
        fns = parse_asm(open(out, encoding='latin-1').read())
        return fns, isa_of(fns), False
    t = subprocess.run([objdump, '-d', '--no-show-raw-insn', out], capture_output=True, text=True).stdout
    fns = parse_objdump(t)
    return fns, isa_of(fns), True


def fig(d):
    """the row figure of one arm and site: (j, nj, i, edges)"""
    if not d:
        return None
    j = max(x[0] for x in d.values())
    nj = sum(1 for x in d.values() if x[0] == j)
    i = max(x[1] for x in d.values() if x[0] == j)
    edges = '/'.join(sorted({x[2] for x in d.values()}))
    return j, nj, i, edges


def tkfig(d):
    """lane r69br: the taken-branch kinds of one arm and site over its non-stop bytes: (text, shape).
    text = each signature with its byte count, most bytes first (`E(251/251)`, `B+U(200/251);E+U(51/251)`);
    shape = END when no non-stop byte takes a byte test (B/T) and some take the end test, BYTE when every taken conditional of
    every non-stop byte is a byte test, BOTH when some byte takes both kinds or the bytes differ, NONE when no byte takes a
    conditional (only U or nothing)."""
    if not d:
        return '-', '-'
    from collections import Counter
    c = Counter(x[3] for x in d.values())
    tot = len(d)
    text = ';'.join('%s(%d/%d)' % (sg, n, tot) for sg, n in sorted(c.items(), key=lambda z: (-z[1], z[0])))
    hasE = {sg: 'E' in sg.split('+') for sg in c}
    hasB = {sg: any(k in ('B', 'T') for k in sg.split('+')) for sg in c}
    if not any(hasE.values()) and not any(hasB.values()):
        shape = 'NONE'
    elif not any(hasB.values()):
        shape = 'END'
    elif not any(hasE.values()) and all(hasB.values()):
        shape = 'BYTE'
    else:
        shape = 'BOTH'
    return text, shape


def fmt(f, total):
    return '-' if f is None else 'j=%d(%d/%d) i=%d b=%s' % (f[0], f[1], total, f[2], f[3])


def row(i, arms, texts, wtcol):
    """print one row; returns its verdict word"""
    if any(a is None for a in arms):
        print('%s\tUNREAD\t%s' % (i, ' '.join(a for a, x in zip('ON', arms) if x is None)))
        return 'unread', None
    ctext_o, ctext_n = texts
    so, _ = stop_sets(ctext_o) if ctext_o else ({}, {})
    sn, _ = stop_sets(ctext_n) if ctext_n else ({}, {})
    wt = wt_kind(ctext_n or '') if ctext_n and wt_kind(ctext_n) != '-' else wtcol
    if not so and not sn:
        print('%s\t%s\tNOWALK' % (i, wt))
        return 'nowalk', wt
    words, backN, shapes = [], set(), []
    for k in sorted(set(so) | set(sn)):
        ro, rn = arms[0][0].get(k), arms[1][0].get(k)
        st = sn.get(k) or so.get(k) or frozenset()
        tot = 256 - len(st)
        fo, fn = fig(ro), fig(rn)
        if (sn.get(k) if ctext_n else so.get(k)) is None:
            w = 'UNPARSED'
        elif fo is None or fn is None:
            w = 'UNMATCHED'
        else:
            worse = sum(1 for v in rn if v in ro and rn[v][0] > ro[v][0])
            better = sum(1 for v in rn if v in ro and rn[v][0] < ro[v][0])
            w = 'BAR FAIL' if fn[0] > fo[0] else 'FAILV' if worse else 'ok'
            w += ' worse=%d better=%d' % (worse, better)
            backN.update(x[2] for x in rn.values())
        (to, ho), (tn, hn) = tkfig(ro), tkfig(rn)
        shapes.append((k, ho, hn))
        print('%s\t%s\tsite%s\tO %s\tN %s\t%s\tOtk=%s %s\tNtk=%s %s' % (i, wt, k, fmt(fo, tot), fmt(fn, tot), w, ho, to, hn, tn))
        words.append(w.split(' worse')[0])
    for a, (_, notes) in zip('ON', arms):
        if any('unmatched' in x for x in notes):
            print('%s\t#\t%s loops: %s' % (i, a, ' '.join(notes)))
    v = 'fail' if 'BAR FAIL' in words else 'failv' if 'FAILV' in words else 'unmatched' if 'UNMATCHED' in words or \
        'UNPARSED' in words else 'ok'
    return v, (wt, backN, shapes)


def one_row(x):
    try:
        return one_row_(x)
    except Exception as e:     # one unreadable row never hides the others
        return '%s\tERROR\t%s: %s\n' % (x[0], type(e).__name__, e), 'unread', None


def one_row_(x):
    import io, contextlib
    i, wtcol, spec, cfl, mode, cc, objdump, work = x
    arms, texts = [], []
    for side, (d, arm), cf in zip('ON', spec, cfl):
        cfile = os.path.join(d, 'c', arm, i + '.c')
        ctext = open(cfile, encoding='latin-1').read() if os.path.exists(cfile) else None
        texts.append(ctext)
        L = listing_of(mode, d, arm, i, cc, objdump, cf, os.path.join(work, side + '-' + arm))
        if L is None:
            arms.append(None); continue
        st, tabs = stop_sets(ctext) if ctext else ({}, {})
        arms.append(read_fns(L[0], L[1], L[2], st, tabs))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        v, extra = row(i, arms, texts, wtcol)
    return buf.getvalue(), v, extra


def main(argv):
    mode, cc, objdump, cfo, cfn, work, jobs = None, 'gcc-16', 'objdump', '', '', None, 4
    pos = []
    it = iter(argv)
    for x in it:
        if x == '--mode':
            mode = next(it)
        elif x == '--cc':
            cc = next(it)
        elif x == '--objdump':
            objdump = next(it)
        elif x == '--cflags-O':
            cfo = next(it)
        elif x == '--cflags-N':
            cfn = next(it)
        elif x == '--work':
            work = next(it)
        elif x == '-j':
            jobs = int(next(it))
        else:
            pos.append(x)
    if len(pos) < 3:
        sys.exit(__doc__)
    spec = []
    for s, dflt in zip(pos[:2], ('O', 'N')):
        d, _, arm = s.partition(':')
        spec.append((d, arm or dflt))
    if mode is None:
        mode = 'so' if os.path.isdir(os.path.join(spec[0][0], 'so')) else 's'
    work = work or tempfile.mkdtemp(prefix='jumps_all.')
    ids, where = [], {}
    for t in pos[2:]:
        for l in open(t, encoding='latin-1'):
            f = l.rstrip('\n').split('\t')
            if f and f[0] and f[0] != 'id':
                ids.append((f[0], f[11] if len(f) > 11 else '-'))
                # lane r69br: the row's set (the list's file name) and class (column 13 `cls`, else z when d = w = 0)
                cls = f[12] if len(f) > 12 and f[12] else ('z' if len(f) > 9 and f[8] == '0' and f[9] == '0' else 'wd')
                where[f[0]] = (os.path.basename(t).rsplit('.', 1)[0], cls)
    print('# jumps_all: mode %s O=%s:%s N=%s:%s cc=%s cflags-O=%r cflags-N=%r rows %d' % (
        mode, spec[0][0], spec[0][1], spec[1][0], spec[1][1], cc if mode != 'so' else objdump, cfo, cfn, len(ids)))
    tot = dict(rows=0, read=0, fail=0, failv=0, ok=0, unmatched=0, unread=0, nowalk=0)
    wtu = [0, 0]
    from concurrent.futures import ProcessPoolExecutor
    args = [(i, wtcol, spec, (cfo, cfn), mode, cc, objdump, work) for i, wtcol in ids]
    with ProcessPoolExecutor(jobs) as ex:
        results = list(ex.map(one_row, args))
    from collections import Counter
    tkc = Counter()
    for (i, _), (text, v, extra) in zip(ids, results):
        if isinstance(extra, tuple) and len(extra) > 2:
            for k, ho, hn in extra[2]:
                tkc[where[i] + (ho, hn)] += 1
        sys.stdout.write(text)
        tot['rows'] += 1
        tot[v] += 1
        if v != 'unread':
            tot['read'] += 1
        if extra and extra[0] == 'test':
            wtu[0] += 1
            wtu[1] += 'uncond' in extra[1]
        sys.stdout.flush()
    # lane r69br (R-0 items 2/3): row-sites by set, class and the (O, N) taken-branch shape (END / BYTE / BOTH / NONE, `-` unread)
    for (st, cls, ho, hn), n in sorted(tkc.items()):
        print('jumps_all tk: set %s cls %s O=%s N=%s sites %d' % (st, cls, ho, hn, n))
    for side, ix in (('O', 2), ('N', 3)):
        for st, cls in sorted({k[:2] for k in tkc}):
            c = Counter()
            for k, n in tkc.items():
                if k[:2] == (st, cls):
                    c[k[ix]] += n
            print('jumps_all tk: %s set %s cls %s %s' % (side, st, cls, ' '.join('%s=%d' % x for x in sorted(c.items()))))
    print('jumps_all: COMPLETE rows %(rows)d read %(read)d fail %(fail)d failv %(failv)d ok %(ok)d unmatched %(unmatched)d '
          'unread %(unread)d nowalk %(nowalk)d' % tot + ' | wt-test rows %d N-uncond %d' % tuple(wtu))
    return 0


# ----------------------------------------------------------------------------------------------------------------- the selftest
PLANT_C = '''#define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) while (rx_mf1_c < rx_mf1_n && !(((rx_mf1_s[rx_mf1_c] >= 66 && rx_mf1_s[rx_mf1_c] <= 71) || rx_mf1_s[rx_mf1_c] == 97 || rx_mf1_s[rx_mf1_c] == 103))) rx_mf1_c++;
#define RX_MF1_WT(rx_mf1_s, rx_mf1_n, rx_mf1_c) (1)
'''
PLANT_TAB_C = ('static const unsigned char rx_mf1_st[256] = { ' + ', '.join('1' if v in (66, 103) else '0' for v in range(256)) +
               ' };\n#define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) { size_t rx_mf1_k = rx_mf1_c; while (rx_mf1_k < rx_mf1_n && '
               '!rx_mf1_st[rx_mf1_s[rx_mf1_k]]) rx_mf1_k++; rx_mf1_c = rx_mf1_k; } \n')
# arm64, gcc -S (Darwin): z0098's O and N loops as r69zwhy read them (listings/z0098.txt), the mask built by mov/movk
ARM_O = '''_rx__search:
\tcmp\tx2, x1
\tbhi\tL2
\tmov\tx5, -64
\tmovk\tx5, 0x7fff, lsl 16
\tmovk\tx5, 0xffdf, lsl 32
\tbcc\tL3
\tb\tL2
L5:
\tadd\tx2, x2, 1
\tcmp\tx1, x2
\tbeq\tL2
L3:
\tldrb\tw4, [x0, x2]
\tsub\tw4, w4, #66
\tand\tw4, w4, 255
\tcmp\tw4, 37
\tbhi\tL5
\tasr\tx4, x5, x4
\ttbnz\tx4, 0, L5
\tcmp\tx1, x2
\tbls\tL2
\tmov\tw0, 1
\tret
L2:
\tmov\tw0, 0
\tret
'''
ARM_N = '''_rx__search:
\tcmp\tx2, x1
\tbhi\tL12
\tmov\tx6, -64
\tadd\tx2, x0, x2
\tmovk\tx6, 0x7fff, lsl 16
\tadd\tx5, x0, x1
\tmovk\tx6, 0xffdf, lsl 32
\tcmp\tx2, x5
\tbcs\tL12
L13:
\tldrb\tw4, [x2]
\tsub\tw4, w4, #66
\tand\tw4, w4, 255
\tcmp\tw4, 37
\tbhi\tL15
\tasr\tx4, x6, x4
\ttbz\tx4, 0, L16
L15:
\tadd\tx2, x2, 1
\tcmp\tx5, x2
\tbne\tL13
L12:
\tmov\tw0, 0
\tret
L16:
\tsub\tx2, x2, x0
\tcmp\tx1, x2
\tbls\tL12
\tmov\tw0, 1
\tret
'''
# x86, objdump -d --no-show-raw-insn: the same two shapes written by hand (compare chain, no bit test)
X86_O = '''0000000000001100 <rx__search>:
    1100:\tcmp    %rsi,%rdx
    1103:\tja     1140 <rx__search+0x40>
    1105:\tjb     1118 <rx__search+0x18>
    1107:\tjmp    1140 <rx__search+0x40>
    1110:\tadd    $0x1,%rdx
    1114:\tcmp    %rdx,%rsi
    1117:\tje     1140 <rx__search+0x40>
    1118:\tmovzbl (%rdi,%rdx,1),%eax
    111c:\tlea    -0x42(%rax),%ecx
    111f:\tcmp    $0x5,%cl
    1122:\tjbe    1130 <rx__search+0x30>
    1124:\tcmp    $0x61,%al
    1126:\tje     1130 <rx__search+0x30>
    1128:\tcmp    $0x67,%al
    112a:\tjne    1110 <rx__search+0x10>
    1130:\tmov    $0x1,%eax
    1135:\tret
    1140:\txor    %eax,%eax
    1142:\tret
'''
X86_N = '''0000000000001100 <rx__search>:
    1100:\tcmp    %rsi,%rdx
    1103:\tja     1140 <rx__search+0x40>
    1105:\tlea    (%rdi,%rdx,1),%rax
    1109:\tadd    %rdi,%rsi
    110c:\tcmp    %rsi,%rax
    110f:\tjae    1140 <rx__search+0x40>
    1111:\tmovzbl (%rax),%edx
    1114:\tlea    -0x42(%rdx),%ecx
    1117:\tcmp    $0x5,%cl
    111a:\tjbe    1130 <rx__search+0x30>
    111c:\tcmp    $0x61,%dl
    111f:\tje     1130 <rx__search+0x30>
    1121:\tcmp    $0x67,%dl
    1124:\tje     1130 <rx__search+0x30>
    1126:\tadd    $0x1,%rax
    112a:\tcmp    %rax,%rsi
    112d:\tjne    1111 <rx__search+0x11>
    112f:\tnop
    1130:\tmov    $0x1,%eax
    1135:\tret
    1140:\txor    %eax,%eax
    1142:\tret
'''
# N with its step AFTER the test and the "not a stop" exit of the first compare JUMPING to it (the 2-taken shape on x86)
X86_N2 = '''0000000000001100 <rx__search>:
    1100:\tcmp    %rsi,%rdx
    1103:\tja     1140 <rx__search+0x40>
    1105:\tlea    (%rdi,%rdx,1),%rax
    1109:\tadd    %rdi,%rsi
    110c:\tcmp    %rsi,%rax
    110f:\tjae    1140 <rx__search+0x40>
    1111:\tmovzbl (%rax),%edx
    1114:\tlea    -0x42(%rdx),%ecx
    1117:\tcmp    $0x5,%cl
    111a:\tjbe    1150 <rx__search+0x50>
    111c:\tcmp    $0x67,%dl
    111f:\tja     1128 <rx__search+0x28>
    1121:\tje     1150 <rx__search+0x50>
    1123:\tcmp    $0x61,%dl
    1126:\tje     1150 <rx__search+0x50>
    1128:\tadd    $0x1,%rax
    112c:\tcmp    %rax,%rsi
    112f:\tjne    1111 <rx__search+0x11>
    1131:\tjmp    1140 <rx__search+0x40>
    1140:\txor    %eax,%eax
    1142:\tret
    1150:\tmov    $0x1,%eax
    1155:\tret
'''
# x86 gcc -S text (Linux AT&T, `.L` labels, decimal displacements): N2's shape again, as gcc -S writes it
X86_N2_S = '''	.text
	.type	rx__search, @function
rx__search:
.LFB6:
	.cfi_startproc
	cmpq	%rsi, %rdx
	ja	.L3
	leaq	(%rdi,%rdx), %rax
	addq	%rdi, %rsi
	cmpq	%rsi, %rax
	jnb	.L3
.L5:
	movzbl	(%rax), %edx
	leal	-66(%rdx), %ecx
	cmpb	$5, %cl
	jbe	.L4
	cmpb	$103, %dl
	ja	.L6
	je	.L4
	cmpb	$97, %dl
	je	.L4
.L6:
	addq	$1, %rax
	cmpq	%rax, %rsi
	jne	.L5
.L3:
	xorl	%eax, %eax
	ret
.L4:
	movl	$1, %eax
	ret
	.cfi_endproc
	.size	rx__search, .-rx__search
'''
# a table walk (arm64): the stop table indexed by the byte
ARM_TAB = '''_rx__search:
\tadrp\tx6, _rx_mf1_st@PAGE
\tadd\tx6, x6, _rx_mf1_st@PAGEOFF
\tcmp\tx2, x1
\tbcs\tL2
L3:
\tldrb\tw4, [x0, x2]
\tldrb\tw4, [x6, w4, uxtw]
\tcbnz\tw4, L4
\tadd\tx2, x2, 1
\tcmp\tx1, x2
\tbne\tL3
L2:
\tmov\tw0, 0
\tret
L4:
\tmov\tw0, 1
\tret
'''


def selftest():
    n = bad = 0

    def chk(name, got, want):
        nonlocal n, bad
        n += 1
        ok = got == want
        bad += not ok
        print('selftest %-34s want %-28s got %-28s %s' % (name, want, got, 'ok' if ok else 'FAIL'))

    st, _ = stop_sets(PLANT_C)
    chk('stop set from the C text', sorted(st['1']), [66, 67, 68, 69, 70, 71, 97, 103])
    st2, tabs2 = stop_sets(PLANT_TAB_C)
    chk('stop set from a table', sorted(st2['1']), [66, 103])

    def arm(text, addressed, isa, c):
        fns = parse_objdump(text) if addressed else parse_asm(text)
        s, t = stop_sets(c)
        return read_fns(fns, isa, addressed, s, t)

    def verdict(o, nn, c):
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            v, _ = row('p', [o, nn], [c, c], 'one')
        return v, buf.getvalue().strip()

    ao, an = arm(ARM_O, False, 'arm64', PLANT_C), arm(ARM_N, False, 'arm64', PLANT_C)
    fo, fn = fig(ao[0].get('1')), fig(an[0].get('1'))
    chk('arm64 O: 1 taken a non-stop byte', fo and fo[0], 1)
    chk('arm64 N: 2 taken (out-of-window bytes)', fn and (fn[0], fn[1]), (2, 256 - 8 - 30))
    chk('arm64 O back edge', fo and fo[3], 'cond')
    chk('arm64 O/N verdict', verdict(ao, an, PLANT_C)[0], 'fail')
    chk('arm64 O/O verdict', verdict(ao, ao, PLANT_C)[0], 'ok')
    xo, xn, xn2 = (arm(t, True, 'x86', PLANT_C) for t in (X86_O, X86_N, X86_N2))
    f1, f2, f3 = fig(xo[0].get('1')), fig(xn[0].get('1')), fig(xn2[0].get('1'))
    chk('x86 O: 1 taken, back edge cond', f1 and (f1[0], f1[3]), (1, 'cond'))
    chk('x86 N fall-through test: 1 taken', f2 and f2[0], 1)
    chk('x86 N2 step-after-test: 2 taken', f3 and f3[0], 2)
    chk('x86 O/N verdict (equal)', verdict(xo, xn, PLANT_C)[0], 'ok')
    chk('x86 O/N2 verdict (planted 2-jump)', verdict(xo, xn2, PLANT_C)[0], 'fail')
    chk('x86 N2 bytes at 2 taken, their instrs', f3 and (f3[1], f3[2]), (152, 9))
    xs = arm(X86_N2_S, False, 'x86', PLANT_C)
    f4 = fig(xs[0].get('1'))
    chk('x86 gcc -S N2: 2 taken, 152 bytes', f4 and (f4[0], f4[1], f4[2]), (2, 152, 9))
    chk('x86 gcc -S O/N2 verdict', verdict(xo, xs, PLANT_C)[0], 'fail')
    at = arm(ARM_TAB, False, 'arm64', PLANT_TAB_C)
    ft = fig(at[0].get('1'))
    chk('arm64 table walk: 1 taken, 254 bytes', ft and (ft[0], ft[1]), (1, 254))
    # lane r69br (R-0 item 2): WHICH branch is the taken one. X86_O's non-stop byte jumps back by its last BYTE test (`jne
    # 1110`, the step before the head); X86_N's byte tests fall through and its END test (`jne 1111`) is the back edge;
    # X86_N2's bytes above 0x67 take a byte test forward (`ja 1128`) AND the end test; the table walk takes only its end test.
    tko, tkn, tkn2, tkt = tkfig(xo[0].get('1')), tkfig(xn[0].get('1')), tkfig(xn2[0].get('1')), tkfig(at[0].get('1'))
    chk('tk x86 O: the byte test taken', tko, ('B(248/248)', 'BYTE'))
    chk('tk x86 N: the end test taken', tkn, ('E(248/248)', 'END'))
    chk('tk x86 N2: byte+end on 152 bytes', tkn2, ('B+E(152/248);E(96/248)', 'BOTH'))
    chk('tk arm64 table: the end test taken', tkt[1], 'END')
    chk('tk arm64 O: the byte test taken', tkfig(ao[0].get('1'))[1], 'BYTE')
    chk('tk row line carries Otk/Ntk', 'Otk=BYTE' in verdict(xo, xn, PLANT_C)[1] and 'Ntk=END' in verdict(xo, xn, PLANT_C)[1], True)
    print('selftest: %d of %d %s' % (n - bad, n, 'PASS' if not bad else 'FAIL'))
    return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    sys.exit(main(sys.argv[1:]))
