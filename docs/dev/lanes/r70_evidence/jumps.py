"""r70 jumps: taken jumps a byte in the landmark walk's byte loop, read STATICALLY from the compiler's assembly (the Mac has no
perf counters; loopstep's cnt.c counted them on Linux).

  python3 -I jumps.py FILE.s FILE.c [PREFIX]   -> FILE  probes  jumps-a-byte  loops   (or `?` and the reason)

FILE.s is compiled WITH -g (debug info does not change gcc's or clang's code, only adds `.loc` lines), so every instruction
carries the source line it came from. THE WALK'S LINE is the one line of FILE.c holding `!<PREFIX>_landmark_bytes[subject[`
(the kit's text: `while (C) lo++;`, or `if (C) do lo++; while (C);`). A PROBE is the walk line's table read: a byte read
indexed by the byte the walk line read at most six instructions before it (arm64 `ldrb` chained on an `ldrb`; x86 `cmpb`/`testb`/`movzb` whose
address holds the register a `movzb` just loaded). The branch on the probe's value is found (arm64 cbz/cbnz on it; x86
je/jne after the cmp/test) and its MISS side taken (the byte is no landmark). From there a 0-1 search over instructions (a
taken branch costs 1, a fall-through 0; at most MAXLEN instructions) finds the cheapest way to a probe. Following each
probe to its cheapest next probe gives the steady loops; a loop's taken jumps over its probes are its jumps a byte, the
miss branch counted where it is taken. Exits (ret, indirect jumps) end a path.
Labels: Mach-O `L..`/`LBB..`, ELF `.L..`. Syntax: arm64 (gcc, clang) and x86-64 AT&T (gcc, clang)."""
import heapq, os, re, sys

MAXLEN = 24
LABEL = re.compile(r'^([A-Za-z_.$][\w.$]*):')
LOC = re.compile(r'^\.loc\s+(\d+)\s+(\d+)')
FILE = re.compile(r'^\.file\s+(\d+)\s+(.*)')


def walk_line(cfile, prefix):
    return [i + 1 for i, l in enumerate(open(cfile, encoding='latin-1')) if '!%s_landmark_bytes[subject[' % prefix in l]


def parse(path, cbase):
    """instructions (op, args, source line or 0) and labels"""
    ins, labels, files, cur = [], {}, set(), 0
    for line in open(path, encoding='latin-1'):
        s = line.strip()
        m = FILE.match(s)
        if m:
            names = re.findall(r'"([^"]*)"', m[2])
            if any(os.path.basename(n) == cbase for n in names):
                files.add(m[1])
            continue
        m = LOC.match(s)
        if m:
            cur = int(m[2]) if m[1] in files else 0
            continue
        s = re.split(r'\s(?:##|//|;)|^\s*(?:##|//|;)|\t#', line.rstrip('\n'))[0].strip()
        if not s:
            continue
        m = LABEL.match(s)
        if m:
            labels[m[1]] = len(ins)
            continue
        if s.startswith('.'):
            continue
        op, _, rest = s.partition('\t') if '\t' in s else s.partition(' ')
        ins.append((op.strip(), rest.strip(), cur))
    return ins, labels


def is_x86(ins):
    return any('%' in a for op, a, _ in ins[:400])


def branch(op, args, x86):
    """(kind, target): kind in {'u' unconditional, 'c' conditional, 'x' exit, None}"""
    if x86:
        if op in ('jmp', 'jmpq'):
            return ('x', None) if '*' in args else ('u', args)
        if op.startswith('j'):
            return 'c', args
        if op.startswith('ret') or op in ('ud2', 'hlt'):
            return 'x', None
        return None, None
    if op == 'b':
        return 'u', args
    if op in ('br', 'ret', 'brk'):
        return 'x', None
    if op in ('cbz', 'cbnz', 'tbz', 'tbnz'):
        return 'c', args.split(',')[-1].strip()
    if re.fullmatch(r'b\.?(eq|ne|cs|hs|cc|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)', op):
        return 'c', args
    return None, None


def low(r):
    """arm64 w<n>/x<n> name one register; x86 %e??/%r?? likewise (enough for byte loads)"""
    r = r.strip()
    if re.fullmatch(r'[wx]\d+', r):
        return 'x' + r[1:]
    m = re.fullmatch(r'%r(\d+)[dwb]?', r)
    if m:
        return '%r' + m[1]
    m = re.fullmatch(r'%[er]?([a-d]x|si|di|bp|sp)', r)
    return '%r' + m[1] if m else r


def probes(ins, lines, x86):
    out = []
    for i, (op, a, ln) in enumerate(ins):
        if ln not in lines:
            continue
        prev = [ins[j] for j in range(max(0, i - 6), i) if ins[j][2] in lines]
        if x86:
            m = re.search(r'\(([^()]*)\)', a)
            if not m or not op.startswith(('cmpb', 'testb', 'movzb')):
                continue
            regs = {low(r) for r in m[1].split(',') if r.strip()}
            if any(o.startswith('movzb') and low(b.split(',')[-1]) in regs for o, b, _ in prev):
                out.append(i)
        else:
            m = re.match(r'([wx]\d+),\s*\[(x\d+|sp),\s*([wx]\d+)', a)
            if op != 'ldrb' or not m:
                continue
            if any(o == 'ldrb' and low(b.split(',')[0]) in (low(m[2]), low(m[3])) for o, b, _ in prev):
                out.append(i)
    return out


def miss_edge(ins, labels, i, x86):
    """(index the miss goes to, cost of getting there) from probe i, or a reason string"""
    op, a, _ = ins[i]
    reg = None if (x86 and op.startswith(('cmp', 'test'))) else low(a.split(',')[-1] if x86 else a.split(',')[0])
    for j in range(i + 1, min(i + 5, len(ins))):
        o, b, _ = ins[j]
        if x86 and reg and o.startswith(('test', 'cmp')) and reg in {low(r) for r in b.split(',')}:
            reg = None
            continue
        k, t = branch(o, b, x86)
        if k == 'c':
            if x86:
                if reg is not None:
                    return 'branch %s before a test of the probed value' % o
                if o in ('je', 'jz'):
                    return labels[t], 1
                if o in ('jne', 'jnz'):
                    return j + 1, 0
                return 'probe branch %s' % o
            if o in ('cbz', 'cbnz') and low(b.split(',')[0]) == reg:
                return (labels[t], 1) if o == 'cbz' else (j + 1, 0)
            return 'branch %s %s after probe' % (o, b)
        if k:
            return 'unconditional %s after probe' % o
    return 'no branch after probe'


def next_probe(ins, labels, start, cost0, pset, x86):
    """0-1 search from `start` to the cheapest probe within MAXLEN instructions: (probe, cost) or None"""
    best = {}
    h = [(cost0, 0, start)]
    while h:
        c, n, i = heapq.heappop(h)
        if i in pset:
            return i, c
        if i >= len(ins) or n > MAXLEN or best.get(i, 1 << 30) <= c:
            continue
        best[i] = c
        k, t = branch(ins[i][0], ins[i][1], x86)
        if k == 'x':
            continue
        if k == 'u':
            if t in labels:
                heapq.heappush(h, (c + 1, n + 1, labels[t]))
            continue
        if k == 'c' and t in labels:
            heapq.heappush(h, (c + 1, n + 1, labels[t]))
        heapq.heappush(h, (c, n + 1, i + 1))
    return None


def main(path, cfile, prefix='rx'):
    lines = set(walk_line(cfile, prefix))
    if not lines:
        return '%s\t0\t?\tno walk line in %s' % (path, cfile)
    ins, labels = parse(path, os.path.basename(cfile))
    x86 = is_x86(ins)
    ps = probes(ins, lines, x86)
    if not ps:
        return '%s\t0\t?\tno probe on line %s (compiled with -g?)' % (path, sorted(lines))
    pset, step = set(ps), {}
    for p in ps:
        e = miss_edge(ins, labels, p, x86)
        if isinstance(e, str):
            return '%s\t%d\t?\t%s at %d' % (path, len(ps), e, p)
        r = next_probe(ins, labels, e[0], e[1], pset, x86)
        if r:
            step[p] = r
    cycles = {}
    for p0 in ps:
        seen, p = [], p0
        while p in step and p not in seen:
            seen.append(p)
            p = step[p][0]
        if p in seen:
            cyc = tuple(sorted(seen[seen.index(p):]))
            cycles[cyc] = sum(step[q][1] for q in cyc) / len(cyc)
    if not cycles:
        return '%s\t%d\t?\tno loop back to a probe' % (path, len(ps))
    return '%s\t%d\t%.2f\t%d loop(s): %s' % (path, len(ps), max(cycles.values()), len(cycles),
                                         ' '.join('%.2f' % v for v in cycles.values()))


if __name__ == '__main__':
    print(main(*sys.argv[1:4]))
