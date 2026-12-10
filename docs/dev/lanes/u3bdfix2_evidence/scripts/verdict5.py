"""verdict5.py table.txt : r207 U3BD-6/7 re-drill verdicts, by the rule fixed before the data (u3bdfix2 brief):
(1) 0 wrong on every fact-HOLDS leg that MOVES (pin, pinb; first match and find-all);
(2) each control read PER CONTROL, on the rows where its text differs from the subject (IDENTICAL rows counted out);
    a control red on no reachable row is reported 'NO REACH', never PASS;
(3) gF (fact FAILS, admission removed): every row red on pin and on pinb."""
import re, sys
R = re.compile(r'(pin|pinb)/(\S+):F(\d+)/\d+,A(\d+)/\d+,mv(\d+),rt\d+,fb(\d+),ctl \w+=(IDENTICAL|wrong (\d+))')
hold, fail = [], []
for ln in open(sys.argv[1]):
    p = ln.split(' ', 4); legs = {m.group(1): m.groups() for m in R.finditer(p[4])}
    (hold if p[3] == 'HOLDS' else fail).append((p[0], p[1], p[2], legs))
moving = [(s, t, k, l) for s, t, k, l in hold if any(int(g[4]) > 0 for g in l.values())]
idle = [t for s, t, k, l in hold if all(int(g[4]) == 0 for g in l.values())]
wrong = sum(int(g[2]) + int(g[3]) for _, _, _, l in hold for g in l.values())
print("HOLDS rows %d (%d legs); rows whose pin/pinb legs never move (drill nothing): %d %s" % (len(hold), 2 * len(hold), len(idle), ' '.join(idle)))
print("by K: %s" % ', '.join('%s %d' % (k, n) for k, n in sorted({k: sum(1 for x in moving if x[2] == k) for _, _, k, _ in moving}.items())))
print("shapes (moving rows): %s" % ', '.join('%s %d' % (s, n) for s, n in sorted({g[1]: sum(1 for x in moving if x[3]['pin'][1] == g[1]) for x in moving for g in [x[3]['pin']]}.items())))
print("RULE 1 wrong on every moving HOLDS leg: %d -> %s" % (wrong, 'PASS' if wrong == 0 else 'RED'))
for m, cn in (('pin', 'noreseed'), ('pinb', 'noretest')):
    reach = [x for x in moving if x[3][m][6] != 'IDENTICAL']
    red = [x[1] for x in reach if int(x[3][m][7] or 0) > 0]
    ident = [x[1] for x in moving if x[3][m][6] == 'IDENTICAL']
    print("RULE 2 %s:%s identical (cannot fail) on %d rows; reachable %d; red on %d (%s) -> %s" % (m, cn, len(ident), len(reach), len(red), ' '.join(red), 'PASS' if red else 'NO REACH'))
fr = {m: [x[1] for x in fail if int(x[3][m][2]) + int(x[3][m][3]) > 0] for m in ('pin', 'pinb')}
print("RULE 3 gF red: pin %d of %d, pinb %d of %d -> %s" % (len(fr['pin']), len(fail), len(fr['pinb']), len(fail), 'PASS' if all(len(v) == len(fail) for v in fr.values()) else 'RED'))
