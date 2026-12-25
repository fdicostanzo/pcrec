#!/usr/bin/env python3
"""gen.py KIND TREE WORK : tests/vm/ceiling_check.py of this tree (its driver, its
judgement) over another pool of patterns, compiled by TREE's build. Env as there
(CEIL_N, CEIL_SEED, PROCS, CEIL_OUT). KIND:
  counted  a linked call that eats, inside a counted loop (r358 F1's shape)
  cycle    one to three groups that call each other, with frames and trail
           entries no byte pays for before and after the call
  own      the check's own pool, without its fixed cells
  @FILE    the lines of FILE: a pattern, a tab, its options"""
import importlib.util, os, sys
KIND, TREE, WORK = sys.argv[1:4]
HERE = os.environ.get('CEIL_CHECK') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tests/vm/ceiling_check.py')
sys.argv = [HERE, TREE + '/build/pcrec', os.path.join(os.path.dirname(HERE), 'ceiling_driver.c'), WORK]
spec = importlib.util.spec_from_file_location('ceiling_check', HERE)
C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
z = C.z

def counted(r):
    # the callee costs a byte about what the body costs an iteration, so that the
    # price a byte hides little; an exact count that is cut hides nothing else
    k = r.choice([3, 5, 7, 9, 12, 15])
    callee = r.choice(['(?:[ab]%s)*', '(?:[ab]%s)*', '(?:[ab]%s)*', '(?:a%s|b)+', '(?:(a)|b%s)*', '(?:[ab]%s)*?']) % z(max(0, k + r.choice([-2, 0, 0, 1, 2, 3])))
    q = r.choice(['{8}+', '{8}+', '{9}+', '{10}+', '{12}+', '{16}+', '{2}+', '{7}+', '{8,}+', '{8,12}+', '{8}', '{9}?', '{8,}', '{8,20}', '{3,9}?'])
    body = r.choice(['%sa(?1)%s', '%s[ab](?1)%s', '%s(?:a|b)(?1)%s', '%s(?:a|bb)(?1)%s']) % (z(k), z(r.choice([0, 0, 0, 0, 2])))
    p = ('(?>(?:%s)%s)' % (body, q[:-1]) if q[-1] == '+' and r.random() < .3 else '(?:%s)%s' % (body, q))
    p += r.choice(['z', 'z', 'z', '', '(?:a|ab|b)*', '(?:[ab](?:|x))*z']) + '(?:(%s)){0}' % callee
    o = ['--backtrack-frames=%d' % r.randrange(4 * k + 20, 14 * k + 40), '-fno-splice-calls']
    return p, o + r.choice([[], [], [], [], [], [], ['--unroll=3'], ['--harness=no-length-prune'], ['--harness=no-revdet'], ['--harness=no-counter']])

def cycle(r):
    n = r.choice([1, 1, 2, 2, 3])
    free = lambda: r.choice(['', '', z(1), z(2), z(5), '()', '()()', '(?:(x)|)', '(?:|(x))' * 2])
    byte = lambda: r.choice(['a', 'a', 'b', '[ab]', 'ab', '(a)', '(?:a|b)', '(?:a|ab|b)', ''])
    loop = lambda: r.choice(['', '', '', '(?:(a)|b)*', '(?:a|ab|b)*', '(?:(?>a|b))*', '(?:a|bc)*?', z(1) + 'a*'])
    out = []
    for i in range(n):
        call = '(?&g%d)' % r.choice([(i + 1) % n, (i + 1) % n, r.randrange(n)])
        call = r.choice(['%s', '(?:%s|)', '%s?', '(?:%s|b)', '(?:|%s)', '(?:%s)*', '(?=%s)a' if r.random() < .3 else '%s?']) % call
        b = free() + byte() + free() + loop() + call + free() + r.choice(['', byte(), loop()])
        if r.random() < .8: b = r.choice(['%s|b', '%s|', '%s|a', '(?=a|b)%s|b']) % b
        out.append('(?<g%d>%s)' % (i, b))
    top = '(?(DEFINE)%s)' % ''.join(out) + r.choice(['(?&g0)', '(?:(?&g0))*', '(?&g0)+', '(?:(?&g0)|b)*', free() + '(?&g0)'])
    return top + r.choice(['', 'c', '(?:a|ab|b)*c', '(?:(?>a|b))*']), \
        ['--backtrack-frames=%d' % r.choice([24, 40, 60, 90, 150])] + r.choice([[], [], [], ['--harness=no-length-prune'], ['--unroll=1']])

def pool(r, n):
    seen, out = set(), []
    while len(out) < n:
        p, o = (counted if KIND == 'counted' else cycle)(r)
        if (p, o[0]) not in seen:
            seen.add((p, o[0]))
            out.append((p, o))
    return out

C.FIXED, C.AT_LEAST, C.FULL = [], {}, False
if KIND != 'own': C.draw = pool
if KIND[0] == '@':
    L = [l.rstrip('\n').split('\t') for l in open(KIND[1:])]
    C.draw = lambda r, n: [(p, o.split()) for p, o in L]
C.main()
