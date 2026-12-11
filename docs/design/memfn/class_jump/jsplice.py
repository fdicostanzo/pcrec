"""jsplice.py DOC ART OUT PFX ROW [--fact rev2|rev1] [--win A B --base R] [--w W] [--head H]

Splice class_jump.md rev 2's B-jump TEXT (the fenced block between the doc's `splice-text:begin` and
`splice-text:end` markers, read from DOC itself: no second copy of the text exists) into the scan statement
of a REAL rendered cover artifact ART (build/pcrec -p PFX output, D-hors's scan), and write OUT.

ROW: J-loop | J-front | J-rev | 4a/F-v | 4a/F-lane | 4c/F-v | 4c/F-lane | P/J-front (R-11's POS-HEAD, then J-front).

The site facts are READ FROM THE ARTIFACT, never from the pattern:
  - the window [WLO, WHI] is D-hors's: the probe offset is WHI, WLO = 0 (cover_window's span 0 core; r216 V3);
  - IN is lifted from D-hors's probe test (`if (!(PRED)) { c += sh[b]; continue; }`);
  - the TERMS are the conjuncts of the candidate test and of every `vs<j>` helper it calls (offset -> predicate).
The ADMISSION fact (rev 2, [r216 F1]) is evaluated on those terms:
  rev2: EVERY OFFSET in [WLO, WHI] is a plan position (WHI = the probe, the others a term) and each tests the
        probe's set: the entry count is K, all one set.  Declined -> the artifact is written UNCHANGED (D-hors).
  rev1: (the r216 F1 sabotage plant) every PLAN position in [WLO, WHI] tests one set; untested offsets ignored.
--win A B --base R: a RE-BASED shape over the same real artifact (wlo < 0 and a REST, which no real cover site
  reaches today: r216 V3): the window is site offsets [A, B], the loop's candidate is C = site start + R, so
  WLO = A - R, WHI = B - R, CHI = (last site offset) - R; TEST = the site's terms outside [A, B] (the REST).
Prints one line: `admit ROW K= WLO= WHI= CHI= rest=` or `decline <reason>`.
"""
import re
import sys

args = sys.argv[1:]
doc, art, out, P, row = args[:5]
opt = {'--fact': 'rev2', '--w': '16', '--head': '4'}
win = None
i = 5
while i < len(args):
    if args[i] == '--win':
        win = (int(args[i + 1]), int(args[i + 2]), int(args[i + 4]))
        assert args[i + 3] == '--base'
        i += 5
    else:
        opt[args[i]] = args[i + 1]
        i += 2

# ---- the design's text, from the doc ----
md = open(doc).read()
blk = re.search(r'<!-- splice-text:begin.*?-->\n```c\n(.*?)```\n<!-- splice-text:end -->', md, re.S)
assert blk, 'no splice-text block in ' + doc
parts, cur = {}, None
for line in blk.group(1).split('\n'):
    lm = re.match(r'/\* @(\S+)', line)
    if lm:
        cur = lm.group(1)
        parts[cur] = []
        continue
    if cur is not None and line.strip():
        parts[cur].append(line)
T = {k: '\n'.join(v) for k, v in parts.items()}

# ---- the artifact's facts ----
src = open(art).read()
S_, C_, N_ = '%s_mf1_s' % P, '%s_mf1_c' % P, '%s_mf1_n' % P
m = re.search(r'    scan_position = \(\{ .*? \}\);\n', src)
assert m, 'no scan statement'
stmt = m.group(0)


def strip(t):
    t = t.strip()
    while t.startswith('(') and t.endswith(')'):
        d = 0
        for k, ch in enumerate(t):
            d += ch == '('
            d -= ch == ')'
            if d == 0 and k < len(t) - 1:
                return t
        t = t[1:-1].strip()
    return t


def conj(t):
    """split a conjunction at top-level &&"""
    out, d, s = [], 0, 0
    for k, ch in enumerate(t):
        d += ch == '('
        d -= ch == ')'
        if d == 0 and t[k:k + 2] == '&&':
            out.append(t[s:k])
            s = k + 2
    out.append(t[s:])
    return [strip(x) for x in out]


ACC = re.compile(re.escape(S_) + r'\[' + re.escape(C_) + r'(?: \+ (\d+))?\]')
bodies = {}
for bm in re.finditer(r'int (%s_mf1_vs\d+)__body\(const unsigned char \*%s, size_t %s\)\n\{\n    return (.*?);\n\}' % (P, S_, C_), src, re.S):
    bodies[bm.group(1)] = bm.group(2)
tm = (re.search(r'continue; \} if (.*) \{ %s_mf1_f = 1; break; \}' % P, stmt)
      or re.search(r'%s_mf1_b = %s\[%s \+ \d+\]; if (.*) \{ %s_mf1_f = 1; break; \}' % (P, S_, C_, P), stmt))   # no probe test: the probed offset is untested
assert tm, 'no candidate test'
terms = {}   # offset -> list of normalised predicates
calls = []
for t in conj(strip(tm.group(1))):
    cm = re.match(r'(%s_mf1_vs\d+)\(%s, %s\)$' % (P, S_, C_), t)
    sub = conj(strip(bodies[cm.group(1)])) if cm else [t]
    if cm and 'for (' in bodies[cm.group(1)]:
        print('decline unparsed-helper')
        sys.exit(0)
    for u in sub:
        offs = set(int(o or 0) for o in ACC.findall(u))
        if len(offs) != 1:
            print('decline term-not-one-offset: ' + u[:80])
            sys.exit(0)
        o = offs.pop()
        terms.setdefault(o, []).append(strip(ACC.sub('B', u)))
pr = re.search(r'unsigned char %s_mf1_b = %s\[%s \+ (\d+)\]; (?:if \(!\((.*?)\)\) \{ %s \+= %s_mf1_sh\[%s_mf1_b\]; continue; \} )?if ' % (P, S_, C_, C_, P, P), stmt)
assert pr, 'no D-hors probe'
probe = int(pr.group(1))
ppred = strip(pr.group(2).replace('%s_mf1_b' % P, 'B')) if pr.group(2) else None
if ppred is not None:
    terms.setdefault(probe, []).append(ppred)   # the probed offset is a plan position (the skip drops its term)
last = max(list(terms) + [probe])

if win:
    A, Bw, R = win
else:
    A, Bw, R = 0, probe, 0
WLO, WHI, CHI = A - R, Bw - R, last - R
K = Bw - A + 1

# the admission fact
if opt['--fact'] == 'rev2':
    want = ppred if Bw == probe else None
    if want is None and Bw == probe:
        print('decline probe-offset-untested')
        sys.exit(0)
    for o in range(A, Bw + 1):
        preds = terms.get(o, [])
        if not preds:
            print('decline offset-%d-untested (K %d, rev2 fact over OFFSETS)' % (o, K))
            sys.exit(0)
        if want is None:
            want = preds[0]
        if any(p != want for p in preds):
            print('decline offset-%d-other-set' % o)
            sys.exit(0)
    X = want
else:   # rev1: plan positions only
    plan = [p for o in range(A, Bw + 1) for p in terms.get(o, [])]
    if len(set(plan)) != 1:
        print('decline rev1-two-sets')
        sys.exit(0)
    X = plan[0]
if K < 16:
    print('decline K%d<JUMP_K_MIN' % K)
    sys.exit(0)

# ---- render the row from the doc's text ----
def unroll(key, rng):
    return '\n'.join(T[key].replace('C + i', 'C + (%d)' % i) for i in rng)


row0 = row
ph = ''
if row.startswith('P/'):   # R-11: POS-HEAD once per search, then the row
    row = row[2:]
    ph = '\n'.join([T['POSHEAD'], unroll('POSHEAD-i', range(WLO + 1, WHI + 1)), T['POSHEAD-end']])
if row == 'J-loop':
    walk = T['J-loop']
elif row == 'J-front':
    walk = unroll('J-front', range(WLO, WHI))
elif row == 'J-rev':
    walk = unroll('J-rev', range(WHI - 1, WLO - 1, -1))
else:
    comp, fw = row.split('/')
    walk = T[comp].replace('FORWARD', '\n' + T[fw] + '\n')
rest = [(o, p) for o, ps in sorted(terms.items()) for p in ps if not (A <= o <= Bw)]
test = ' && '.join('(%s)' % p.replace('B', 'S[C + (%d)]' % (o - R)) for o, p in rest) or '1'
Wd = int(opt['--w'])
pre = ('#define CJ_IN(B) (%s)\n' % X +
       'typedef unsigned long long FMASK;\n'
       'static inline FMASK cj_failmask(const unsigned char *p) { FMASK m = 0; '
       'for (int i = 0; i < %d; i++) m |= (FMASK)!CJ_IN(p[i]) << i; return m; }\n' % Wd)
body = '\n'.join([T['STATE'], ph, 'for (;;) {', T['HEAD'], walk, 'PROVED: ;' if ph else '', T['PROVED'],
                  'if (%s) { F = 1; break; }' % test, T['NEXT'], '}'])
for name, val in (('WLO', '(%d)' % WLO), ('WHI', '(%d)' % WHI), ('CHI', '(%d)' % CHI), ('K', '(%d)' % K),
                  ('JUMP_HEAD', '(%s)' % opt['--head']), ('W', '(%d)' % Wd)):
    body = re.sub(r'\b%s\b' % name, val, body)
body = re.sub(r'\bIN\(', 'CJ_IN(', body)
body = body.replace('goto PROVED;', 'goto cj_proved;').replace('PROVED: ;', 'cj_proved: ;')
body = body.replace('FAILMASK(', 'cj_failmask(').replace('LASTLANE(m)', '(63 - __builtin_clzll(m))')
new = ('    scan_position = ({ const unsigned char *S = (const unsigned char *)(subject); size_t N = subject_length; '
       'size_t C = scan_position + %d; int F = 0;\n%s\nF ? C - %d : (subject_length); });\n') % (R, body, R)
ins = 0   # the prelude needs no header: it goes first
outsrc = src[:ins] + pre + src[ins:]
outsrc = outsrc.replace(stmt, new, 1)
open(out, 'w').write(outsrc)
print('admit %s K=%d WLO=%d WHI=%d CHI=%d rest=%d fact=%s' % (row0, K, WLO, WHI, CHI, len(rest), opt['--fact']))
