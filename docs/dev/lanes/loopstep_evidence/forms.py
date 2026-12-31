"""loopstep forms: each mend as one change of the emitted C (T1..T4, J1..J3), and the check that the change equals the plant's output.
  python3 -I forms.py verify TREE PLANTTREE CENSUSDIR   (env J)   every mover of both settings: plant's text == form(today's text); counts the movers
T1 ask only where the skip moved. T2 the skip loop stops at the last place with enough bytes (the kit's table loop only: its text, so no plant).
T3 no test in the scan, only the one at the search's head. T4 the same test at the same place, written `position > length - W` (the right side is fixed).
J1 an empty asm behind the landmark's byte loop. J2 the byte loop as `if (..) do .. while (..)` (the kit's text: no plant).
J3 the next start is computed when a landmark is found, before the walk back; a failed landmark just goes round.
J4 J3 with one live position; the cause of J3's loss, not one of the rule's forms."""
import os, re, sys
FL = re.compile(r'^( {8,})if \(subject_length - scan_position < (\d+ULL)\) return 0;\n', re.M)
OPEN = '(size_t)-1) {\n'
def one(t, f):   # the one test, and the start of its block
    m = list(FL.finditer(t)); assert len(m) == 1, len(m); m = m[0]; a = t.rindex(OPEN, 0, m.start()) + len(OPEN); return m, a
def T1(t):
    m, a = one(t, 0); return t[:a] + m[1] + 'const size_t landed_from = scan_position;\n' + t[a:m.start()] + m[1] + 'if (scan_position != landed_from && subject_length - scan_position < %s) return 0;\n' % m[2] + t[m.end():]
def T3(t): m, a = one(t, 0); return t[:m.start()] + t[m.end():]
def T4(t): m, a = one(t, 0); return t[:m.start()] + m[1] + 'if (scan_position > subject_length - %s) return 0;\n' % m[2] + t[m.end():]
LOOP = re.compile(r'while \(scan_position( \+ 1)? < subject_length && (!\w+\[subject\[scan_position\]\])\) scan_position\+\+;\n')
def T2(t):
    """scan_limit = the first position with too few bytes: the loop's own exit is the test, gcc knows which exit it took"""
    m, a = one(t, 0); b = t[a:m.start()]; q = list(LOOP.finditer(b))
    if len(q) != 1: return None
    q = q[0]; b = b[:q.start()] + 'while (scan_position < subject_length - (%s - 1) && %s) scan_position++;\n' % (m[2], q[2]) + b[q.end():]
    b = re.sub(r' *if \(scan_position >= subject_length\) return 0;\n', '', b)
    # the test stands right behind the loop, before the re-seed where there is one
    k = b.index('scan_position++;\n') + len('scan_position++;\n'); return t[:a] + b[:k] + m[1] + 'if (scan_position >= subject_length - (%s - 1)) return 0;\n' % m[2] + b[k:] + t[m.end():]
def body(t):
    a = t.index('    size_t landmark_position = search_from;\n    size_t lmwalk_reach'); z = t.index('    search_from = lmwalk_start;\n', a); return a, z
def J1(t):
    a, z = body(t); b = t[a:z]; k = b.index('        {\n            size_t match_end_position = landmark_position + 1;\n'); return t[:a] + b[:k] + '        __asm__("" : "+r"(landmark_position));\n' + b[k:] + t[z:]
def J2(t):
    a, z = body(t); b = t[a:z]; b, n = re.subn(r'while \((landmark_position < subject_length && [^\n]*)\) landmark_position\+\+;\n', lambda m: 'if (%s) do landmark_position++; while (%s);\n' % (m[1], m[1]), b); return t[:a] + b + t[z:] if n == 1 else None
def J3(t, end=None):
    a, z = body(t); b = t[a:z]; r = lambda x, y, n=1: (b.count(x) == n or sys.exit('J3 %d of %r' % (b.count(x), x))) and b.replace(x, y)
    b = r('    size_t landmark_position = search_from;\n', '    size_t landmark_from = search_from;\n')
    b = r('\n        landmark_position++;\n    }\n', '\n    }\n'); b = b.replace('(size_t)-1) { landmark_position++;', '(size_t)-1) {').replace('{ landmark_position++; continue; }', 'continue;').replace(' landmark_position++; continue; }', ' continue; }')
    q = re.search(r'^ {8}(?:while \(landmark_position < |if \(landmark_position >= subject_length\) return 0;)', b, re.M); b = b[:q.start()] + '        size_t landmark_position = landmark_from;\n' + b[q.start():]
    k = b.index('        {\n            size_t match_end_position = landmark_position + 1;\n'); b = b[:k] + '        landmark_from = landmark_position + 1;\n' + b[k:].replace('match_end_position = landmark_position + 1;', 'match_end_position = landmark_from;', 1)
    return t[:a] + b + t[z:]
def J4(t):
    """J3 with ONE live position (written after the second timing was read: it proves the cause of J3's loss, the rule did not choose it): the step is
    taken when the landmark is found, and the position stays one past the landmark until the next search"""
    a, z = body(t); b = t[a:z]
    n = b.count('\n        landmark_position++;\n    }\n'); assert n == 1; b = b.replace('\n        landmark_position++;\n    }\n', '\n    }\n')
    b = b.replace('(size_t)-1) { landmark_position++;', '(size_t)-1) {').replace('{ landmark_position++; continue; }', 'continue;').replace(' landmark_position++; continue; }', ' continue; }')
    k = '        {\n            size_t match_end_position = landmark_position + 1;\n'; assert b.count(k) == 1; b = b.replace(k, '        landmark_position++;\n' + k.replace(' + 1', ''))
    k = 'if (landmark_position < lmwalk_reach)'; assert b.count(k) == 1; b = b.replace(k, k.replace('<', '<=')); return t[:a] + b + t[z:]
F = dict(J4=J4, T1=T1, T2=T2, T3=T3, T4=T4, J1=J1, J2=J2, J3=J3)
def verify(tree, plant, cen):
    import collections, csv, subprocess; from concurrent.futures import ThreadPoolExecutor
    R = [r for r in csv.DictReader(open(cen + '/census.tsv', encoding='latin-1'), delimiter='\t', quoting=3)]; un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1'); C = collections.Counter(); ex = {}
    def go(r):
        t = open(f"{cen}/c/{r['text']}.c", encoding='latin-1').read(); o = []
        for f in ('T1', 'T3', 'T4', 'J1', 'J3'):
            has = r['W'] != '0' if f[0] == 'T' else int(r['nj']) > 0
            q = subprocess.run([plant + '/build/pcrec', '-p', 'rx', '--features', 'all', *(['-i'] if r['icase'] == '1' else []), *(['-e', 'utf8'] if r['enc'] == 'utf8' else []), *(['--no-captures'] if r['set'] == 'nocap' else []), '-o', '-', '--pattern', un(r['pattern_esc'])], capture_output=True, env=dict(os.environ, LOOPSTEP=f), timeout=120).stdout.decode('latin-1')
            j = lambda x: x.replace('J3: landmark', '')
            nc = lambda x: re.sub(r'//.*|^ *\n', '', x, flags=re.M)
            if (q != t) != has: o.append((f, 'MOVED %s, expected %s' % (q != t, has)))
            elif has:
                try: w = F[f](t)
                except (AssertionError, ValueError, SystemExit) as e: o.append((f, 'form fails %r' % str(e)[:60])); continue
                o.append((f, 'equal' if q == w else 'equal but for comments' if nc(q) == nc(w) else 'DIFFERS'))
        return o
    with ThreadPoolExecutor(int(os.environ.get('J', '8'))) as p:
        for r, o in zip(R, p.map(go, R)):
            for f, x in o: C[r['set'], f, x] += 1; ex.setdefault((f, x), r['pattern_esc'])
    print('compiled', len(R)); [print(*k, n) for k, n in sorted(C.items())]; [print('example', *k, v) for k, v in ex.items() if 'equal' not in k[1]]
if __name__ == '__main__': verify(*sys.argv[2:5])
