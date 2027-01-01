"""question 2, the rest of the patterns with such a state: what the change costs or gives where unit C gains today.   comeback.py CORE"""
import sys
from edits import *
for n in (145, 146, 7258, 2014, 98, 144, 150, 185, 948, 944):
    A, W = four(n); c = src(n, 'Zb'); done = 0
    def one(m):
        global done
        t, s, rest = m[2], m[1], m[3]; back = re.search(r"    if \(subject\[at\] (<=|==) 10\) \{ at\+\+; goto %s; \}|    at\+\+;\n    goto (%s);|    case 1: goto %s;" % (s, s, s), rest)
        if not back or 'at + 1 == end' not in rest: return m[0]
        done += 1; return '%s:\n    while (at + 1 < end && (%s || subject[at] %s 10)) at++;\n    while (at < end && %s) at++;\n%s' % (s, t, back[1] or '==', t, rest)
    c2 = re.sub(r'(?m)^(s\d+):\n    while \(at < end && ([^\n]*)\) at\+\+;\n((?:(?!s\d+:|done:)[^\n]*\n)*)', one, c); assert done == 1, (n, done)
    # the set with the bytes that come back in it, as one table
    i = c2.index('goto s'); j = c2.rfind('\n#ifndef __has_attribute', 0, c2.index('at + 1 < end && (')) + 1; e = re.search(r'while \(at \+ 1 < end && \((.*)\)\) at\+\+;', c2)[1]
    v = {b for b in range(256) if (lambda t: eval(t))(re.sub(r'Zb__walk_set(\d+)\[subject\[at\]\]', lambda m: str(set_of(c, 'Zb__walk_set' + m[1])[b]), e).replace('subject[at]', str(b)).replace('||', 'or').replace('!(', 'not ('))}
    c2 = c2[:j] + bset('Zb_more', lambda b: b in v) + c2[j:].replace('(' + e + ')', 'Zb_more[subject[at]]'); A['na'] = cc(c2, 'Zb'); W['na'] = 'two loops'; l2 = re.search(r'Zb_more\[subject\[at\]\]\) at\+\+;\n    while \((at < end && [^\n]*)\) at\+\+;\n', c2); A['nb'] = cc(c2.replace(l2[0], 'Zb_more[subject[at]]) at++;\n    if (%s) at++;\n' % l2[1]), 'Zb'); W['nb'] = 'a loop and a step'
    kinds = [z for z in ('M', 'L', 'E', 'PM', 'PF') if os.path.exists('%s/%d/%s' % (P, n, z))]; d, off = program('comeback%d' % n, A); D = run(d, off, n, kinds, sys.argv[1]); print('PATTERN', n, 'bytes in the new set', len(v))
    for z in kinds: m = {a: [st.median(q[i] for q in D[z, a]) for i in (0, 2)] for a in A}; print('   %-3s' % z + '  '.join('%s %.1f (%.2f)' % (W[a], *m[a]) for a in ('ta', 'tb', 'ba', 'bb', 'na', 'nb')), flush=True)
