"""questions 2 to 5: one change in one arm.   edits.py NAME CORE|- [LAYS]   NAME: a key of Q below"""
import sys, re
from lab import *
def src(n, a): return open('%s/%d/%s.c' % (SRC, n, a), encoding='latin-1').read()
def cc(c, a):
    d = tempfile.mkdtemp(dir=SC); open('%s/%s.c' % (d, a), 'w', encoding='latin-1').write(c); must('gcc', '-O2', '-w', '-S', '%s/%s.c' % (d, a), '-o', '%s/%s.s' % (d, a)); return open('%s/%s.s' % (d, a), encoding='latin-1').read(), a
def sub(s, a, b, n=1): assert s.count(a) == n, (s.count(a), a); return s.replace(a, b)
def four(n): return {'ta': (rd(n, 'Zt'), 'Zt'), 'tb': (rd(n, 'Zt'), 'Zt'), 'ba': (rd(n, 'Zb'), 'Zb'), 'bb': (rd(n, 'Zb'), 'Zb')}, {'ta': 'main', 'tb': 'main, twin', 'ba': 'unit C', 'bb': 'unit C, twin'}
def bset(name, f): return 'static const unsigned char %s[256] = { %s };\n' % (name, ', '.join('1' if f(b) else '0' for b in range(256)))
def set_of(c, name): m = re.search(r'%s\[256\] = \{([^}]*)\}' % name, c); v = [int(z) for z in m[1].replace('\n', ' ').split(',') if z.strip()]; assert len(v) == 256; return v
def newline(n, body, main_old, main_new):
    """2: a byte that leaves the loop only to come back ('\\n' before the last byte)"""
    A, W = four(n); c = src(n, 'Zb'); v = set_of(c, 'Zb__walk_set0'); loop = '    while (at < end && Zb__walk_set0[subject[at]]) at++;\n'; fn = re.search(r'\nstatic[^\n]*\n?(?:int )?[^\n]*%s\(const unsigned char \*subject, size_t subject_length, size_t search_from, ptrdiff_t \(\*capture_spans\)\[2\]\)\n\{' % body, c).start() + 1
    def b(also): return c[:fn] + bset('Zb_more', lambda q: v[q] or also(q)) + sub(c[fn:], loop, '    while (at + 1 < end && Zb_more[subject[at]]) at++;\n' + loop)
    back = (lambda q: q <= 10) if n == 145 else (lambda q: q == 10)
    A['na'] = cc(b(back), 'Zb'); W['na'] = "unit C, loop holds what comes back"; A['nc'] = cc(b(lambda q: 0), 'Zb'); W['nc'] = 'unit C, the same line, old set (control)'
    if main_old:
        c = src(n, 'Zt'); i = c.index(main_old); i = c.rfind('\n#ifndef __has_attribute', 0, i) + 1; c = c[:i] + bset('Zt_more', lambda q: v[q]) + c[i:]; A['tl'] = cc(sub(c, main_old, main_new), 'Zt'); W['tl'] = "main, unit C's loop in front of the jump"
    return n, A, W
T1 = "Zt_s1: __attribute__((unused));\n"
def q146(): return newline(146, 'Zb__search', T1, T1 + '        while (scan_position + 1 < subject_length && Zt_more[subject[scan_position]]) scan_position++;\n')
def q145(): return newline(145, 'Zb__search', T1, T1 + '        while (scan_position + 1 < subject_length && Zt_more[subject[scan_position]]) scan_position++;\n')
def q7258(): return newline(7258, 'Zb__find', None, None)
def q2014(): return newline(2014, 'Zb_prefilter', None, None)
def q201():
    """2: `^(?:\\w+ )+$`: the loop over a word, then the question which byte ended it"""
    n = 201; A, W = four(n); c = src(n, 'Zb'); v = [int(chr(b).isalnum() and b < 128 or b == 95) for b in range(256)]
    i = c.index('        goto s0;\ns0:'); i = c.rfind('\n#ifndef __has_attribute', 0, i) + 1
    c = c[:i] + 'static const unsigned char Zb_k[256] = { %s };\n' % ', '.join(str(1 if v[b] else 2 if b == 32 else 0) for b in range(256)) + c[i:]
    old = '    while (at < end && Zb__walk_set0(subject[at])) at++;\n    if (at == end) goto done;\n    if (subject[at] == 32) { at++; goto s3; }\n    goto done;\n'
    one = sub(c, old, '    if (at == end) goto done;\n    { static const void *const to[3] = { &&done, &&s1, &&s3 }; goto *to[Zb_k[subject[at++]]]; }\n'); A['ja'] = cc(one, 'Zb'); W['ja'] = 'unit C, one jump in the word'
    old = '    if (Zb__walk_set0(subject[at])) { at++; goto s1; }\n    goto done;\ndone:'
    A['jb'] = cc(sub(one, old, '    { static const void *const to[3] = { &&done, &&s1, &&done }; goto *to[Zb_k[subject[at++]]]; }\ndone:'), 'Zb'); W['jb'] = 'unit C, one jump in the word and behind the space'
    return n, A, W
def q943():
    """3: the mend in `(?m)^.*(8 words)`: gcc makes the entry's jump and the first state's one"""
    n = 943; A, W = four(n); del A['bb'], W['bb']; m = rd(n, 'Zm'); A['ma'] = A['mb'] = (m, 'Zm'); W.update(ma='mend', mb='mend, twin')
    own = '\tmovzbl\t0(%r13,%rax), %edx\n\taddq\t$1, %rax\n\tmovzbl\t(%rcx,%rdx), %r8d\n\tmovq\t(%r12,%r8,8), %rdx\n\tjmp\t*%rdx\n'
    A['oa'] = (sub(m, '\tmovq\t%rsi, %r8\n\tmovq\t%rax, %rsi\n\tjmp\t.L10\n', own), 'Zm'); W['oa'] = 'mend, the first state has its own jump'
    return n, A, W
def q664():
    """4: `(?i:\\G)*`: a conditional move on the value the next call starts from"""
    n = 664; A, W = four(n); b = rd(n, 'Zb'); k = b.index('\nZb_search:'); A['ja'] = (b[:k] + b[k:].replace('\txorl\t%eax, %eax\n\tcmpq\t$-1, %rdx\n\tcmove\t%rax, %rdx\n', '\txorl\t%eax, %eax\n\tcmpq\t$-1, %rdx\n\tjne\t.LXX\n\tmovq\t%rax, %rdx\n.LXX:\n', 1), 'Zb'); assert A['ja'][0] != b; W['ja'] = 'unit C, a branch for the move'
    t = rd(n, 'Zt'); i = t.index('\nZt__search:'); A['tm'] = (t[:i] + sub(t[i:t.index('\t.size\tZt__search')], '\tjne\t.L12\n\txorl\t%edx, %edx\n.L12:\n', '\tcmove\t%rax, %rdx\n.L12:\n') + t[t.index('\t.size\tZt__search'):], 'Zt'); W['tm'] = 'main, the move for its branch'
    return n, A, W
def q6172():
    """5: short calls that fail on their length"""
    n = 6172; A, W = four(n); b = rd(n, 'Zb'); old = '\tcmpq\t$3, %rdx\n\tja\t.L1\n\ttestq\t%rdi, %rdi\n\tje\t.L18\n.L1:\n'; fall = '\tjbe\t.LX1\n\tret\n\t.p2align 4,,10\n\t.p2align 3\n.LX1:\n'
    A['fa'] = (sub(b, old, '\tcmpq\t$3, %rdx\n' + fall + '\ttestq\t%rdi, %rdi\n\tje\t.L18\n.L1:\n'), 'Zb'); W['fa'] = 'unit C, the refusal falls through'
    A['fb'] = (sub(b, '\tmovq\t%rdi, %r8\n\tmovq\t%rdx, %rdi\n\tleaq\t-1(%rsi), %rdx\n\txorl\t%eax, %eax\n' + old, '\tleaq\t-1(%rsi), %r9\n\txorl\t%eax, %eax\n\tcmpq\t$3, %r9\n' + fall + '\tmovq\t%rdi, %r8\n\tmovq\t%rdx, %rdi\n\ttestq\t%rdi, %rdi\n\tje\t.L18\n.L1:\n'), 'Zb'); W['fb'] = 'the same, and the two moves behind it'
    t = rd(n, 'Zt'); i = t.index('\nZt_prefilter:'); A['tj'] = (t[:i] + t[i:].replace('\tjbe\t.L69\n.L62:\n\tmovl\t%edx, %eax\n\tret\n', '\tja\t.L62\n\tjmp\t.L69\n\t.p2align 4,,10\n\t.p2align 3\n.L62:\n\tmovl\t%edx, %eax\n\tret\n', 1), 'Zt'); W['tj'] = 'main, the refusal jumps'
    c = src(n, 'Zb'); i = c.index('static int Zb_prefilter(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*capture_spans)[2])\n{'); old = '    if (subject_length > 4ULL && search_from < subject_length - 4ULL)\n        search_from = subject_length - 4ULL;\n'
    A['ca'] = cc(c[:i] + c[i:].replace(old, '    if (subject_length > 4ULL) return 0;\n', 1), 'Zb'); assert old in c[i:]; W['ca'] = 'unit C, in C: too long, return'
    return n, A, W
K = {'146': 'M,L,E,PF', '145': 'M,L,E,PF', '7258': 'M,L', '2014': 'M,L,E,PF,PM', '201': 'M,L,E,PF,PM', '943': 'M,L,PM,PF,T', '664': 'T,M', '6172': 'L,PF,E,M'}
if __name__ == '__main__':
    q, core = sys.argv[1:3]; n, A, W = globals()['q' + q](); kinds = [z for z in K[q].split(',') if os.path.exists('%s/%d/%s' % (P, n, z))]
    d, off = program('q' + q, A, int(sys.argv[3]) if sys.argv[3:] else 8)
    for z in kinds: must(d + '/x0', 'check', '%s/%d/%s' % (P, n, z), '1')
    if core != '-':
        D = run(d, off, n, kinds, core, check=False); print('QUESTION %s, load %s' % (q, os.getloadavg())); show(D, kinds, W)
        if q in ('6172', '943', '664'):
            for z in kinds:
                for a, t in W.items(): print('     %-4s %-44s by offset %s' % (z, t, '  '.join('%d: %.2f' % (k, st.median(v[0] for v in D[z, a] if v[3] == k)) for k in PL.OFF)))
