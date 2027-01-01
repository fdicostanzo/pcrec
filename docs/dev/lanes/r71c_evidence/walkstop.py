"""r71c walkstop: how the landmark walk ENTERS, STEPS and STOPS, read statically from the compiler's -g assembly.
Extends r70_evidence/jumps.py (imported: its parser, probes and 0-1 next-probe search) with the stop path and the call path.

  python3 -I walkstop.py FILE.s FILE.c PREFIX [ID CC ARM]      -> one TSV row (HEADER below)

Definitions (every count is STATIC: taken jumps and instructions on one path through the assembly):
- WALK LINE L: the one line of FILE.c holding `!<PREFIX>_landmark_bytes[subject[` (jumps.py). L+1 is always
  `if (landmark_position >= subject_length) return 0;`, and the HIT PATH is the code of lines L+2 .. L+15 (the rewind block
  that follows a landmark; the same template on all 556 rows of r70's pop.tsv).
- PROBE, MISS edge, steady loop, jumps a byte: jumps.py's (perbyte = its figure).
- HIT edge: the other side of the probe's branch. STOP(p) = the taken jumps from probe p's hit edge to the first hit-path
  instruction (a 0-1 search, fewest taken jumps, then fewest instructions). kind `fall` when STOP = 0, `taken` when > 0.
  shape = the taken jumps on that path (op label ...).
- RESUME: the instructions of the C lines other than L holding `landmark_position++` (a failed candidate's
  `landmark_position++; continue;`, and the verifier's resume). R = taken jumps from the start of each run of resume-line
  instructions to the first probe it reaches (min over runs), P_r that probe.
- WALK(k), k bytes walked: starting at the first probe P, the k miss edges' costs (jumps.next_probe) plus STOP at the
  (k+1)-th probe. walk_r = WALK(0..4) from P_r (the dense texts' case: most entries follow a failed candidate), walk_c =
  WALK(0..4) from P_c, the first probe on the call path.
- CALL PATH: from the label `<PREFIX>_search` (the public entry; it tail-jumps to `<PREFIX>__search`) to the first probe
  P_c, the path with the FEWEST INSTRUCTIONS (then fewest taken jumps). A static stand-in for a call whose trivial-argument
  tests all pass; where a test's both sides reach the walk, the shorter side is taken for every arm alike.
  c_ins instructions, c_jmp taken jumps, c_push pushes (x86 push / arm64 stp-or-str with pre-index on sp),
  c_st stack stores (a spill: a store whose address is on %rsp/%rbp or [sp]), c_ld stack loads (a reload), all on that path.
  r_ins/r_ld/r_jmp the same for the resume path (the shortest run).
"""
import heapq, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'r70_evidence'))
import jumps  # noqa: E402

HEADER = ('id\tcc\tarm\tprobes\tperbyte\tstop\tstop_j\tstop_shape\tstop0_j\twalk_r\tR\twalk_c\t'
          'c_ins\tc_jmp\tc_push\tc_st\tc_ld\tr_ins\tr_jmp\tr_ld\tnote')
HITSPAN = 15


def succ(ins, labels, i, x86):
    """[(next index, taken?)] for instruction i; [] at an exit"""
    k, t = jumps.branch(ins[i][0], ins[i][1], x86)
    if k == 'x':
        return []
    if k == 'u':
        return [(labels[t], 1)] if t in labels else []
    out = [(i + 1, 0)] if i + 1 < len(ins) else []
    if k == 'c' and t in labels:
        out.append((labels[t], 1))
    return out


def search(ins, labels, start, taken0, target, x86, maxlen, by_ins=False):
    """cheapest path from `start` to an index with target(i): (index, taken, path) or None.
    cost = (taken, instructions), or (instructions, taken) when by_ins."""
    h = [((0, taken0) if by_ins else (taken0, 0)) + (start, (start,))]
    best = {}
    while h:
        a, b, i, path = heapq.heappop(h)
        tk, n = (b, a) if by_ins else (a, b)
        if i >= len(ins):
            continue
        if target(i):
            return i, tk, path
        if n > maxlen or best.get(i, (1 << 30,)) <= (a, b):
            continue
        best[i] = (a, b)
        for j, t in succ(ins, labels, i, x86):
            c = (n + 1, tk + t) if by_ins else (tk + t, n + 1)
            heapq.heappush(h, c + (j, path + (j,)))
    return None


def edges(ins, labels, i, x86):
    """((miss index, cost), (hit index, cost), hit op) of probe i, or a reason string"""
    op, a, _ = ins[i]
    reg = None if (x86 and op.startswith(('cmp', 'test'))) else jumps.low(a.split(',')[-1] if x86 else a.split(',')[0])
    for j in range(i + 1, min(i + 5, len(ins))):
        o, b, _ = ins[j]
        if x86 and reg and o.startswith(('test', 'cmp')) and reg in {jumps.low(r) for r in b.split(',')}:
            reg = None
            continue
        k, t = jumps.branch(o, b, x86)
        if k == 'c':
            if x86:
                if reg is not None:
                    return 'branch %s before a test of the probed value' % o
                if o in ('je', 'jz'):
                    return (labels[t], 1), (j + 1, 0), None
                if o in ('jne', 'jnz'):
                    return (j + 1, 0), (labels[t], 1), '%s %s' % (o, t)
                return 'probe branch %s' % o
            if o in ('cbz', 'cbnz') and jumps.low(b.split(',')[0]) == reg:
                lab = b.split(',')[-1].strip()
                return ((labels[lab], 1), (j + 1, 0), None) if o == 'cbz' else ((j + 1, 0), (labels[lab], 1), '%s %s' % (o, lab))
            return 'branch %s %s after probe' % (o, b)
        if k:
            return 'unconditional %s after probe' % o
    return 'no branch after probe'


STK_X86 = re.compile(r'\(%[re](sp|bp)\)')
STK_ARM = re.compile(r'\[sp\b')


def stats(ins, path, x86):
    """instructions, taken jumps, pushes, stack stores, stack loads on a path (the target instruction excluded)"""
    n = tk = pu = st = ld = 0
    for a, b in zip(path, path[1:]):
        op, args, _ = ins[a]
        n += 1
        if b != a + 1:
            tk += 1
        if x86:
            if op.startswith('push'):
                pu += 1
            elif op.startswith('mov') and STK_X86.search(args):
                src, _, dst = args.rpartition(',')
                if STK_X86.search(dst):
                    st += 1
                elif STK_X86.search(src):
                    ld += 1
        else:
            if op in ('stp', 'str') and STK_ARM.search(args):
                if args.rstrip().endswith('!'):
                    pu += 1
                else:
                    st += 1
            elif op in ('ldp', 'ldr') and STK_ARM.search(args):
                ld += 1
    return n, tk, pu, st, ld


def probes(ins, lines, x86):
    """jumps.probes, less the x86 false probes: a movzb of the NEXT SUBJECT BYTE whose index register happens to be the one
    the last byte was loaded into (clang F07f32749bb exp1: `movzbl (%rdi,%r8),%eax .. movzbl 1(%rdi,%rax),%r8d`). A table
    read shares no address register with the load that fed it (other than the loaded one)."""
    ps = jumps.probes(ins, lines, x86)
    if not x86:
        return ps
    regs = lambda a: {jumps.low(r) for r in (re.search(r'\(([^()]*)\)', a) or [None, ''])[1].split(',') if r.strip()}
    out = []
    for i in ps:
        mine = regs(ins[i][1])
        ok = False
        for j in range(max(0, i - 6), i):
            o, b, ln = ins[j]
            if ln in lines and o.startswith('movzb') and '(' in b:
                dst = jumps.low(b.split(',')[-1])
                if dst in mine and not (regs(b) & (mine - {dst})):
                    ok = True
        if ok:
            out.append(i)
    return out


def main(spath, cfile, prefix, rid='-', cc='-', arm='-'):
    head = '%s\t%s\t%s\t' % (rid, cc, arm)
    src = open(cfile, encoding='latin-1').read().split('\n')
    L = jumps.walk_line(cfile, prefix)
    if len(L) != 1:
        return head + '0' + '\t?' * 19 + '\twalk lines %s' % L
    L = L[0]
    resume = {i + 1 for i, l in enumerate(src) if 'landmark_position++' in l and i + 1 != L}
    # the .s names the file it was compiled from: the night's PREFIX.c, or a renamed copy (a variant's ID.VAR.c)
    ins, labels = jumps.parse(spath, prefix + '.c')
    if not any(ln == L for _, _, ln in ins):
        ins, labels = jumps.parse(spath, os.path.basename(cfile))
    # clang's trailing comments (`# TAILCALL`, `# 8-byte Spill`) stay in jumps.parse's operands; a `#` then a blank is a
    # comment in both syntaxes (an arm64 immediate is `#1`, no blank)
    # and clang's whole-line comments (`#\t%bb.3:`, `# Child Loop ..`) are dropped, the label indices renumbered
    keep = [i for i, (op, a, ln) in enumerate(ins) if not op.startswith('#')]
    new = {i: n for n, i in enumerate(keep)}
    nxt, j = {}, len(keep)
    for i in range(len(ins), -1, -1):
        j = new.get(i, j); nxt[i] = j
    labels = {k: nxt[v] for k, v in labels.items()}
    ins = [(ins[i][0], re.sub(r'\s+#\s.*$', '', ins[i][1]), ins[i][2]) for i in keep]
    x86 = jumps.is_x86(ins)
    name = lambda n: n if n in labels else '_' + n          # Mach-O symbols carry a leading underscore
    fstarts = sorted({v for k, v in labels.items() if not k.startswith(('.', 'L', 'l'))})
    fsym = {v: k for k, v in labels.items() if not k.startswith(('.', 'L', 'l'))}
    fn = name(prefix + '__search')
    if fn not in labels:
        return head + '0' + '\t?' * 19 + '\tno %s' % fn
    lo = labels[fn]; hi_ = min([v for v in fstarts if v > lo] + [len(ins)])
    allps = probes(ins, {L}, x86)
    ps = [p for p in allps if lo <= p < hi_]       # the copy a call of _search runs (the night's e/h units)
    others = [p for p in allps if not lo <= p < hi_]
    if not ps:
        return head + '0' + '\t?' * 19 + '\tno probe in %s' % fn
    pset = set(ps)
    hit = lambda i: L + 2 <= ins[i][2] <= L + HITSPAN and jumps.branch(ins[i][0], ins[i][1], x86)[0] is None
    step, stop, shape = {}, {}, {}
    for p in allps:
        e = edges(ins, labels, p, x86)
        if isinstance(e, str):
            return head + '%d' % len(ps) + '\t?' * 19 + '\t%s at %d' % (e, p)
        (mi, mc), (hi, hc), hop = e
        r = jumps.next_probe(ins, labels, mi, mc, pset if p in pset else set(others), x86)
        if r:
            step[p] = r
        s = search(ins, labels, hi, hc, hit, x86, 40)
        if s:
            stop[p] = s[1]
            tj = ([hop] if hop else []) + ['%s %s' % ins[a][:2] for a, b in zip(s[2], s[2][1:]) if b != a + 1]
            shape[p] = ' '.join(tj) or '-'
    # steady loop(s), as jumps.py
    cyc = {}
    for p0 in ps:
        seen, p = [], p0
        while p in step and p not in seen:
            seen.append(p)
            p = step[p][0]
        if p in seen:
            c = tuple(sorted(seen[seen.index(p):]))
            cyc[c] = sum(step[q][1] for q in c) / len(c)
    perbyte = '%.2f' % max(cyc.values()) if cyc else '?'
    loop_ps = sorted({q for c in cyc for q in c})

    def walk(p0):
        out, acc, p = [], 0, p0
        for k in range(5):
            out.append('%d' % (acc + stop[p]) if p in stop else '?')
            if p not in step:
                out += ['?'] * (4 - k)
                break
            acc += step[p][1]
            p = step[p][0]
        return ','.join(out)

    # the stop from the steady loop (a walk of >= 1 byte stops at a loop probe)
    ls = [p for p in loop_ps if p in stop]
    sj = max(stop[p] for p in ls) if ls else None
    skind = '?' if sj is None else ('fall' if sj == 0 else 'taken')
    sshape = ';'.join(sorted({shape[p] for p in ls})) if ls else '?'
    # resume entries
    runs, prev = [], None
    for i, (op, a, ln) in enumerate(ins):
        if not lo <= i < hi_:
            continue
        if ln in resume and (prev is None or prev != i - 1):
            runs.append(i)
        if ln in resume:
            prev = i
    best_r = None
    for i in runs:
        r = search(ins, labels, i, 0, lambda j: j in pset, x86, 60)
        if r and (best_r is None or (r[1], len(r[2])) < (best_r[1], len(best_r[2]))):
            best_r = r
    # the call path
    ent = name(prefix + '_search')
    c = search(ins, labels, labels[ent], 0, lambda j: j in pset, x86, 800, by_ins=True) if ent in labels else None
    note = []
    # the walk's other inlined copies (_next, _next_n ...): their stop kind, by function
    oth = {}
    for p in others:
        f = fsym[max(v for v in fstarts if v <= p)] if any(v <= p for v in fstarts) else '?'
        oth.setdefault(f, set()).add('fall' if stop.get(p) == 0 else ('taken' if p in stop else '?'))
    if oth:
        note.append('others:' + ','.join('%s=%s' % (f.lstrip('_'), '/'.join(sorted(k))) for f, k in sorted(oth.items())))
    if c and best_r and c[0] != best_r[0]:
        note.append('P_c!=P_r')
    if c is None:
        note.append('no call path')
    cs = stats(ins, c[2], x86) if c else ('?',) * 5
    if os.environ.get('WALKSTOP_PATH'):   # print the call path and the resume path (the reading aid)
        for nm, pth in (('call', c[2] if c else ()), ('resume', best_r[2] if best_r else ())):
            for a in pth:
                sys.stderr.write('%s\t%d\t%s\t%s\n' % (nm, ins[a][2], ins[a][0], ins[a][1]))
    rs = stats(ins, best_r[2], x86) if best_r else ('?',) * 5
    p_r = best_r[0] if best_r else (c[0] if c else ps[0])
    p0 = ps[0]
    s0 = stop.get(p_r, '?')
    return head + '\t'.join(str(x) for x in (
        len(ps), perbyte, skind, '?' if sj is None else sj, sshape, s0, walk(p_r), best_r[1] if best_r else '-',
        walk(c[0]) if c else '?', cs[0], cs[1], cs[2], cs[3], cs[4], rs[0], rs[1], rs[4], ','.join(note) or '-'))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--header':
        print(HEADER)
    else:
        print(main(*a))
